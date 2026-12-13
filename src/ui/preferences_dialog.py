"""Preferences modal opened from the Gear icon: Language & Theme switcher with live preview."""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from src.config import AppConfig
from src.i18n import LANGUAGES, tr
from src.ui.theme import THEMES, ThemePalette


class ThemeCardButton(QPushButton):
    """Clickable theme preview card showing the theme's background and accent colors."""

    def __init__(self, palette: ThemePalette, selected: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.theme_id = palette.id
        self.palette_data = palette
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(54)
        self.setText(f"  ●  {palette.name}")
        self.set_selected(selected)

    def set_selected(self, selected: bool) -> None:
        p = self.palette_data
        border = f"2px solid {p.accent_start}" if selected else f"1px solid {p.border}"
        self.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {p.bg_base};
                color: {p.title_text};
                border: {border};
                border-radius: 10px;
                text-align: left;
                padding: 10px 12px;
                font-weight: {'700' if selected else '600'};
            }}
            QPushButton:hover {{
                border: 2px solid {p.accent_border};
            }}
            """
        )


class PreferencesDialog(QDialog):
    def __init__(
        self,
        config: AppConfig,
        on_theme_changed: Callable[[str], None],
        on_language_changed: Callable[[str], None],
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.config = config
        self.on_theme_changed = on_theme_changed
        self.on_language_changed = on_language_changed
        self.current_lang = self.config.get("language", "es")
        self.current_theme = self.config.get("theme", "cosmic_crimson")

        self.resize(520, 440)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)

        # 1. Language Group
        self.lang_group = QGroupBox()
        lang_form = QFormLayout(self.lang_group)
        self.lang_label = QLabel()
        self.lang_combo = QComboBox()
        for code, display in LANGUAGES.items():
            self.lang_combo.addItem(display, code)
        idx = self.lang_combo.findData(self.current_lang)
        if idx >= 0:
            self.lang_combo.setCurrentIndex(idx)
        self.lang_combo.currentIndexChanged.connect(self._on_lang_selected)
        lang_form.addRow(self.lang_label, self.lang_combo)
        layout.addWidget(self.lang_group)

        # 2. Themes Group (2x3 visual color cards)
        self.theme_group = QGroupBox()
        grid = QGridLayout(self.theme_group)
        grid.setSpacing(10)
        self.theme_cards: dict[str, ThemeCardButton] = {}
        for i, (tid, pal) in enumerate(THEMES.items()):
            card = ThemeCardButton(pal, selected=(tid == self.current_theme))
            card.clicked.connect(lambda _=False, t=tid: self._on_theme_selected(t))
            grid.addWidget(card, i // 2, i % 2)
            self.theme_cards[tid] = card
        layout.addWidget(self.theme_group)

        self.hint_lbl = QLabel()
        self.hint_lbl.setObjectName("FieldHint")
        self.hint_lbl.setWordWrap(True)
        layout.addWidget(self.hint_lbl)

        layout.addStretch()

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.close_btn = QPushButton()
        self.close_btn.setObjectName("PrimaryBtn")
        self.close_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.close_btn)
        layout.addLayout(btn_row)

        self._retranslate()

    def _retranslate(self) -> None:
        lang = self.current_lang
        self.setWindowTitle(tr(lang, "prefs_title"))
        self.lang_group.setTitle(tr(lang, "prefs_lang_group"))
        self.lang_label.setText(tr(lang, "prefs_lang_label"))
        self.theme_group.setTitle(tr(lang, "prefs_theme_group"))
        self.hint_lbl.setText(tr(lang, "prefs_preview_hint"))
        self.close_btn.setText(tr(lang, "close"))

    def _on_lang_selected(self) -> None:
        code = self.lang_combo.currentData()
        if code and code != self.current_lang:
            self.current_lang = code
            self.config.set("language", code)
            self.on_language_changed(code)
            self._retranslate()

    def _on_theme_selected(self, theme_id: str) -> None:
        self.current_theme = theme_id
        self.config.set("theme", theme_id)
        for tid, card in self.theme_cards.items():
            card.set_selected(tid == theme_id)
        self.on_theme_changed(theme_id)
