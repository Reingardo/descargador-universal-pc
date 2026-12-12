"""Modal dialog for configuring Audio languages, Soft Subtitles style, and Auto-grouping/ZIP."""
from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)

from src.config import AppConfig
from src.models import SubtitleStyle


class AudioSubtitlesDialog(QDialog):
    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("Audio, subtítulos y organización")
        self.resize(520, 520)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        # 1. Audio e idiomas
        audio_group = QGroupBox("Audio e idiomas")
        audio_form = QFormLayout(audio_group)

        self.audio_lang_combo = QComboBox()
        self.audio_lang_combo.addItems(["es", "en", "pt", "fr", "de", "it", "ja", "original"])
        self.audio_lang_combo.setCurrentText(self.config.get("preferred_audio_lang", "es"))
        audio_form.addRow("Idioma preferido:", self.audio_lang_combo)

        self.keep_orig_check = QCheckBox("Conservar audio original como segunda pista")
        self.keep_orig_check.setChecked(bool(self.config.get("keep_original_audio", True)))
        audio_form.addRow(self.keep_orig_check)

        self.spanish_dub_check = QCheckBox("Incluir doblaje en español de la plataforma si existe")
        self.spanish_dub_check.setChecked(bool(self.config.get("include_spanish_dub", True)))
        audio_form.addRow(self.spanish_dub_check)
        layout.addWidget(audio_group)

        # 2. Subtítulos activables
        sub_group = QGroupBox("Subtítulos activables (pistas encendibles en el reproductor)")
        sub_form = QFormLayout(sub_group)
        style = self.config.get_subtitle_style()

        self.embed_subs_check = QCheckBox("Incluir pistas de subtítulos activables")
        self.embed_subs_check.setChecked(bool(self.config.get("embed_subtitles", False)))
        sub_form.addRow(self.embed_subs_check)

        self.sub_langs_edit = QLineEdit(", ".join(self.config.get("subtitle_langs", ["es", "en"])))
        self.sub_langs_edit.setPlaceholderText("es, en")
        sub_form.addRow("Idiomas:", self.sub_langs_edit)

        self.sub_font_combo = QComboBox()
        self.sub_font_combo.addItems(["Arial", "Segoe UI", "Roboto", "Calibri", "Verdana", "Tahoma"])
        self.sub_font_combo.setCurrentText(style.font_name)
        sub_form.addRow("Fuente:", self.sub_font_combo)

        self.sub_size_spin = QSpinBox()
        self.sub_size_spin.setRange(12, 64)
        self.sub_size_spin.setValue(style.font_size)
        sub_form.addRow("Tamaño:", self.sub_size_spin)

        color_row = QHBoxLayout()
        self._text_color = style.text_color
        self._bg_color = style.background_color
        self.text_color_btn = QPushButton(f"Texto: {self._text_color}")
        self.text_color_btn.clicked.connect(self._pick_text_color)
        self.bg_color_btn = QPushButton(f"Fondo: {self._bg_color}")
        self.bg_color_btn.clicked.connect(self._pick_bg_color)
        color_row.addWidget(self.text_color_btn)
        color_row.addWidget(self.bg_color_btn)
        sub_form.addRow("Colores:", color_row)

        self.bg_opacity_spin = QSpinBox()
        self.bg_opacity_spin.setRange(0, 100)
        self.bg_opacity_spin.setSuffix("%")
        self.bg_opacity_spin.setValue(style.background_opacity)
        sub_form.addRow("Opacidad de fondo:", self.bg_opacity_spin)
        layout.addWidget(sub_group)

        # 3. Agrupación automática y ZIP
        org_group = QGroupBox("Agrupación automática de fotos y archivos")
        org_layout = QVBoxLayout(org_group)
        self.auto_group_check = QCheckBox("Guardar varios elementos en una carpeta con el nombre de la publicación")
        self.auto_group_check.setChecked(bool(self.config.get("auto_group_folder", True)))
        org_layout.addWidget(self.auto_group_check)

        self.auto_zip_check = QCheckBox("Comprimir automáticamente en ZIP al terminar")
        self.auto_zip_check.setChecked(bool(self.config.get("auto_zip", False)))
        org_layout.addWidget(self.auto_zip_check)
        layout.addWidget(org_group)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        save_btn = QPushButton("Guardar cambios")
        save_btn.setObjectName("PrimaryBtn")
        save_btn.clicked.connect(self._save_and_accept)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

    def _pick_text_color(self) -> None:
        c = QColorDialog.getColor(parent=self, title="Color de texto de subtítulos")
        if c.isValid():
            self._text_color = c.name().upper()
            self.text_color_btn.setText(f"Texto: {self._text_color}")

    def _pick_bg_color(self) -> None:
        c = QColorDialog.getColor(parent=self, title="Color de fondo de subtítulos")
        if c.isValid():
            self._bg_color = c.name().upper()
            self.bg_color_btn.setText(f"Fondo: {self._bg_color}")

    def _save_and_accept(self) -> None:
        langs = [x.strip() for x in self.sub_langs_edit.text().split(",") if x.strip()] or ["es", "en"]
        style = SubtitleStyle(
            font_name=self.sub_font_combo.currentText(),
            font_size=self.sub_size_spin.value(),
            text_color=self._text_color,
            background_color=self._bg_color,
            background_opacity=self.bg_opacity_spin.value(),
        )
        self.config.set("preferred_audio_lang", self.audio_lang_combo.currentText())
        self.config.set("keep_original_audio", self.keep_orig_check.isChecked())
        self.config.set("include_spanish_dub", self.spanish_dub_check.isChecked())
        self.config.set("embed_subtitles", self.embed_subs_check.isChecked())
        self.config.set("subtitle_langs", langs)
        self.config.set_subtitle_style(style)
        self.config.set("auto_group_folder", self.auto_group_check.isChecked())
        self.config.set("auto_zip", self.auto_zip_check.isChecked())
        self.accept()
