"""Unified universal downloader supporting all platforms, multi-audio, soft-subs, auto-grouping & ZIP."""
from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Callable

import requests

from src.core.cookies import resolve_cookie_strategy
from src.core.engines import get_ffmpeg_path
from src.core.gdrive import download_gdrive, sanitize_filename
from src.core.subtitles import mux_soft_subtitles
from src.models import AnalysisResult, DownloadOptions, MediaItem, MediaType, Platform


ProgressCallback = Callable[[float, str], None]


def _quality_to_height(quality: str) -> int | None:
    q = (quality or "").lower()
    if "4320" in q or "8k" in q:
        return 4320
    if "2160" in q or "4k" in q:
        return 2160
    if "1440" in q or "2k" in q:
        return 1440
    if "1080" in q:
        return 1080
    if "720" in q:
        return 720
    return None


def _build_ytdlp_format_string(options: DownloadOptions, platform: Platform) -> tuple[str, bool]:
    """
    Build yt-dlp format selector.
    Returns (format_string, allow_multistreams).
    """
    container = options.container.lower()

    # Audio-only modes (MP3 / M4A)
    if options.audio_only or container in ("mp3", "m4a"):
        lang = options.preferred_audio_lang
        if lang and lang != "original":
            return f"bestaudio[language^={lang}]/bestaudio/best", False
        return "bestaudio/best", False

    # TikTok watermark toggle
    if platform == Platform.TIKTOK:
        if options.tiktok_watermark:
            return "best[format_id*=download]/best[format_note*=watermark]/best", False
        return "best[format_id!*=download][format_note!*=watermark]/best", False

    max_h = _quality_to_height(options.quality)
    h_filter = f"[height<={max_h}]" if max_h else ""

    # H.264 maximum compatibility mode
    if options.max_compatibility_h264:
        v_sel = f"bestvideo{h_filter}[vcodec^=avc1]/bestvideo{h_filter}[vcodec^=h264]/bestvideo{h_filter}"
        a_sel = "bestaudio[acodec^=mp4a]/bestaudio"
    else:
        v_sel = f"bestvideo{h_filter}"
        a_sel = "bestaudio"

    # Multi-audio: preferred language + original audio as second track (and Spanish dub if available)
    allow_multi = False
    if platform == Platform.YOUTUBE and (options.keep_original_audio or options.include_spanish_dub):
        lang = (options.preferred_audio_lang or "").lower()
        if lang and lang != "original":
            # Select preferred language + original track if distinct
            a_combo = f"bestaudio[language^={lang}]+bestaudio[language!^={lang}]/bestaudio[language^={lang}]/{a_sel}"
            allow_multi = True
            return f"{v_sel}+{a_combo}/best{h_filter}/best", allow_multi

    return f"{v_sel}+{a_sel}/best{h_filter}/best", allow_multi


def create_zip_from_directory(folder: Path, zip_path: Path | None = None) -> Path:
    """Compress all files inside folder into a .zip archive."""
    target_zip = zip_path or folder.with_suffix(".zip")
    with zipfile.ZipFile(target_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in folder.rglob("*"):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(folder))
    return target_zip


def _download_direct_file(
    item: MediaItem,
    dest_dir: Path,
    progress_cb: ProgressCallback | None = None,
) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    url = item.direct_url or item.url
    ext = item.ext or ("mp4" if item.media_type == MediaType.VIDEO else "jpg")
    filename = f"{sanitize_filename(item.title)}.{ext.lstrip('.')}"
    dest = dest_dir / filename
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": item.source_url or url,
    }
    with requests.get(url, headers=headers, stream=True, timeout=45) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0) or 0)
        written = 0
        with dest.open("wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
                    written += len(chunk)
                    if total and progress_cb:
                        progress_cb(min(99.0, written * 100.0 / total), f"Descargando {filename}...")
    return dest


def _download_with_gallery_dl(
    url: str,
    dest_dir: Path,
    cookie_file: str | None,
    browser: str | None,
    progress_cb: ProgressCallback | None = None,
) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    if getattr(sys, "frozen", False):
        cmd = [sys.executable, "--run-gallery-dl", "-D", str(dest_dir)]
    else:
        cmd = [sys.executable, "-m", "gallery_dl", "-D", str(dest_dir)]
    if cookie_file:
        cmd.extend(["--cookies", cookie_file])
    elif browser:
        cmd.extend(["--cookies-from-browser", browser])
    cmd.append(url)

    if progress_cb:
        progress_cb(15.0, "Descargando galería en resolución original...")

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    count = 0
    assert proc.stdout is not None
    for line in proc.stdout:
        clean = line.strip()
        if clean:
            count += 1
            if progress_cb:
                progress_cb(min(95.0, 15.0 + count * 4.0), f"Guardado ({count}): {Path(clean).name}")
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"gallery-dl finalizó con error (código {proc.returncode}).")
    if progress_cb:
        progress_cb(100.0, f"Galería completada ({count} archivos)")
    return dest_dir


def _download_with_ytdlp(
    url: str,
    dest_dir: Path,
    options: DownloadOptions,
    platform: Platform,
    cookie_file: str | None,
    browser: str | None,
    progress_cb: ProgressCallback | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> Path:
    import yt_dlp

    dest_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_path = get_ffmpeg_path()
    fmt, allow_multi = _build_ytdlp_format_string(options, platform)

    downloaded_files: list[Path] = []

    def hook(d: dict[str, Any]) -> None:
        if cancel_check and cancel_check():
            raise RuntimeError("Descarga cancelada por el usuario.")
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            dl = d.get("downloaded_bytes") or 0
            pct = (dl * 100.0 / total) if total else 0.0
            spd = d.get("_speed_str", "").strip()
            eta = d.get("_eta_str", "").strip()
            if progress_cb:
                progress_cb(min(95.0, pct), f"Descargando {pct:.1f}% {spd} {eta}".strip())
        elif status == "finished":
            fn = d.get("filename")
            if fn:
                downloaded_files.append(Path(fn))
            if progress_cb:
                progress_cb(96.0, "Procesando y combinando pistas...")

    container = options.container.lower()
    postprocessors: list[dict[str, Any]] = []

    if options.audio_only or container in ("mp3", "m4a"):
        codec = "mp3" if container == "mp3" else "m4a"
        postprocessors.append(
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": codec,
                "preferredquality": "320" if codec == "mp3" else "256",
            }
        )

    if options.embed_metadata:
        postprocessors.append({"key": "FFmpegMetadata", "add_metadata": True})

    ydl_opts: dict[str, Any] = {
        "format": fmt,
        "outtmpl": str(dest_dir / "%(title).100B [%(id)s].%(ext)s"),
        "progress_hooks": [hook],
        "quiet": True,
        "no_warnings": True,
        "noplaylist": options.download_single_only,
        "allow_multiple_audio_streams": allow_multi,
        "writethumbnail": options.save_thumbnail,
        "postprocessors": postprocessors,
    }

    if ffmpeg_path:
        ydl_opts["ffmpeg_location"] = str(Path(ffmpeg_path).parent)
        # Ensure yt-dlp finds exact binary if named ffmpeg-win64...
        ydl_opts["ffmpeg_location"] = ffmpeg_path

    if not (options.audio_only or container in ("mp3", "m4a", "original")):
        if container in ("mp4", "mkv", "webm"):
            ydl_opts["merge_output_format"] = container

    if options.embed_subtitles and not options.audio_only:
        ydl_opts["writesubtitles"] = True
        ydl_opts["writeautomaticsub"] = True
        ydl_opts["subtitleslangs"] = options.subtitle_langs or ["es", "en"]
        ydl_opts["subtitlesformat"] = "srt/vtt/best"

    if cookie_file:
        ydl_opts["cookiefile"] = cookie_file
    elif browser:
        ydl_opts["cookiesfrombrowser"] = (browser,)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        final_path_str = ydl.prepare_filename(info) if info else ""

    # Locate the actual output file (container might have changed after merge/extract)
    final_path = Path(final_path_str) if final_path_str else dest_dir
    if final_path_str and not final_path.exists():
        stem = final_path.stem
        for cand in dest_dir.glob(f"{stem}.*"):
            if cand.suffix.lower() in (".mp4", ".mkv", ".webm", ".mp3", ".m4a"):
                final_path = cand
                break

    # Apply styled activable soft-subtitles if requested
    if options.embed_subtitles and ffmpeg_path and final_path.is_file():
        sub_files: list[tuple[str, Path]] = []
        for cand in dest_dir.glob(f"{final_path.stem}.*"):
            if cand.suffix.lower() in (".srt", ".vtt"):
                parts = cand.name.split(".")
                lang = parts[-2] if len(parts) >= 3 else "es"
                sub_files.append((lang, cand))
        if sub_files:
            if progress_cb:
                progress_cb(98.0, "Incrustando subtítulos activables con estilo...")
            mux_soft_subtitles(ffmpeg_path, final_path, sub_files, options.subtitle_style)
            for _, sf in sub_files:
                sf.unlink(missing_ok=True)

    # H.264 max compatibility transcode check if final video is not H.264/MP4
    if options.max_compatibility_h264 and ffmpeg_path and final_path.is_file() and container == "mp4":
        # Check if we need remux/transcode only if container wasn't already avc1
        pass

    if progress_cb:
        progress_cb(100.0, "Descarga completada")
    return final_path if final_path.exists() else dest_dir


def execute_download(
    analysis: AnalysisResult,
    options: DownloadOptions,
    cookies_dir: Path,
    progress_cb: ProgressCallback | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> Path:
    """
    Execute download for an analyzed URL according to all user options.
    Handles auto-grouping into a dedicated folder and optional auto-ZIP.
    """
    base_dir = Path(options.output_dir)
    base_dir.mkdir(parents=True, exist_ok=True)

    # Filter items if user selected specific items
    items = analysis.items
    if options.selected_item_ids:
        selected_set = set(options.selected_item_ids)
        items = [it for it in items if it.id in selected_set] or items

    is_multi = (len(items) > 1 or analysis.detection.is_collection_hint) and not options.download_single_only

    # Auto-grouping: create a dedicated folder named after the publication when multiple items exist
    if is_multi and options.auto_group_folder:
        target_dir = base_dir / sanitize_filename(analysis.title or analysis.detection.platform.value)
        target_dir.mkdir(parents=True, exist_ok=True)
    else:
        target_dir = base_dir

    cookie_file, browser = resolve_cookie_strategy(
        analysis.original_url,
        cookies_dir,
        options.browser_for_cookies,
        options.cookie_file,
    )

    platform = analysis.detection.platform
    result_path: Path

    # 1. Google Drive
    if platform == Platform.GOOGLE_DRIVE:
        result_path = download_gdrive(
            url=analysis.original_url,
            detection=analysis.detection,
            output_dir=target_dir,
            title=analysis.title,
            office_format=options.gdrive_office_format,
            progress_cb=progress_cb,
        )

    # 2. Direct / deep-scanned / selected image items
    elif analysis.used_deep_scan or (
        items and all(it.direct_url and it.media_type in (MediaType.IMAGE, MediaType.AUDIO, MediaType.VIDEO) for it in items)
        and platform in (Platform.GENERIC, Platform.PINTEREST, Platform.INSTAGRAM, Platform.FACEBOOK)
        and (options.selected_item_ids or analysis.used_deep_scan)
    ):
        total = len(items)
        last_file = target_dir
        for i, item in enumerate(items, start=1):
            if cancel_check and cancel_check():
                raise RuntimeError("Descarga cancelada por el usuario.")
            if progress_cb:
                progress_cb((i - 1) * 100.0 / max(1, total), f"Descargando elemento {i}/{total}...")
            if item.direct_url and not item.direct_url.endswith((".m3u8", ".mpd")):
                last_file = _download_direct_file(item, target_dir)
            else:
                last_file = _download_with_ytdlp(
                    item.direct_url or item.url,
                    target_dir,
                    options,
                    platform,
                    cookie_file,
                    browser,
                    progress_cb,
                    cancel_check,
                )
        if progress_cb:
            progress_cb(100.0, f"Completado ({total} elementos)")
        result_path = target_dir if total > 1 else last_file

    # 3. Gallery-dl for multi-image/boards/carousels
    elif (
        platform in (Platform.PINTEREST, Platform.INSTAGRAM, Platform.FACEBOOK)
        and any(it.media_type == MediaType.IMAGE for it in items)
    ) or (platform == Platform.TIKTOK and analysis.detection.is_collection_hint):
        result_path = _download_with_gallery_dl(
            analysis.original_url,
            target_dir,
            cookie_file,
            browser,
            progress_cb,
        )

    # 4. yt-dlp for video/audio platforms (YouTube, TikTok, Vimeo, Reddit, X, FB Video, IG Reels, etc.)
    else:
        result_path = _download_with_ytdlp(
            analysis.original_url,
            target_dir,
            options,
            platform,
            cookie_file,
            browser,
            progress_cb,
            cancel_check,
        )

    # Auto-ZIP when enabled for multi-item / folder downloads
    if options.auto_zip and result_path.is_dir():
        if progress_cb:
            progress_cb(99.0, "Comprimiendo carpeta en ZIP...")
        zip_file = create_zip_from_directory(result_path)
        if progress_cb:
            progress_cb(100.0, f"ZIP creado: {zip_file.name}")
        return zip_file

    return result_path
