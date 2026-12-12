"""Google Drive, Folders, Docs, Sheets, and Slides analyzer & downloader."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

import requests

from src.models import AnalysisResult, DetectionInfo, MediaItem, MediaType, Platform


_EXPORT_MAP = {
    "docs": {
        "office": ("docx", "https://docs.google.com/document/d/{id}/export?format=docx"),
        "pdf": ("pdf", "https://docs.google.com/document/d/{id}/export?format=pdf"),
        "label": "Google Docs",
    },
    "sheets": {
        "office": ("xlsx", "https://docs.google.com/spreadsheets/d/{id}/export?format=xlsx"),
        "pdf": ("pdf", "https://docs.google.com/spreadsheets/d/{id}/export?format=pdf"),
        "label": "Google Sheets",
    },
    "slides": {
        "office": ("pptx", "https://docs.google.com/presentation/d/{id}/export?format=pptx"),
        "pdf": ("pdf", "https://docs.google.com/presentation/d/{id}/export?format=pdf"),
        "label": "Google Slides",
    },
}


def sanitize_filename(name: str, max_len: int = 110) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", (name or "").strip())
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" .")
    return (cleaned[:max_len] or "archivo")


def _fetch_page_title(url: str) -> str:
    try:
        r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        m = re.search(r"<title>(.*?)</title>", r.text, re.IGNORECASE | re.DOTALL)
        if m:
            raw = m.group(1).strip()
            for suffix in (" - Google Drive", " - Google Docs", " - Google Sheets", " - Google Slides", " - Documentos de Google", " - Hojas de cálculo de Google", " - Presentaciones de Google"):
                if raw.endswith(suffix):
                    raw = raw[: -len(suffix)].strip()
            return raw or "Google Drive"
    except Exception:
        pass
    return "Google Drive"


def analyze_gdrive_url(url: str, detection: DetectionInfo) -> AnalysisResult:
    kind = detection.gdrive_kind or "file"
    gid = detection.gdrive_id or ""
    title = _fetch_page_title(url)

    if kind in _EXPORT_MAP:
        label = _EXPORT_MAP[kind]["label"]
        item = MediaItem(
            id=gid or "gdrive-doc",
            url=url,
            source_url=url,
            title=f"{title} ({label})",
            media_type=MediaType.DOCUMENT,
            platform=Platform.GOOGLE_DRIVE,
            ext="docx/pdf" if kind == "docs" else ("xlsx/pdf" if kind == "sheets" else "pptx/pdf"),
            index=1,
            extra={"gdrive_kind": kind, "gdrive_id": gid},
        )
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=title,
            items=[item],
            available_qualities=["Office", "PDF"],
        )

    if kind == "folder":
        item = MediaItem(
            id=gid or "gdrive-folder",
            url=url,
            source_url=url,
            title=f"Carpeta de Google Drive: {title}",
            media_type=MediaType.DOCUMENT,
            platform=Platform.GOOGLE_DRIVE,
            ext="carpeta",
            index=1,
            extra={"gdrive_kind": "folder", "gdrive_id": gid},
        )
        return AnalysisResult(
            original_url=url,
            detection=detection,
            title=title,
            items=[item],
            available_qualities=["Original"],
        )

    item = MediaItem(
        id=gid or "gdrive-file",
        url=url,
        source_url=url,
        title=title,
        media_type=MediaType.DOCUMENT,
        platform=Platform.GOOGLE_DRIVE,
        ext="original",
        index=1,
        extra={"gdrive_kind": "file", "gdrive_id": gid},
    )
    return AnalysisResult(
        original_url=url,
        detection=detection,
        title=title,
        items=[item],
        available_qualities=["Original"],
    )


def download_gdrive(
    url: str,
    detection: DetectionInfo,
    output_dir: Path,
    title: str,
    office_format: str = "office",
    progress_cb: Callable[[float, str], None] | None = None,
) -> Path:
    """Download a Google Drive file, folder, or exported Doc/Sheet/Slide."""
    import gdown

    output_dir.mkdir(parents=True, exist_ok=True)
    kind = detection.gdrive_kind or "file"
    gid = detection.gdrive_id

    # 1. Docs / Sheets / Slides export
    if kind in _EXPORT_MAP and gid:
        fmt_key = "pdf" if office_format == "pdf" else "office"
        ext, tmpl = _EXPORT_MAP[kind][fmt_key]
        export_url = tmpl.format(id=gid)
        dest = output_dir / f"{sanitize_filename(title)}.{ext}"
        if progress_cb:
            progress_cb(15.0, f"Exportando {kind} como .{ext}...")
        with requests.get(export_url, stream=True, timeout=60, headers={"User-Agent": "Mozilla/5.0"}) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length", 0) or 0)
            written = 0
            with dest.open("wb") as f:
                for chunk in r.iter_content(chunk_size=65536):
                    if chunk:
                        f.write(chunk)
                        written += len(chunk)
                        if total and progress_cb:
                            progress_cb(min(99.0, written * 100.0 / total), f"Descargando .{ext}...")
        if progress_cb:
            progress_cb(100.0, "Completado")
        return dest

    # 2. Folder download
    if kind == "folder":
        folder_dest = output_dir / sanitize_filename(title or "GoogleDrive_Carpeta")
        folder_dest.mkdir(parents=True, exist_ok=True)
        if progress_cb:
            progress_cb(10.0, "Descargando carpeta completa de Google Drive...")
        gdown.download_folder(url=url, output=str(folder_dest), quiet=True, use_cookies=False)
        if progress_cb:
            progress_cb(100.0, "Carpeta descargada")
        return folder_dest

    # 3. Single file download
    if progress_cb:
        progress_cb(10.0, "Descargando archivo de Google Drive...")
    out_path = gdown.download(
        url=url,
        output=str(output_dir) + "/",
        quiet=True,
        fuzzy=True,
    )
    if progress_cb:
        progress_cb(100.0, "Archivo descargado")
    return Path(out_path) if out_path else output_dir
