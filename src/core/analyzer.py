"""Multi-platform URL analyzer using yt-dlp, gallery-dl, Google Drive parser, and deep webpage scan."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from src.core.cookies import domain_key_from_url, is_auth_error, resolve_cookie_strategy
from src.core.deep_scanner import scan_webpage
from src.core.detector import detect_url
from src.core.gdrive import analyze_gdrive_url
from src.models import (
    AnalysisResult,
    AudioTrackInfo,
    DetectionInfo,
    MediaItem,
    MediaType,
    Platform,
    SubtitleTrackInfo,
)

# Platforms where gallery-dl excels for multi-photo/carousels/boards
_GALLERY_FIRST_PLATFORMS = {
    Platform.PINTEREST,
    Platform.INSTAGRAM,
}

_STANDARD_QUALITIES = ["4320p (8K)", "2160p (4K)", "1440p (2K)", "1080p", "720p"]


def _extract_qualities_from_formats(formats: list[dict[str, Any]]) -> list[str]:
    heights = sorted({int(f.get("height") or 0) for f in formats if f.get("height")}, reverse=True)
    qualities: list[str] = []
    mapping = [
        (4320, "4320p (8K)"),
        (2160, "2160p (4K)"),
        (1440, "1440p (2K)"),
        (1080, "1080p"),
        (720, "720p"),
    ]
    for h_target, label in mapping:
        if any(h >= h_target for h in heights):
            qualities.append(label)
    return qualities or ["1080p", "720p"]


def _extract_audio_tracks(formats: list[dict[str, Any]]) -> list[AudioTrackInfo]:
    tracks: list[AudioTrackInfo] = []
    seen_langs: set[str] = set()
    for f in formats:
        if f.get("acodec") in (None, "none"):
            continue
        if f.get("vcodec") not in (None, "none"):
            continue
        lang = (f.get("language") or "und").lower()
        note = str(f.get("format_note") or "")
        is_dub = "dub" in note.lower() or "dobl" in note.lower() or "ai" in note.lower()
        is_orig = "original" in note.lower() or f.get("language_preference", 0) >= 0
        key = f"{lang}:{'dub' if is_dub else 'orig'}"
        if key in seen_langs:
            continue
        seen_langs.add(key)
        label = lang.upper() if lang != "und" else "Original"
        if is_dub:
            label += " (Doblaje)"
        elif is_orig and lang != "und":
            label += " (Original)"
        tracks.append(
            AudioTrackInfo(
                language=lang,
                label=label,
                format_id=str(f.get("format_id") or ""),
                is_dubbed=is_dub,
                is_original=is_orig,
            )
        )
    return tracks


def _extract_subtitle_tracks(info: dict[str, Any]) -> list[SubtitleTrackInfo]:
    tracks: list[SubtitleTrackInfo] = []
    seen: set[str] = set()
    for lang in (info.get("subtitles") or {}).keys():
        if lang not in seen:
            seen.add(lang)
            tracks.append(SubtitleTrackInfo(language=lang, label=f"{lang.upper()}", is_auto=False))
    for lang in (info.get("automatic_captions") or {}).keys():
        if lang not in seen and lang in ("es", "es-419", "en", "pt", "fr", "de", "it", "ja"):
            seen.add(lang)
            tracks.append(SubtitleTrackInfo(language=lang, label=f"{lang.upper()} (Auto)", is_auto=True))
    return tracks


def _analyze_with_ytdlp(
    url: str,
    detection: DetectionInfo,
    cookie_file: str | None,
    browser: str | None,
) -> AnalysisResult:
    import yt_dlp

    ydl_opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": "in_playlist",
        "skip_download": True,
        "ignoreerrors": False,
        "noplaylist": detection.points_to_single_in_collection,
    }
    if cookie_file:
        ydl_opts["cookiefile"] = cookie_file
    elif browser:
        ydl_opts["cookiesfrombrowser"] = (browser,)

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not info:
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=url,
            error="No se encontró información descargable con yt-dlp.",
        )

    title = info.get("title") or info.get("webpage_url_basename") or url
    items: list[MediaItem] = []

    if info.get("_type") == "playlist" and info.get("entries"):
        for idx, entry in enumerate(info["entries"], start=1):
            if not entry:
                continue
            entry_url = entry.get("webpage_url") or entry.get("url") or url
            items.append(
                MediaItem(
                    id=str(entry.get("id") or f"item-{idx}"),
                    url=entry_url,
                    source_url=url,
                    title=entry.get("title") or f"{title} #{idx}",
                    media_type=MediaType.VIDEO,
                    platform=detection.platform,
                    thumbnail=entry.get("thumbnail") or "",
                    duration=entry.get("duration"),
                    ext=entry.get("ext") or "mp4",
                    index=idx,
                )
            )
    else:
        ext = info.get("ext") or "mp4"
        mtype = MediaType.IMAGE if ext in ("jpg", "jpeg", "png", "webp") else MediaType.VIDEO
        if info.get("vcodec") == "none" and info.get("acodec") not in (None, "none"):
            mtype = MediaType.AUDIO
        res = f"{info.get('width')}x{info.get('height')}" if info.get("height") else ""
        items.append(
            MediaItem(
                id=str(info.get("id") or "item-1"),
                url=info.get("webpage_url") or url,
                direct_url=info.get("url") or "",
                source_url=url,
                title=title,
                media_type=mtype,
                platform=detection.platform,
                thumbnail=info.get("thumbnail") or "",
                duration=info.get("duration"),
                resolution=res,
                ext=ext,
                index=1,
            )
        )

    formats = info.get("formats") or []
    return AnalysisResult(
        original_url=url,
        detection=detection,
        title=title,
        items=items,
        available_qualities=_extract_qualities_from_formats(formats),
        audio_tracks=_extract_audio_tracks(formats),
        subtitle_tracks=_extract_subtitle_tracks(info),
        raw_info=info,
    )


def _analyze_with_gallery_dl(
    url: str,
    detection: DetectionInfo,
    cookie_file: str | None,
    browser: str | None,
) -> AnalysisResult:
    """Use gallery-dl --dump-json to enumerate carousels, albums, and Pinterest boards."""
    if getattr(sys, "frozen", False):
        cmd = [sys.executable, "--run-gallery-dl", "--dump-json", "--range", "1-60"]
    else:
        cmd = [sys.executable, "-m", "gallery_dl", "--dump-json", "--range", "1-60"]
    if cookie_file:
        cmd.extend(["--cookies", cookie_file])
    elif browser:
        cmd.extend(["--cookies-from-browser", browser])
    cmd.append(url)

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=35,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=url,
            needs_auth=is_auth_error(err),
            auth_domain=domain_key_from_url(url),
            error=err or "gallery-dl no pudo analizar el enlace.",
        )

    items: list[MediaItem] = []
    title = detection.platform.value
    try:
        data = json.loads(proc.stdout)
    except Exception:
        data = []

    idx = 0
    for entry in data:
        if not isinstance(entry, list) or len(entry) < 2:
            continue
        code = entry[0]
        if code == 2 and isinstance(entry[1], dict):
            meta = entry[1]
            title = meta.get("description") or meta.get("title") or meta.get("board_name") or meta.get("username") or title
            title = str(title).strip().splitlines()[0][:90]
        elif code == 3 and len(entry) >= 3:
            media_url = entry[1]
            meta = entry[2] if isinstance(entry[2], dict) else {}
            idx += 1
            ext = str(meta.get("extension") or "").lower()
            mtype = MediaType.VIDEO if ext in ("mp4", "webm", "mov", "mkv") else MediaType.IMAGE
            res = ""
            if meta.get("width") and meta.get("height"):
                res = f"{meta['width']}x{meta['height']}"
            items.append(
                MediaItem(
                    id=str(meta.get("post_id") or meta.get("id") or f"gal-{idx}") + f"-{idx}",
                    url=url,
                    direct_url=str(media_url),
                    source_url=url,
                    title=f"{title} #{idx}",
                    media_type=mtype,
                    platform=detection.platform,
                    resolution=res,
                    ext=ext or ("mp4" if mtype == MediaType.VIDEO else "jpg"),
                    index=idx,
                )
            )

    if not items:
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=title,
            error="No se encontraron archivos multimedia en la publicación.",
        )

    return AnalysisResult(
        original_url=url,
        detection=detection,
        title=title,
        items=items,
        available_qualities=["Original"],
    )


def analyze_url(
    url: str,
    cookies_dir: Path,
    browser_preference: str = "auto",
    explicit_cookie_file: str | None = None,
    deep_scan: bool = False,
    rendered_html: str | None = None,
    captured_network_urls: list[str] | None = None,
) -> AnalysisResult:
    """
    Analyze any supported URL and return structured media items, formats,
    audio languages, subtitles, and auth requirements.
    """
    detection = detect_url(url)

    # 1. Google Drive / Docs / Sheets / Slides
    if detection.platform == Platform.GOOGLE_DRIVE:
        return analyze_gdrive_url(url, detection)

    # Resolve cookies (for public Instagram posts, try without cookies first!)
    cookie_file, browser = resolve_cookie_strategy(
        url, cookies_dir, browser_preference, explicit_cookie_file
    )
    use_cookies_first = not (
        detection.platform == Platform.INSTAGRAM and not detection.requires_auth_maybe
    )

    # 2. If user explicitly triggered "Buscar a fondo", run deep scanner directly
    if deep_scan:
        try:
            title, items = scan_webpage(
                url,
                deep=True,
                platform=detection.platform,
                extra_html=rendered_html,
                extra_network_urls=captured_network_urls,
            )
            return AnalysisResult(
                original_url=url,
                detection=detection,
                title=title,
                items=items,
                used_deep_scan=True,
                error=None if items else "La búsqueda a fondo no encontró archivos multimedia.",
            )
        except Exception as exc:
            return AnalysisResult(
                original_url=url,
                detection=detection,
                title=url,
                used_deep_scan=True,
                error=f"Error en búsqueda a fondo: {exc}",
            )

    # 3. Gallery-first platforms (Instagram carousels, Pinterest pins/boards, TikTok photo carousels, FB albums)
    is_gallery_candidate = (
        detection.platform in _GALLERY_FIRST_PLATFORMS
        or (detection.platform == Platform.TIKTOK and detection.is_collection_hint)
        or (detection.platform == Platform.FACEBOOK and detection.is_collection_hint)
    )
    if is_gallery_candidate:
        gal_res = _analyze_with_gallery_dl(
            url,
            detection,
            cookie_file if use_cookies_first else None,
            browser if use_cookies_first else None,
        )
        if gal_res.items:
            return gal_res
        # If public Instagram failed without cookies, retry with browser cookies
        if not use_cookies_first and (cookie_file or browser):
            gal_res_auth = _analyze_with_gallery_dl(url, detection, cookie_file, browser)
            if gal_res_auth.items:
                return gal_res_auth
            if gal_res_auth.needs_auth:
                return gal_res_auth

    # 4. yt-dlp primary extraction
    try:
        res = _analyze_with_ytdlp(
            url,
            detection,
            cookie_file if use_cookies_first else None,
            browser if use_cookies_first else None,
        )
        if res.items:
            return res
    except Exception as exc:
        err_str = str(exc)
        # Retry with cookies if public attempt failed
        if not use_cookies_first and (cookie_file or browser):
            try:
                res_auth = _analyze_with_ytdlp(url, detection, cookie_file, browser)
                if res_auth.items:
                    return res_auth
            except Exception as exc2:
                err_str = str(exc2)

        if is_auth_error(err_str):
            return AnalysisResult(
                original_url=url,
                detection=detection,
                title=url,
                needs_auth=True,
                auth_domain=domain_key_from_url(url),
                error="Este contenido requiere iniciar sesión. Se abrirá la ventana de inicio de sesión.",
            )

    # 5. Fallback for generic / unrecognized websites (or ads pages): inspect page for video/audio/img/iframes
    try:
        title, items = scan_webpage(url, deep=False, platform=detection.platform)
        if items:
            return AnalysisResult(
                original_url=url,
                detection=detection,
                title=title,
                items=items,
            )
        # Try deep scan automatically if shallow scan found nothing
        title, items = scan_webpage(url, deep=True, platform=detection.platform)
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=title,
            items=items,
            used_deep_scan=True,
            error=None if items else "No se detectaron medios. Prueba 'Buscar a fondo' con navegador integrado.",
        )
    except Exception as exc:
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=url,
            error=f"No se pudo analizar el enlace: {exc}",
        )
