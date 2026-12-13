"""Multi-theme glassmorphic QSS generator for Descargador Universal PC."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ThemePalette:
    id: str
    name: str
    bg_base: str
    glow_left: tuple[int, int, int, int]
    glow_right: tuple[int, int, int, int]
    glow_bottom: tuple[int, int, int, int]
    card_bg: str
    card_border: str
    surface: str
    surface_hover: str
    input_bg: str
    border: str
    text: str
    text_muted: str
    title_text: str
    accent_start: str
    accent_end: str
    accent_border: str
    accent_soft_bg: str
    pill_check_bg: str
    pill_check_border: str
    chip_hl_bg: str
    chip_hl_border: str
    chip_hl_text: str


THEMES: dict[str, ThemePalette] = {
    "cosmic_crimson": ThemePalette(
        id="cosmic_crimson",
        name="Cosmic Crimson (Original)",
        bg_base="#080B13",
        glow_left=(14, 165, 233, 45),
        glow_right=(168, 85, 247, 52),
        glow_bottom=(225, 29, 72, 34),
        card_bg="rgba(15, 19, 30, 236)",
        card_border="rgba(148, 163, 184, 34)",
        surface="#161B2B",
        surface_hover="#1E2538",
        input_bg="#0B0E17",
        border="#242C42",
        text="#E2E8F0",
        text_muted="#8E98B3",
        title_text="#FFFFFF",
        accent_start="#F43F5E",
        accent_end="#E11D48",
        accent_border="#FB7185",
        accent_soft_bg="rgba(225, 29, 72, 30)",
        pill_check_bg="rgba(124, 58, 237, 36)",
        pill_check_border="#8B5CF6",
        chip_hl_bg="rgba(56, 189, 248, 22)",
        chip_hl_border="rgba(56, 189, 248, 95)",
        chip_hl_text="#BAE6FD",
    ),
    "ocean_cyan": ThemePalette(
        id="ocean_cyan",
        name="Ocean Cyan",
        bg_base="#06101B",
        glow_left=(6, 182, 212, 55),
        glow_right=(59, 130, 246, 52),
        glow_bottom=(14, 165, 233, 38),
        card_bg="rgba(10, 22, 36, 236)",
        card_border="rgba(56, 189, 248, 42)",
        surface="#0F243B",
        surface_hover="#163252",
        input_bg="#071320",
        border="#1B3A5C",
        text="#E0F2FE",
        text_muted="#7DD3FC",
        title_text="#FFFFFF",
        accent_start="#06B6D4",
        accent_end="#2563EB",
        accent_border="#38BDF8",
        accent_soft_bg="rgba(6, 182, 212, 34)",
        pill_check_bg="rgba(6, 182, 212, 36)",
        pill_check_border="#22D3EE",
        chip_hl_bg="rgba(34, 211, 238, 28)",
        chip_hl_border="rgba(34, 211, 238, 105)",
        chip_hl_text="#A5F3FC",
    ),
    "emerald_matrix": ThemePalette(
        id="emerald_matrix",
        name="Emerald Neon",
        bg_base="#06110D",
        glow_left=(16, 185, 129, 50),
        glow_right=(20, 184, 166, 48),
        glow_bottom=(34, 197, 94, 34),
        card_bg="rgba(10, 25, 19, 238)",
        card_border="rgba(52, 211, 153, 40)",
        surface="#102B21",
        surface_hover="#163A2C",
        input_bg="#07140F",
        border="#1B4736",
        text="#ECFDF5",
        text_muted="#86EFAC",
        title_text="#FFFFFF",
        accent_start="#10B981",
        accent_end="#059669",
        accent_border="#34D399",
        accent_soft_bg="rgba(16, 185, 129, 34)",
        pill_check_bg="rgba(16, 185, 129, 36)",
        pill_check_border="#34D399",
        chip_hl_bg="rgba(52, 211, 153, 28)",
        chip_hl_border="rgba(52, 211, 153, 105)",
        chip_hl_text="#A7F3D0",
    ),
    "royal_purple": ThemePalette(
        id="royal_purple",
        name="Royal Purple",
        bg_base="#0B0718",
        glow_left=(139, 92, 246, 56),
        glow_right=(217, 70, 239, 48),
        glow_bottom=(99, 102, 241, 40),
        card_bg="rgba(20, 13, 38, 238)",
        card_border="rgba(167, 139, 250, 42)",
        surface="#20153D",
        surface_hover="#2B1D52",
        input_bg="#100A20",
        border="#382569",
        text="#F3E8FF",
        text_muted="#C4B5FD",
        title_text="#FFFFFF",
        accent_start="#9333EA",
        accent_end="#6366F1",
        accent_border="#C084FC",
        accent_soft_bg="rgba(147, 51, 234, 38)",
        pill_check_bg="rgba(168, 85, 247, 42)",
        pill_check_border="#C084FC",
        chip_hl_bg="rgba(192, 132, 252, 28)",
        chip_hl_border="rgba(192, 132, 252, 105)",
        chip_hl_text="#E9D5FF",
    ),
    "sunset_amber": ThemePalette(
        id="sunset_amber",
        name="Sunset Amber",
        bg_base="#130B07",
        glow_left=(245, 158, 11, 52),
        glow_right=(239, 68, 68, 48),
        glow_bottom=(249, 115, 22, 38),
        card_bg="rgba(28, 17, 12, 238)",
        card_border="rgba(251, 146, 60, 44)",
        surface="#2D1B12",
        surface_hover="#3D2418",
        input_bg="#170D08",
        border="#4D2E1E",
        text="#FEF3C7",
        text_muted="#FDBA74",
        title_text="#FFFFFF",
        accent_start="#F97316",
        accent_end="#EA580C",
        accent_border="#FB923C",
        accent_soft_bg="rgba(249, 115, 22, 36)",
        pill_check_bg="rgba(245, 158, 11, 36)",
        pill_check_border="#FBBF24",
        chip_hl_bg="rgba(251, 191, 36, 26)",
        chip_hl_border="rgba(251, 191, 36, 105)",
        chip_hl_text="#FDE68A",
    ),
    "light_frost": ThemePalette(
        id="light_frost",
        name="Light Frost (Claro)",
        bg_base="#EEF2F9",
        glow_left=(99, 102, 241, 38),
        glow_right=(244, 63, 94, 30),
        glow_bottom=(14, 165, 233, 30),
        card_bg="rgba(255, 255, 255, 240)",
        card_border="rgba(148, 163, 184, 90)",
        surface="#F1F5F9",
        surface_hover="#E2E8F0",
        input_bg="#F8FAFC",
        border="#CBD5E1",
        text="#1E293B",
        text_muted="#64748B",
        title_text="#0F172A",
        accent_start="#4F46E5",
        accent_end="#6366F1",
        accent_border="#818CF8",
        accent_soft_bg="rgba(79, 70, 229, 26)",
        pill_check_bg="rgba(79, 70, 229, 24)",
        pill_check_border="#6366F1",
        chip_hl_bg="rgba(79, 70, 229, 22)",
        chip_hl_border="rgba(79, 70, 229, 110)",
        chip_hl_text="#4338CA",
    ),
}


def get_theme(theme_id: str) -> ThemePalette:
    return THEMES.get(theme_id) or THEMES["cosmic_crimson"]


def build_qss(theme_id: str = "cosmic_crimson") -> str:
    t = get_theme(theme_id)
    is_light = theme_id == "light_frost"
    active_text = "#0F172A" if is_light else "#FFFFFF"
    pill_checked_text = "#312E81" if is_light else "#FFFFFF"

    return f"""
QMainWindow, QDialog {{
    background-color: {t.bg_base};
    color: {t.text};
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}}

QWidget {{
    color: {t.text};
    font-family: "Segoe UI", Arial, sans-serif;
}}

QFrame#HeaderCard, QFrame#PlatformBarCard, QFrame#MainCard, QFrame#Card {{
    background-color: {t.card_bg};
    border: 1px solid {t.card_border};
    border-radius: 16px;
}}

QFrame#PlatformBarCard {{
    border-radius: 14px;
}}

QLabel#AppTitle {{
    font-size: 20px;
    font-weight: 700;
    color: {t.title_text};
}}

QLabel#AppSubtitle {{
    font-size: 12px;
    color: {t.text_muted};
}}

QLabel#PlatformTitle {{
    font-size: 24px;
    font-weight: 800;
    color: {t.title_text};
}}

QLabel#SectionHeader {{
    font-size: 14px;
    font-weight: 700;
    color: {t.title_text};
}}

QLabel#FieldLabel {{
    font-size: 12px;
    font-weight: 700;
    color: {t.text};
}}

QLabel#FieldHint {{
    font-size: 12px;
    color: {t.text_muted};
}}

QLabel#VersionPill {{
    background-color: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: 11px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#StatusGreenPill {{
    background-color: rgba(16, 185, 129, 28);
    color: #10B981;
    border: 1px solid rgba(16, 185, 129, 95);
    border-radius: 11px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#StatusWarnPill {{
    background-color: rgba(245, 158, 11, 28);
    color: #D97706;
    border: 1px solid rgba(245, 158, 11, 95);
    border-radius: 11px;
    padding: 3px 11px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#FeatureChip {{
    background-color: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: 11px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 600;
}}

QLabel#FeatureChipHighlight {{
    background-color: {t.chip_hl_bg};
    color: {t.chip_hl_text};
    border: 1px solid {t.chip_hl_border};
    border-radius: 11px;
    padding: 4px 11px;
    font-size: 11px;
    font-weight: 600;
}}

QPushButton {{
    background-color: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: 9px;
    padding: 8px 14px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {t.surface_hover};
    border-color: {t.accent_border};
}}

QPushButton:disabled {{
    opacity: 0.5;
    color: {t.text_muted};
}}

QPushButton#GearBtn {{
    background-color: {t.surface};
    border: 1px solid {t.border};
    border-radius: 9px;
    padding: 7px 9px;
}}

QPushButton#GearBtn:hover {{
    background-color: {t.surface_hover};
    border-color: {t.accent_start};
}}

QPushButton#PrimaryBtn {{
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t.accent_start}, stop:1 {t.accent_end});
    color: #FFFFFF;
    border: 1px solid {t.accent_border};
    border-radius: 9px;
    padding: 9px 20px;
    font-weight: 700;
}}

QPushButton#PrimaryBtn:hover {{
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t.accent_end}, stop:1 {t.accent_start});
}}

QPushButton#AccentBtn {{
    background-color: rgba(14, 165, 164, 34);
    color: #14B8A6;
    border: 1px solid rgba(45, 212, 191, 105);
    border-radius: 9px;
    padding: 8px 15px;
    font-weight: 600;
}}

QPushButton#DangerBtn {{
    background-color: rgba(225, 29, 72, 28);
    color: #F43F5E;
    border: 1px solid rgba(244, 63, 94, 95);
    border-radius: 9px;
}}

QPushButton#AccountPillBtn {{
    background-color: {t.surface};
    color: {t.text_muted};
    border: 1px solid {t.border};
    border-radius: 14px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 600;
}}

QPushButton#AccountPillBtn:hover {{
    border-color: {t.accent_start};
    color: {t.title_text};
}}

QPushButton#PlatformBtn {{
    background-color: transparent;
    color: {t.text};
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 13px;
    font-weight: 600;
}}

QPushButton#PlatformBtn:hover {{
    background-color: {t.surface_hover};
}}

QPushButton#PlatformBtn[active="true"] {{
    background-color: {t.accent_soft_bg};
    color: {active_text};
    border: 1px solid {t.accent_start};
    font-weight: 700;
}}

QPushButton#SubTabBtn {{
    background-color: {t.surface};
    color: {t.text_muted};
    border: 1px solid {t.border};
    border-radius: 10px;
    padding: 10px 16px;
    font-size: 13px;
    font-weight: 600;
}}

QPushButton#SubTabBtn:hover {{
    background-color: {t.surface_hover};
    color: {t.title_text};
}}

QPushButton#SubTabBtn[active="true"] {{
    background-color: {t.surface_hover};
    color: {active_text};
    font-weight: 700;
    border: 1px solid {t.border};
    border-bottom: 3px solid {t.accent_start};
}}

QPushButton#OverlayBtn {{
    background-color: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: 8px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
}}

QCheckBox#PillCheck {{
    background-color: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: 9px;
    padding: 7px 13px;
    spacing: 8px;
    font-weight: 600;
}}

QCheckBox#PillCheck:checked {{
    background-color: {t.pill_check_bg};
    color: {pill_checked_text};
    border: 1px solid {t.pill_check_border};
}}

QCheckBox#PillCheck::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid {t.border};
    background-color: {t.input_bg};
}}

QCheckBox#PillCheck::indicator:checked {{
    background-color: {t.pill_check_border};
    border-color: {t.pill_check_border};
}}

QPushButton#AudioSubBar {{
    background-color: {t.surface};
    border: 1px solid {t.border};
    border-radius: 11px;
    padding: 11px 14px;
    text-align: left;
    color: {t.text};
}}

QPushButton#AudioSubBar:hover {{
    background-color: {t.surface_hover};
    border-color: {t.accent_start};
}}

QFrame#UrlBox {{
    background-color: {t.input_bg};
    border: 1px solid {t.border};
    border-radius: 12px;
}}

QLineEdit, QPlainTextEdit, QTextEdit, QComboBox, QSpinBox {{
    background-color: {t.input_bg};
    color: {t.text};
    border: 1px solid {t.border};
    border-radius: 10px;
    padding: 9px 12px;
    selection-background-color: {t.accent_start};
}}

QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
    border-color: {t.accent_start};
}}

QComboBox::drop-down {{
    border: none;
    width: 28px;
}}

QComboBox QAbstractItemView {{
    background-color: {t.surface};
    color: {t.text};
    border: 1px solid {t.border};
    selection-background-color: {t.accent_start};
}}

QTableWidget, QTreeWidget, QListWidget {{
    background-color: {t.input_bg};
    border: 1px solid {t.border};
    border-radius: 10px;
    gridline-color: {t.surface};
    alternate-background-color: {t.surface};
}}

QHeaderView::section {{
    background-color: {t.surface};
    color: {t.text_muted};
    border: none;
    border-bottom: 1px solid {t.border};
    padding: 8px 10px;
    font-weight: 600;
}}

QProgressBar {{
    background-color: {t.surface};
    border: none;
    border-radius: 5px;
    height: 10px;
    text-align: center;
    color: #FFFFFF;
    font-size: 10px;
}}

QProgressBar::chunk {{
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {t.accent_start}, stop:1 {t.accent_end});
    border-radius: 5px;
}}

QGroupBox {{
    border: 1px solid {t.border};
    border-radius: 12px;
    margin-top: 12px;
    padding: 14px 12px 12px 12px;
    font-weight: 700;
    color: {t.text};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}}

QScrollArea {{
    border: none;
    background-color: transparent;
}}
"""


DARK_THEME_QSS = build_qss("cosmic_crimson")
