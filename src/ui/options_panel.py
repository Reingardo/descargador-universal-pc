"""Download options panel covering all platform-specific and universal features."""
from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from src.config import AppConfig
from src.models import AnalysisResult, DownloadOptions, Platform, SubtitleStyle


class OptionsPanel(QScrollArea):
    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self.setWidgetResizable(True)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(10)

        # 1. Formato y Calidad
        fmt_group = QGroupBox("Formato y calidad")
        fmt_form = QFormLayout(fmt_group)

        self.container_combo = QComboBox()
        self.container_combo.addItems(["mp4", "mkv", "webm", "mp3", "m4a", "original"])
        self.container_combo.setCurrentText(self.config.get("default_container", "mp4"))
        fmt_form.addRow("Formato:", self.container_combo)

        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["4320p (8K)", "2160p (4K)", "1440p (2K)", "1080p", "720p", "Máxima"])
        self.quality_combo.setCurrentText(self.config.get("default_quality", "1080p"))
        fmt_form.addRow("Calidad:", self.quality_combo)

        self.h264_check = QCheckBox("Máxima compatibilidad (H.264)")
        self.h264_check.setChecked(bool(self.config.get("max_compatibility_h264", False)))
        fmt_form.addRow(self.h264_check)

        self.tiktok_wm_check = QCheckBox("TikTok: conservar marca de agua")
        self.tiktok_wm_check.setChecked(bool(self.config.get("tiktok_watermark", False)))
        fmt_form.addRow(self.tiktok_wm_check)

        self.gdrive_fmt_combo = QComboBox()
        self.gdrive_fmt_combo.addItems(["Office (.docx / .xlsx / .pptx)", "PDF (.pdf)"])
        if self.config.get("gdrive_office_format") == "pdf":
            self.gdrive_fmt_combo.setCurrentIndex(1)
        fmt_form.addRow("Google Docs/Sheets/Slides:", self.gdrive_fmt_combo)

        layout.addWidget(fmt_group)

        # 2. Audio e idiomas
        audio_group = QGroupBox("Audio e idiomas")
        audio_form = QFormLayout(audio_group)

        self.audio_lang_combo = QComboBox()
        self.audio_lang_combo.addItems(["es", "en", "pt", "fr", "de", "it", "ja", "original"])
        self.audio_lang_combo.setCurrentText(self.config.get("preferred_audio_lang", "es"))
        audio_form.addRow("Idioma preferido:", self.audio_lang_combo)

        self.keep_orig_audio_check = QCheckBox("Conservar audio original como segunda pista")
        self.keep_orig_audio_check.setChecked(bool(self.config.get("keep_original_audio", True)))
        audio_form.addRow(self.keep_orig_audio_check)

        self.spanish_dub_check = QCheckBox("Incluir doblaje en español si existe")
        self.spanish_dub_check.setChecked(bool(self.config.get("include_spanish_dub", True)))
        audio_form.addRow(self.spanish_dub_check)

        layout.addWidget(audio_group)

        # 3. Subtítulos activables
        sub_group = QGroupBox("Subtítulos activables (pistas suaves)")
        sub_form = QFormLayout(sub_group)
        style = self.config.get_subtitle_style()

        self.embed_subs_check = QCheckBox("Guardar subtítulos activables en el reproductor")
        self.embed_subs_check.setChecked(bool(self.config.get("embed_subtitles", False)))
        sub_form.addRow(self.embed_subs_check)

        self.sub_langs_edit = QLineEdit(", ".join(self.config.get("subtitle_langs", ["es", "en"])))
        self.sub_langs_edit.setPlaceholderText("Ej: es, en")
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
        sub_form.addRow("Opacidad fondo:", self.bg_opacity_spin)

        layout.addWidget(sub_group)

        # 4. Agrupación automática y ZIP
        org_group = QGroupBox("Organización automática")
        org_layout = QVBoxLayout(org_group)

        self.auto_group_check = QCheckBox("Agrupar varios elementos en carpeta con nombre de la publicación")
        self.auto_group_check.setChecked(bool(self.config.get("auto_group_folder", True)))
        org_layout.addWidget(self.auto_group_check)

        self.auto_zip_check = QCheckBox("Comprimir automáticamente en archivo ZIP")
        self.auto_zip_check.setChecked(bool(self.config.get("auto_zip", False)))
        org_layout.addWidget(self.auto_zip_check)

        layout.addWidget(org_group)
        layout.addStretch()

        self.setWidget(container)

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

    def update_from_analysis(self, analysis: AnalysisResult) -> None:
        """Highlight relevant options based on detected platform and available tracks."""
        if analysis.available_qualities and analysis.detection.platform == Platform.YOUTUBE:
            current = self.quality_combo.currentText()
            self.quality_combo.clear()
            self.quality_combo.addItems(analysis.available_qualities + ["Máxima"])
            idx = self.quality_combo.findText(current)
            if idx >= 0:
                self.quality_combo.setCurrentIndex(idx)

    def build_options(
        self,
        selected_item_ids: list[str] | None = None,
        download_single_only: bool = False,
        cookie_file: str | None = None,
    ) -> DownloadOptions:
        container = self.container_combo.currentText()
        langs = [x.strip() for x in self.sub_langs_edit.text().split(",") if x.strip()] or ["es", "en"]
        style = SubtitleStyle(
            font_name=self.sub_font_combo.currentText(),
            font_size=self.sub_size_spin.value(),
            text_color=self._text_color,
            background_color=self._bg_color,
            background_opacity=self.bg_opacity_spin.value(),
        )
        return DownloadOptions(
            output_dir=self.config.get("output_dir", ""),
            container=container,
            quality=self.quality_combo.currentText(),
            max_compatibility_h264=self.h264_check.isChecked(),
            audio_only=container in ("mp3", "m4a"),
            tiktok_watermark=self.tiktok_wm_check.isChecked(),
            preferred_audio_lang=self.audio_lang_combo.currentText(),
            keep_original_audio=self.keep_orig_audio_check.isChecked(),
            include_spanish_dub=self.spanish_dub_check.isChecked(),
            embed_subtitles=self.embed_subs_check.isChecked(),
            subtitle_langs=langs,
            subtitle_style=style,
            gdrive_office_format="pdf" if self.gdrive_fmt_combo.currentIndex() == 1 else "office",
            auto_group_folder=self.auto_group_check.isChecked(),
            auto_zip=self.auto_zip_check.isChecked(),
            download_single_only=download_single_only,
            selected_item_ids=selected_item_ids or [],
            browser_for_cookies=self.config.get("browser_for_cookies", "auto"),
            cookie_file=cookie_file,
        )
