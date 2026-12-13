"""Crisp inline SVG icons for platforms, header logo, and action buttons."""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

_BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
_ASSETS_DIR = _BASE_DIR / "assets"
APP_LOGO_PATH = _ASSETS_DIR / "app_logo.png"
APP_LOGO_ICO_PATH = _ASSETS_DIR / "app_logo.ico"


def get_app_logo_pixmap(size: int = 48) -> QPixmap:
    if APP_LOGO_PATH.exists():
        pm = QPixmap(str(APP_LOGO_PATH))
        if not pm.isNull():
            return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    return svg_to_pixmap(APP_LOGO_SVG, size)


def get_app_logo_icon() -> QIcon:
    if APP_LOGO_ICO_PATH.exists():
        return QIcon(str(APP_LOGO_ICO_PATH))
    if APP_LOGO_PATH.exists():
        return QIcon(str(APP_LOGO_PATH))
    return svg_to_icon(APP_LOGO_SVG, 64)


def svg_to_pixmap(svg_str: str, size: int = 20) -> QPixmap:
    renderer = QSvgRenderer(QByteArray(svg_str.encode("utf-8")))
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    painter = QPainter(pm)
    renderer.render(painter)
    painter.end()
    return pm


def svg_to_icon(svg_str: str, size: int = 20) -> QIcon:
    return QIcon(svg_to_pixmap(svg_str, size))


APP_LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#3B2E7E"/>
      <stop offset="50%" stop-color="#222548"/>
      <stop offset="100%" stop-color="#17385B"/>
    </linearGradient>
    <linearGradient id="cloud" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#A855F7"/>
      <stop offset="55%" stop-color="#6366F1"/>
      <stop offset="100%" stop-color="#22D3EE"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="60" height="60" rx="14" fill="url(#bg)" stroke="#6366F1" stroke-opacity="0.45" stroke-width="2"/>
  <path d="M44 43H22a10 10 0 0 1-1.5-19.88A13 13 0 0 1 45.4 26.2 8.5 8.5 0 0 1 44 43z" fill="url(#cloud)"/>
  <path d="M32 25v14m0 0l-5.5-5.5M32 39l5.5-5.5" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</svg>
"""

PLATFORM_SVGS = {
    "YouTube": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <rect x="2" y="5" width="20" height="14" rx="4" fill="#FF1E42"/>
      <polygon points="10,9 16,12 10,15" fill="#FFFFFF"/>
    </svg>""",
    "TikTok": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <path d="M14 4v10.2a3.5 3.5 0 1 1-2.5-3.35V8.3A6 6 0 1 0 16.5 14V8.8a6.2 6.2 0 0 0 3.5 1.1V7.3A3.8 3.8 0 0 1 16.5 4H14z" fill="#25F4EE" transform="translate(-0.7,-0.4)"/>
      <path d="M14 4v10.2a3.5 3.5 0 1 1-2.5-3.35V8.3A6 6 0 1 0 16.5 14V8.8a6.2 6.2 0 0 0 3.5 1.1V7.3A3.8 3.8 0 0 1 16.5 4H14z" fill="#FE2C55" transform="translate(0.7,0.4)"/>
      <path d="M14 4v10.2a3.5 3.5 0 1 1-2.5-3.35V8.3A6 6 0 1 0 16.5 14V8.8a6.2 6.2 0 0 0 3.5 1.1V7.3A3.8 3.8 0 0 1 16.5 4H14z" fill="#FFFFFF"/>
    </svg>""",
    "Instagram": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <defs>
        <linearGradient id="ig" x1="0" y1="1" x2="1" y2="0">
          <stop offset="0%" stop-color="#F59E0B"/>
          <stop offset="50%" stop-color="#EC4899"/>
          <stop offset="100%" stop-color="#8B5CF6"/>
        </linearGradient>
      </defs>
      <rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="url(#ig)" stroke-width="2.2"/>
      <circle cx="12" cy="12" r="4" fill="none" stroke="url(#ig)" stroke-width="2.2"/>
      <circle cx="17.2" cy="6.8" r="1.3" fill="#EC4899"/>
    </svg>""",
    "Facebook": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <path d="M14 13.5h2.5l1-4H14v-2c0-1.03 0-2 2-2h1.5V2.14c-.326-.043-1.557-.14-2.857-.14C11.928 2 10 3.657 10 6.7v2.8H7v4h3V22h4v-8.5z" fill="#3B82F6"/>
    </svg>""",
    "Pinterest": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <circle cx="12" cy="12" r="9.5" fill="#E11D48"/>
      <path d="M12.3 7.2c-2.6 0-4.2 1.8-4.2 3.8 0 1 .4 2 1.2 2.3.1.1.2 0 .3-.1l.2-.9c0-.1 0-.2-.1-.3-.2-.3-.4-.7-.4-1.2 0-1.3 1-2.4 2.7-2.4 1.4 0 2.3.9 2.3 2.1 0 1.6-.8 2.8-1.9 2.8-.6 0-1-.5-.9-1.1.2-.7.5-1.5.5-2 0-.5-.2-.8-.7-.8-.6 0-1.1.6-1.1 1.4 0 .5.2.9.2.9l-.7 3.1c-.2.9-.1 2 0 2.1h.1c.1-.1 1-1.3 1.2-2.2l.4-1.5c.3.5 1 .9 1.7.9 2.2 0 3.7-2 3.7-4.5 0-2.1-1.8-3.4-4.5-3.4z" fill="#FFFFFF"/>
    </svg>""",
    "Drive": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <polygon points="8.5,4 15.5,4 21.5,14.5 14.5,14.5" fill="#FACC15"/>
      <polygon points="8.5,4 12,10 6,20 2.5,14.5" fill="#22C55E"/>
      <polygon points="6,20 18,20 21.5,14.5 9.5,14.5" fill="#3B82F6"/>
    </svg>""",
    "Universal": """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
      <circle cx="12" cy="12" r="9" fill="none" stroke="#38BDF8" stroke-width="2"/>
      <ellipse cx="12" cy="12" rx="4" ry="9" fill="none" stroke="#38BDF8" stroke-width="1.6"/>
      <line x1="3.5" y1="9" x2="20.5" y2="9" stroke="#38BDF8" stroke-width="1.5"/>
      <line x1="3.5" y1="15" x2="20.5" y2="15" stroke="#38BDF8" stroke-width="1.5"/>
    </svg>""",
}

HEADPHONES_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M4 13v4a2 2 0 0 0 2 2h1a1 1 0 0 0 1-1v-4a1 1 0 0 0-1-1H4zm16 0h-3a1 1 0 0 0-1 1v4a1 1 0 0 0 1 1h1a2 2 0 0 0 2-2v-4z" fill="#22D3EE"/>
  <path d="M4 13a8 8 0 0 1 16 0" fill="none" stroke="#22D3EE" stroke-width="2" stroke-linecap="round"/>
</svg>
"""

HISTORY_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="8.5" fill="none" stroke="#CBD5E1" stroke-width="2"/>
  <path d="M12 7.5V12l3 2" fill="none" stroke="#CBD5E1" stroke-width="2" stroke-linecap="round"/>
</svg>
"""

REFRESH_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M20 12a8 8 0 1 1-2.34-5.66L20 8.5M20 4v4.5h-4.5" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

PASTE_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <rect x="6" y="5" width="12" height="15" rx="2" fill="none" stroke="#CBD5E1" stroke-width="1.8"/>
  <path d="M9 5V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v1" fill="none" stroke="#CBD5E1" stroke-width="1.8"/>
</svg>
"""

CLEAN_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M4 19h16M7 16l8.5-8.5a2 2 0 0 1 2.8 0l1.2 1.2a2 2 0 0 1 0 2.8L11 19H7v-3z" fill="none" stroke="#CBD5E1" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

FOLDER_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7z" fill="none" stroke="#CBD5E1" stroke-width="1.8"/>
</svg>
"""

EXTERNAL_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <path d="M14 5h5v5M10 14L19 5M19 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5" fill="none" stroke="#CBD5E1" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

GEAR_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
  <circle cx="12" cy="12" r="3.2" fill="none" stroke="#CBD5E1" stroke-width="2"/>
  <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.08a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51h.08a1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.08a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z" fill="none" stroke="#CBD5E1" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""
