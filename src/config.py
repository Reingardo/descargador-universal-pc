"""Application configuration and persistent settings."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from src.models import SubtitleStyle


def get_app_data_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".descargador_universal")
    app_dir = base / "DescargadorUniversalPC"
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


def get_default_download_dir() -> Path:
    downloads = Path.home() / "Downloads" / "DescargadorUniversal"
    downloads.mkdir(parents=True, exist_ok=True)
    return downloads


class AppConfig:
    """Manages persistent JSON configuration."""

    def __init__(self, config_path: Path | None = None) -> None:
        self.app_dir = get_app_data_dir()
        self.config_path = config_path or (self.app_dir / "settings.json")
        self.cookies_dir = self.app_dir / "cookies"
        self.cookies_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.app_dir / "history.db"
        self.data: dict[str, Any] = self._defaults()
        self.load()

    def _defaults(self) -> dict[str, Any]:
        return {
            "output_dir": str(get_default_download_dir()),
            "browser_for_cookies": "auto",
            "auto_group_folder": True,
            "auto_zip": False,
            "max_compatibility_h264": False,
            "keep_original_audio": True,
            "include_spanish_dub": True,
            "preferred_audio_lang": "es",
            "embed_subtitles": False,
            "subtitle_langs": ["es", "en"],
            "subtitle_style": SubtitleStyle().to_dict(),
            "gdrive_office_format": "office",
            "tiktok_watermark": False,
            "default_quality": "1080p",
            "default_container": "mp4",
            "language": "es",
            "theme": "cosmic_crimson",
        }

    def load(self) -> None:
        if self.config_path.exists():
            try:
                loaded = json.loads(self.config_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
            except Exception:
                pass

    def save(self) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.data[key] = value
        self.save()

    def get_subtitle_style(self) -> SubtitleStyle:
        raw = self.data.get("subtitle_style")
        if isinstance(raw, dict):
            return SubtitleStyle.from_dict(raw)
        return SubtitleStyle()

    def set_subtitle_style(self, style: SubtitleStyle) -> None:
        self.data["subtitle_style"] = style.to_dict()
        self.save()
