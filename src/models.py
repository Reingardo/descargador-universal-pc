"""Data models for Descargador Universal PC."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Platform(str, Enum):
    YOUTUBE = "YouTube"
    TIKTOK = "TikTok"
    TIKTOK_ADS = "TikTok Centro Creativo"
    INSTAGRAM = "Instagram"
    FACEBOOK = "Facebook"
    FACEBOOK_ADS = "Facebook Biblioteca de Anuncios"
    PINTEREST = "Pinterest"
    GOOGLE_DRIVE = "Google Drive"
    X = "X / Twitter"
    VIMEO = "Vimeo"
    REDDIT = "Reddit"
    GENERIC = "Web Genérica"


class MediaType(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"
    IMAGE = "imagen"
    DOCUMENT = "documento"
    IFRAME = "iframe"
    UNKNOWN = "otro"


class DownloadStatus(str, Enum):
    QUEUED = "En cola"
    DOWNLOADING = "Descargando"
    PROCESSING = "Procesando"
    COMPLETED = "Completado"
    FAILED = "Error"
    CANCELLED = "Cancelado"


@dataclass
class SubtitleStyle:
    font_name: str = "Arial"
    font_size: int = 24
    text_color: str = "#FFFFFF"       # Hex RGB
    background_color: str = "#000000"  # Hex RGB
    background_opacity: int = 65      # 0..100
    outline_size: int = 2

    def to_dict(self) -> dict[str, Any]:
        return {
            "font_name": self.font_name,
            "font_size": self.font_size,
            "text_color": self.text_color,
            "background_color": self.background_color,
            "background_opacity": self.background_opacity,
            "outline_size": self.outline_size,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SubtitleStyle":
        return cls(
            font_name=data.get("font_name", "Arial"),
            font_size=int(data.get("font_size", 24)),
            text_color=data.get("text_color", "#FFFFFF"),
            background_color=data.get("background_color", "#000000"),
            background_opacity=int(data.get("background_opacity", 65)),
            outline_size=int(data.get("outline_size", 2)),
        )


@dataclass
class AudioTrackInfo:
    language: str
    label: str
    format_id: str = ""
    is_dubbed: bool = False
    is_original: bool = False


@dataclass
class SubtitleTrackInfo:
    language: str
    label: str
    is_auto: bool = False


@dataclass
class MediaItem:
    id: str
    url: str
    title: str
    media_type: MediaType
    platform: Platform
    thumbnail: str = ""
    duration: float | None = None
    resolution: str = ""
    ext: str = ""
    index: int | None = None
    source_url: str = ""
    direct_url: str = ""
    filesize_approx: int | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class DetectionInfo:
    url: str
    platform: Platform
    requires_auth_maybe: bool = False
    is_collection_hint: bool = False
    points_to_single_in_collection: bool = False
    single_item_identifier: str | None = None
    collection_url: str | None = None
    gdrive_kind: str | None = None  # file | folder | docs | sheets | slides
    gdrive_id: str | None = None


@dataclass
class AnalysisResult:
    original_url: str
    detection: DetectionInfo
    title: str
    items: list[MediaItem] = field(default_factory=list)
    available_qualities: list[str] = field(default_factory=list)
    audio_tracks: list[AudioTrackInfo] = field(default_factory=list)
    subtitle_tracks: list[SubtitleTrackInfo] = field(default_factory=list)
    needs_auth: bool = False
    auth_domain: str = ""
    used_deep_scan: bool = False
    error: str | None = None
    raw_info: dict[str, Any] = field(default_factory=dict)

    @property
    def is_multi_item(self) -> bool:
        return len(self.items) > 1


@dataclass
class DownloadOptions:
    output_dir: str
    # Video / Audio format
    container: str = "mp4"            # mp4, mkv, webm, mp3, m4a, original
    quality: str = "1080p"            # 720p, 1080p, 1440p, 2160p (4K), 4320p (8K), best
    max_compatibility_h264: bool = False
    save_thumbnail: bool = False
    embed_metadata: bool = True
    audio_only: bool = False
    # TikTok specific
    tiktok_watermark: bool = False    # False = sin marca de agua
    # Audio & languages
    preferred_audio_lang: str = "es"  # e.g., "es", "en", "original"
    keep_original_audio: bool = True
    include_spanish_dub: bool = True
    # Subtitles (soft, activables)
    embed_subtitles: bool = False
    subtitle_langs: list[str] = field(default_factory=lambda: ["es", "en"])
    subtitle_style: SubtitleStyle = field(default_factory=SubtitleStyle)
    # Google Drive export
    gdrive_office_format: str = "office"  # "office" (docx/xlsx/pptx) or "pdf"
    # Grouping & ZIP
    auto_group_folder: bool = True
    auto_zip: bool = False
    # Single item vs full collection
    download_single_only: bool = False
    selected_item_ids: list[str] = field(default_factory=list)
    # Session
    browser_for_cookies: str = "auto"  # auto, edge, chrome, brave, firefox, none
    cookie_file: str | None = None


@dataclass
class HistoryEntry:
    id: int | None
    original_url: str
    title: str
    platform: str
    media_type: str
    output_path: str
    item_count: int
    created_at: str
