"""Main desktop window for Descargador Universal PC — glassmorphic dark UI matching reference design."""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QThread, QTimer, Signal
from PySide6.QtGui import QColor, QPainter, QRadialGradient
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src import APP_NAME, __version__
from src.config import AppConfig
from src.core.analyzer import analyze_url
from src.core.cookies import detect_installed_browsers
from src.core.detector import detect_url, extract_urls_from_text
from src.core.engines import get_ffmpeg_status, get_ytdlp_version
from src.core.history import HistoryManager
from src.i18n import tr
from src.models import AnalysisResult, DownloadOptions, MediaType, Platform
from src.ui.audio_sub_dialog import AudioSubtitlesDialog
from src.ui.history_panel import HistoryPanel
from src.ui.icons import (
    CLEAN_SVG,
    EXTERNAL_SVG,
    FOLDER_SVG,
    GEAR_SVG,
    HEADPHONES_SVG,
    HISTORY_SVG,
    PASTE_SVG,
    PLATFORM_SVGS,
    REFRESH_SVG,
    get_app_logo_icon,
    get_app_logo_pixmap,
    svg_to_icon,
)
from src.ui.login_dialog import DeepBrowserScanDialog, LoginDialog
from src.ui.preferences_dialog import PreferencesDialog
from src.ui.queue_panel import QueuePanel
from src.ui.settings_panel import SettingsPanel
from src.ui.theme import build_qss, get_theme


PLATFORM_PRESETS = {
    "YouTube": {
        "title": "YouTube",
        "chips": ["Videos", "Shorts", "Listas completas", "Canales", "Música MP3", "Subtítulos", "Hasta 8K/HDR"],
        "formats": ["MP4", "MKV", "WEBM", "MP3", "M4A"],
        "qualities": ["Máxima", "4320p (8K)", "2160p (4K)", "1440p (2K)", "1080p", "720p"],
        "subfolder": "YouTube",
        "domain": "youtube.com",
    },
    "TikTok": {
        "title": "TikTok",
        "chips": ["Sin marca de agua", "Con marca de agua", "Carruseles", "MP3", "Centro Creativo"],
        "formats": ["MP4", "MP3", "Original"],
        "qualities": ["Máxima", "1080p", "720p"],
        "subfolder": "TikTok",
        "domain": "tiktok.com",
    },
    "Instagram": {
        "title": "Instagram",
        "chips": ["Reels", "Videos", "Carruseles completos", "Historias", "Resolución original"],
        "formats": ["Original", "MP4", "MP3"],
        "qualities": ["Máxima", "1080p", "720p"],
        "subfolder": "Instagram",
        "domain": "instagram.com",
    },
    "Facebook": {
        "title": "Facebook",
        "chips": ["Publicaciones", "Álbumes", "Reels", "Historias", "Biblioteca de Anuncios"],
        "formats": ["MP4", "Original", "MP3"],
        "qualities": ["Máxima", "1080p", "720p"],
        "subfolder": "Facebook",
        "domain": "facebook.com",
    },
    "Pinterest": {
        "title": "Pinterest",
        "chips": ["Pins (foto/video)", "Tableros completos", "Enlaces pin.it", "Resolución original"],
        "formats": ["Original", "MP4"],
        "qualities": ["Máxima"],
        "subfolder": "Pinterest",
        "domain": "pinterest.com",
    },
    "Drive": {
        "title": "Google Drive",
        "chips": ["Archivo único", "Carpeta completa", "Google Docs", "Hojas de cálculo", "Presentaciones", "Office / PDF"],
        "formats": ["Office (.docx/.xlsx/.pptx)", "PDF (.pdf)", "Original"],
        "qualities": ["Original"],
        "subfolder": "Google Drive",
        "domain": "drive.google.com",
    },
    "Universal": {
        "title": "Universal",
        "chips": ["X / Twitter", "Vimeo", "Reddit", "Cualquier web", "Videos/Audios/Iframes", "Buscar a fondo"],
        "formats": ["MP4", "MKV", "WEBM", "MP3", "M4A", "Original"],
        "qualities": ["Máxima", "2160p (4K)", "1080p", "720p"],
        "subfolder": "Universal",
        "domain": "x.com",
    },
}

_PLATFORM_ENUM_TO_KEY = {
    Platform.YOUTUBE: "YouTube",
    Platform.TIKTOK: "TikTok",
    Platform.TIKTOK_ADS: "TikTok",
    Platform.INSTAGRAM: "Instagram",
    Platform.FACEBOOK: "Facebook",
    Platform.FACEBOOK_ADS: "Facebook",
    Platform.PINTEREST: "Pinterest",
    Platform.GOOGLE_DRIVE: "Drive",
}


class AmbientBackgroundWidget(QWidget):
    """Paints the themed background with radial ambient edge glows."""

    def __init__(self, theme_id: str = "cosmic_crimson", parent=None) -> None:
        super().__init__(parent)
        self._palette = get_theme(theme_id)

    def set_theme(self, theme_id: str) -> None:
        self._palette = get_theme(theme_id)
        self.update()

    def paintEvent(self, event) -> None:
        p = self._palette
        painter = QPainter(self)
        base = QColor(p.bg_base)
        painter.fillRect(self.rect(), base)
        w, h = self.width(), self.height()

        g_left = QRadialGradient(w * 0.04, h * 0.45, max(w, h) * 0.42)
        g_left.setColorAt(0.0, QColor(*p.glow_left))
        g_left.setColorAt(1.0, QColor(base.red(), base.green(), base.blue(), 0))
        painter.fillRect(self.rect(), g_left)

        g_right = QRadialGradient(w * 0.96, h * 0.36, max(w, h) * 0.44)
        g_right.setColorAt(0.0, QColor(*p.glow_right))
        g_right.setColorAt(1.0, QColor(base.red(), base.green(), base.blue(), 0))
        painter.fillRect(self.rect(), g_right)

        g_bot = QRadialGradient(w * 0.85, h * 0.95, max(w, h) * 0.35)
        g_bot.setColorAt(0.0, QColor(*p.glow_bottom))
        g_bot.setColorAt(1.0, QColor(base.red(), base.green(), base.blue(), 0))
        painter.fillRect(self.rect(), g_bot)
        painter.end()


class UrlBoxWithOverlays(QFrame):
    """Recessed URL input box with floating 'Pegar' and 'Limpiar' buttons in bottom-right."""

    textChanged = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("UrlBox")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        self.edit = QPlainTextEdit()
        self.edit.setFrameShape(QFrame.NoFrame)
        self.edit.setStyleSheet("QPlainTextEdit { background: transparent; border: none; padding: 2px; }")
        self.edit.setPlaceholderText(
            "Pega uno o varios enlaces aquí (YouTube, TikTok, Instagram, Facebook, Pinterest, Drive o cualquier web)..."
        )
        self.edit.setMinimumHeight(74)
        self.edit.setMaximumHeight(110)
        self.edit.textChanged.connect(self.textChanged.emit)
        layout.addWidget(self.edit)

        overlay_row = QHBoxLayout()
        overlay_row.setContentsMargins(0, 0, 0, 0)
        overlay_row.setSpacing(8)
        overlay_row.addStretch()

        self.paste_btn = QPushButton(" Pegar")
        self.paste_btn.setObjectName("OverlayBtn")
        self.paste_btn.setIcon(svg_to_icon(PASTE_SVG, 15))
        self.paste_btn.setIconSize(QSize(15, 15))
        overlay_row.addWidget(self.paste_btn)

        self.clear_btn = QPushButton(" Limpiar")
        self.clear_btn.setObjectName("OverlayBtn")
        self.clear_btn.setIcon(svg_to_icon(CLEAN_SVG, 15))
        self.clear_btn.setIconSize(QSize(15, 15))
        overlay_row.addWidget(self.clear_btn)
        layout.addLayout(overlay_row)

    def toPlainText(self) -> str:
        return self.edit.toPlainText()

    def setPlainText(self, text: str) -> None:
        self.edit.setPlainText(text)

    def clear(self) -> None:
        self.edit.clear()


class BatchAnalyzeWorker(QThread):
    one_done = Signal(object)
    all_done = Signal()

    def __init__(
        self,
        urls: list[str],
        cookies_dir: Path,
        browser_pref: str,
        deep_scan: bool = False,
        rendered_html: str | None = None,
        captured_urls: list[str] | None = None,
    ) -> None:
        super().__init__()
        self.urls = urls
        self.cookies_dir = cookies_dir
        self.browser_pref = browser_pref
        self.deep_scan = deep_scan
        self.rendered_html = rendered_html
        self.captured_urls = captured_urls

    def run(self) -> None:
        for url in self.urls:
            res = analyze_url(
                url=url,
                cookies_dir=self.cookies_dir,
                browser_preference=self.browser_pref,
                deep_scan=self.deep_scan,
                rendered_html=self.rendered_html,
                captured_network_urls=self.captured_urls,
            )
            self.one_done.emit(res)
        self.all_done.emit()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.config = AppConfig()
        self.history = HistoryManager(self.config.db_path)
        self.analyses: list[AnalysisResult] = []
        self._analyze_worker: BatchAnalyzeWorker | None = None
        self._last_analyzed_text: str = ""
        self._active_platform: str = "YouTube"
        self._auto_download_after_analyze: bool = False
        self._lang: str = self.config.get("language", "es")
        self._theme_id: str = self.config.get("theme", "cosmic_crimson")

        self.setWindowTitle(f"{APP_NAME} v{__version__}")
        self.setWindowIcon(get_app_logo_icon())
        self.resize(1120, 790)
        self.setMinimumSize(960, 680)

        self.root_bg = AmbientBackgroundWidget(self._theme_id)
        self.setCentralWidget(self.root_bg)
        main_layout = QVBoxLayout(self.root_bg)
        main_layout.setContentsMargins(20, 16, 20, 16)
        main_layout.setSpacing(12)

        # 1. Top Header Card
        main_layout.addWidget(self._build_header_card())

        # 2. Platform Selector Bar Card
        main_layout.addWidget(self._build_platform_bar())

        # 3. Main Workspace Card
        main_layout.addWidget(self._build_main_card(), 1)

        # Debounce timer for "Pegado y análisis rápidos"
        self._paste_timer = QTimer(self)
        self._paste_timer.setSingleShot(True)
        self._paste_timer.setInterval(500)
        self._paste_timer.timeout.connect(self._auto_analyze_if_urls)

        self._select_platform("YouTube")
        self._switch_subtab(0)
        self.apply_language(self._lang)

    # ------------------------------------------------------------------
    # Top Header Card
    # ------------------------------------------------------------------
    def _build_header_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("HeaderCard")
        row = QHBoxLayout(card)
        row.setContentsMargins(16, 12, 16, 12)
        row.setSpacing(14)

        logo = QLabel()
        logo.setPixmap(get_app_logo_pixmap(48))
        logo.setFixedSize(48, 48)
        row.addWidget(logo)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        self.app_title_lbl = QLabel("Descargador Universal")
        self.app_title_lbl.setObjectName("AppTitle")
        self.app_subtitle_lbl = QLabel("Videos, reels, historias, fotos, álbumes, listas y anuncios — todo desde un solo panel")
        self.app_subtitle_lbl.setObjectName("AppSubtitle")
        title_col.addWidget(self.app_title_lbl)
        title_col.addWidget(self.app_subtitle_lbl)
        row.addLayout(title_col, 1)

        right_col = QVBoxLayout()
        right_col.setSpacing(7)

        # Top pills row: yt-dlp version + FFmpeg listo
        pills_row = QHBoxLayout()
        pills_row.setSpacing(8)
        pills_row.addStretch()

        yt_st = get_ytdlp_version()
        self.ytdlp_pill = QLabel(f"yt-dlp {yt_st.version}")
        self.ytdlp_pill.setObjectName("VersionPill")
        pills_row.addWidget(self.ytdlp_pill)

        self._ffmpeg_ok = get_ffmpeg_status().installed
        self.ffmpeg_pill = QLabel("FFmpeg listo" if self._ffmpeg_ok else "FFmpeg no encontrado")
        self.ffmpeg_pill.setObjectName("StatusGreenPill" if self._ffmpeg_ok else "StatusWarnPill")
        pills_row.addWidget(self.ffmpeg_pill)
        right_col.addLayout(pills_row)

        # Bottom action buttons: Gear + Historial + Actualizar motores
        btns_row = QHBoxLayout()
        btns_row.setSpacing(8)
        btns_row.addStretch()

        self.gear_btn = QPushButton()
        self.gear_btn.setObjectName("GearBtn")
        self.gear_btn.setIcon(svg_to_icon(GEAR_SVG, 18))
        self.gear_btn.setIconSize(QSize(18, 18))
        self.gear_btn.setFixedWidth(38)
        self.gear_btn.clicked.connect(self._open_preferences_dialog)
        btns_row.addWidget(self.gear_btn)

        self.hist_btn = QPushButton(" Historial")
        self.hist_btn.setIcon(svg_to_icon(HISTORY_SVG, 16))
        self.hist_btn.setIconSize(QSize(16, 16))
        self.hist_btn.clicked.connect(self._open_history_dialog)
        btns_row.addWidget(self.hist_btn)

        self.upd_btn = QPushButton(" Actualizar motores")
        self.upd_btn.setObjectName("PrimaryBtn")
        self.upd_btn.setIcon(svg_to_icon(REFRESH_SVG, 15))
        self.upd_btn.setIconSize(QSize(15, 15))
        self.upd_btn.clicked.connect(self._open_engines_tab)
        btns_row.addWidget(self.upd_btn)
        right_col.addLayout(btns_row)

        row.addLayout(right_col)
        return card

    # ------------------------------------------------------------------
    # Platform Selector Bar
    # ------------------------------------------------------------------
    def _build_platform_bar(self) -> QFrame:
        card = QFrame()
        card.setObjectName("PlatformBarCard")
        row = QHBoxLayout(card)
        row.setContentsMargins(10, 7, 10, 7)
        row.setSpacing(6)

        self.platform_buttons: dict[str, QPushButton] = {}
        for key in ("YouTube", "TikTok", "Instagram", "Facebook", "Pinterest", "Drive", "Universal"):
            btn = QPushButton(f" {key}")
            btn.setObjectName("PlatformBtn")
            btn.setIcon(svg_to_icon(PLATFORM_SVGS[key], 18))
            btn.setIconSize(QSize(18, 18))
            btn.clicked.connect(lambda _=False, k=key: self._select_platform(k))
            row.addWidget(btn, 1)
            self.platform_buttons[key] = btn
        return card

    # ------------------------------------------------------------------
    # Main Workspace Card
    # ------------------------------------------------------------------
    def _build_main_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("MainCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(12)

        # Platform Header Row (Title + Account status pill)
        top_row = QHBoxLayout()
        self.platform_title_lbl = QLabel("YouTube")
        self.platform_title_lbl.setObjectName("PlatformTitle")
        top_row.addWidget(self.platform_title_lbl)
        top_row.addStretch()

        self.account_pill_btn = QPushButton("Sin cuenta conectada")
        self.account_pill_btn.setObjectName("AccountPillBtn")
        self.account_pill_btn.setToolTip("Haz clic para iniciar sesión en esta plataforma (Sesión sin preguntas)")
        self.account_pill_btn.clicked.connect(self._open_login_for_active_platform)
        top_row.addWidget(self.account_pill_btn)
        layout.addLayout(top_row)

        # Capability chips row
        self.chips_row = QHBoxLayout()
        self.chips_row.setSpacing(7)
        layout.addLayout(self.chips_row)

        # 3-Tab Segmented Bar: Descargar | Procesos | Configuración
        tabs_row = QHBoxLayout()
        tabs_row.setSpacing(10)
        self.subtab_buttons: list[QPushButton] = []
        for idx, label in enumerate(("Descargar", "Procesos", "Configuración")):
            tb = QPushButton(label)
            tb.setObjectName("SubTabBtn")
            tb.clicked.connect(lambda _=False, i=idx: self._switch_subtab(i))
            tabs_row.addWidget(tb, 1)
            self.subtab_buttons.append(tb)
        layout.addLayout(tabs_row)

        # Subtab stacked content
        self.sub_stack = QStackedWidget()
        self.sub_stack.addWidget(self._build_download_tab())
        self.queue_panel = QueuePanel()
        self.queue_panel.download_completed.connect(self._on_download_completed)
        self.sub_stack.addWidget(self.queue_panel)
        self.settings_panel = SettingsPanel(self.config)
        self.sub_stack.addWidget(self.settings_panel)

        layout.addWidget(self.sub_stack, 1)
        return card

    def _build_download_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 6, 0, 0)
        layout.setSpacing(11)

        # Enlaces label
        lbl_row = QHBoxLayout()
        self.links_title_lbl = QLabel("Enlaces")
        self.links_title_lbl.setObjectName("FieldLabel")
        self.links_hint_lbl = QLabel("(uno por línea — se detecta la red automáticamente)")
        self.links_hint_lbl.setObjectName("FieldHint")
        lbl_row.addWidget(self.links_title_lbl)
        lbl_row.addWidget(self.links_hint_lbl)
        lbl_row.addStretch()
        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #38BDF8; font-size: 12px; font-weight: 600;")
        lbl_row.addWidget(self.status_lbl)
        layout.addLayout(lbl_row)

        # Recessed URL input with overlay Pegar / Limpiar
        self.url_box = UrlBoxWithOverlays()
        self.url_box.paste_btn.clicked.connect(self._paste_from_clipboard)
        self.url_box.clear_btn.clicked.connect(self._clear_all_input)
        self.url_box.textChanged.connect(self._on_url_text_changed)
        layout.addWidget(self.url_box)

        # Inline analyzed items drawer (hidden until analysis produces items)
        self.results_container = QFrame()
        self.results_container.setObjectName("Card")
        rc_layout = QVBoxLayout(self.results_container)
        rc_layout.setContentsMargins(10, 8, 10, 8)
        rc_layout.setSpacing(6)

        rf_row = QHBoxLayout()
        self.detected_lbl = QLabel("Elementos detectados:")
        rf_row.addWidget(self.detected_lbl)
        self.type_filter_combo = QComboBox()
        self.type_filter_combo.addItems(["Todos", "video", "audio", "imagen", "documento", "iframe"])
        self.type_filter_combo.currentTextChanged.connect(self._render_results_table)
        rf_row.addWidget(self.type_filter_combo)
        self.sel_all_btn = QPushButton("Todo")
        self.sel_all_btn.clicked.connect(lambda: self._set_all_checked(True))
        self.sel_none_btn = QPushButton("Ninguno")
        self.sel_none_btn.clicked.connect(lambda: self._set_all_checked(False))
        rf_row.addWidget(self.sel_all_btn)
        rf_row.addWidget(self.sel_none_btn)
        rf_row.addStretch()
        rc_layout.addLayout(rf_row)

        self.results_table = QTableWidget(0, 5)
        self.results_table.setHorizontalHeaderLabels(["", "Red", "Tipo", "Título", "Detalle"])
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.results_table.setMaximumHeight(145)
        rh = self.results_table.horizontalHeader()
        rh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        rh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        rh.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        rh.setSectionResizeMode(3, QHeaderView.Stretch)
        rh.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        rc_layout.addWidget(self.results_table)
        self.results_container.hide()
        layout.addWidget(self.results_container)

        # Formato & Calidad row
        fc_row = QHBoxLayout()
        fc_row.setSpacing(14)

        fmt_col = QVBoxLayout()
        fmt_col.setSpacing(4)
        self.format_lbl = QLabel("Formato")
        self.format_lbl.setObjectName("FieldLabel")
        self.format_combo = QComboBox()
        self.format_combo.setMinimumWidth(200)
        fmt_col.addWidget(self.format_lbl)
        fmt_col.addWidget(self.format_combo)
        fc_row.addLayout(fmt_col)

        qual_col = QVBoxLayout()
        qual_col.setSpacing(4)
        self.quality_lbl = QLabel("Calidad")
        self.quality_lbl.setObjectName("FieldLabel")
        self.quality_combo = QComboBox()
        self.quality_combo.setMinimumWidth(200)
        qual_col.addWidget(self.quality_lbl)
        qual_col.addWidget(self.quality_combo)
        fc_row.addLayout(qual_col)
        fc_row.addStretch()
        layout.addLayout(fc_row)

        # Pill Checkboxes Row: Compatibilidad máxima (H.264) | Guardar miniatura | Metadatos | (TikTok watermark)
        pills_row = QHBoxLayout()
        pills_row.setSpacing(10)

        self.h264_check = QCheckBox("Compatibilidad máxima (H.264)")
        self.h264_check.setObjectName("PillCheck")
        self.h264_check.setChecked(bool(self.config.get("max_compatibility_h264", False)))
        pills_row.addWidget(self.h264_check)

        self.thumb_check = QCheckBox("Guardar miniatura")
        self.thumb_check.setObjectName("PillCheck")
        pills_row.addWidget(self.thumb_check)

        self.meta_check = QCheckBox("Metadatos")
        self.meta_check.setObjectName("PillCheck")
        self.meta_check.setChecked(True)
        pills_row.addWidget(self.meta_check)

        self.tiktok_wm_check = QCheckBox("Con marca de agua")
        self.tiktok_wm_check.setObjectName("PillCheck")
        self.tiktok_wm_check.setChecked(bool(self.config.get("tiktok_watermark", False)))
        self.tiktok_wm_check.hide()
        pills_row.addWidget(self.tiktok_wm_check)

        pills_row.addStretch()
        layout.addLayout(pills_row)

        # Audio y subtítulos expandable summary bar
        self.audio_sub_btn = QPushButton()
        self.audio_sub_btn.setObjectName("AudioSubBar")
        self.audio_sub_btn.setIcon(svg_to_icon(HEADPHONES_SVG, 20))
        self.audio_sub_btn.setIconSize(QSize(20, 20))
        self.audio_sub_btn.clicked.connect(self._open_audio_sub_dialog)
        layout.addWidget(self.audio_sub_btn)

        # Carpeta de destino row
        dest_col = QVBoxLayout()
        dest_col.setSpacing(5)
        self.dest_lbl = QLabel("Carpeta de destino")
        self.dest_lbl.setObjectName("FieldLabel")
        dest_col.addWidget(self.dest_lbl)

        dest_row = QHBoxLayout()
        dest_row.setSpacing(8)
        self.dest_path_edit = QLineEdit()
        self.dest_path_edit.setReadOnly(True)
        dest_row.addWidget(self.dest_path_edit, 1)

        self.change_dir_btn = QPushButton(" Cambiar")
        self.change_dir_btn.setIcon(svg_to_icon(FOLDER_SVG, 16))
        self.change_dir_btn.setIconSize(QSize(16, 16))
        self.change_dir_btn.clicked.connect(self._pick_dest_dir)
        dest_row.addWidget(self.change_dir_btn)

        self.open_dir_btn = QPushButton(" Abrir")
        self.open_dir_btn.setIcon(svg_to_icon(EXTERNAL_SVG, 15))
        self.open_dir_btn.setIconSize(QSize(15, 15))
        self.open_dir_btn.clicked.connect(self._open_dest_dir)
        dest_row.addWidget(self.open_dir_btn)
        dest_col.addLayout(dest_row)
        layout.addLayout(dest_col)

        layout.addStretch()

        # Bottom Action Footer
        footer = QHBoxLayout()
        footer.setSpacing(10)
        self.footer_hint_lbl = QLabel("Al pegar un enlace se analiza solo: elige qué historias, fotos o videos quieres, o descarga todo.")
        self.footer_hint_lbl.setObjectName("FieldHint")
        self.footer_hint_lbl.setWordWrap(True)
        footer.addWidget(self.footer_hint_lbl, 1)

        self.deep_scan_btn = QPushButton("Buscar a fondo")
        self.deep_scan_btn.setObjectName("AccentBtn")
        self.deep_scan_btn.clicked.connect(self._run_deep_scan)
        footer.addWidget(self.deep_scan_btn)

        self.analyze_btn = QPushButton("Analizar")
        self.analyze_btn.clicked.connect(lambda: self._start_analysis(deep_scan=False))
        footer.addWidget(self.analyze_btn)

        self.download_btn = QPushButton("Descargar todo")
        self.download_btn.setObjectName("PrimaryBtn")
        self.download_btn.clicked.connect(self._handle_download_click)
        footer.addWidget(self.download_btn)
        layout.addLayout(footer)

        return tab

    # ------------------------------------------------------------------
    # Platform & Subtab Switching
    # ------------------------------------------------------------------
    def _select_platform(self, key: str) -> None:
        if key not in PLATFORM_PRESETS:
            key = "Universal"
        self._active_platform = key
        preset = PLATFORM_PRESETS[key]

        for k, btn in self.platform_buttons.items():
            btn.setProperty("active", "true" if k == key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        self.platform_title_lbl.setText(preset["title"])

        # Rebuild capability chips
        while self.chips_row.count():
            item = self.chips_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for idx, chip_text in enumerate(preset["chips"]):
            chip = QLabel(chip_text)
            chip.setObjectName("FeatureChipHighlight" if idx == 0 else "FeatureChip")
            self.chips_row.addWidget(chip)
        self.chips_row.addStretch()

        # Update Format & Quality dropdowns
        self.format_combo.clear()
        self.format_combo.addItems(preset["formats"])
        self.quality_combo.clear()
        self.quality_combo.addItems(preset["qualities"])

        # Platform-specific controls
        self.tiktok_wm_check.setVisible(key == "TikTok")
        self.deep_scan_btn.setVisible(key == "Universal")

        # Update destination path preview
        base_out = Path(self.config.get("output_dir", ""))
        self.dest_path_edit.setText(str(base_out / preset["subfolder"]))

        # Update account session pill
        self._refresh_account_pill()

    def _refresh_account_pill(self) -> None:
        preset = PLATFORM_PRESETS[self._active_platform]
        cookie_file = self.config.cookies_dir / f"{preset['domain']}.cookies.txt"
        if cookie_file.exists() and cookie_file.stat().st_size > 80:
            self.account_pill_btn.setText(tr(self._lang, "account_connected"))
        else:
            browsers = detect_installed_browsers()
            pref = self.config.get("browser_for_cookies", "auto")
            if pref != "none" and browsers:
                self.account_pill_btn.setText(tr(self._lang, "account_auto", browser=browsers[0].capitalize()))
            else:
                self.account_pill_btn.setText(tr(self._lang, "account_none"))

    def _open_preferences_dialog(self) -> None:
        dlg = PreferencesDialog(
            config=self.config,
            on_theme_changed=self.apply_theme,
            on_language_changed=self.apply_language,
            parent=self,
        )
        dlg.exec()

    def apply_theme(self, theme_id: str) -> None:
        self._theme_id = theme_id
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_qss(theme_id))
        self.root_bg.set_theme(theme_id)

    def apply_language(self, lang: str) -> None:
        self._lang = lang
        self.app_title_lbl.setText(tr(lang, "app_title"))
        self.app_subtitle_lbl.setText(tr(lang, "app_subtitle"))
        self.ffmpeg_pill.setText(tr(lang, "ffmpeg_ready") if self._ffmpeg_ok else tr(lang, "ffmpeg_missing"))
        self.gear_btn.setToolTip(tr(lang, "gear_tooltip"))
        self.hist_btn.setText(f" {tr(lang, 'history')}")
        self.upd_btn.setText(f" {tr(lang, 'update_engines')}")
        self.subtab_buttons[0].setText(tr(lang, "tab_download"))
        self.subtab_buttons[1].setText(tr(lang, "tab_processes"))
        self.subtab_buttons[2].setText(tr(lang, "tab_config"))
        self.links_title_lbl.setText(tr(lang, "links_label"))
        self.links_hint_lbl.setText(tr(lang, "links_hint"))
        self.url_box.edit.setPlaceholderText(tr(lang, "links_placeholder"))
        self.url_box.paste_btn.setText(f" {tr(lang, 'paste')}")
        self.url_box.clear_btn.setText(f" {tr(lang, 'clear')}")
        self.detected_lbl.setText(tr(lang, "detected_items"))
        self.sel_all_btn.setText(tr(lang, "select_all"))
        self.sel_none_btn.setText(tr(lang, "select_none"))
        self.format_lbl.setText(tr(lang, "format"))
        self.quality_lbl.setText(tr(lang, "quality"))
        self.h264_check.setText(tr(lang, "h264_compat"))
        self.thumb_check.setText(tr(lang, "save_thumb"))
        self.meta_check.setText(tr(lang, "metadata"))
        self.tiktok_wm_check.setText(tr(lang, "tiktok_wm"))
        self.dest_lbl.setText(tr(lang, "dest_folder"))
        self.change_dir_btn.setText(f" {tr(lang, 'change')}")
        self.open_dir_btn.setText(f" {tr(lang, 'open')}")
        self.footer_hint_lbl.setText(tr(lang, "footer_hint"))
        self.deep_scan_btn.setText(tr(lang, "deep_scan"))
        self.analyze_btn.setText(tr(lang, "analyze"))
        self.download_btn.setText(tr(lang, "download_all"))
        self._refresh_account_pill()
        self._refresh_audio_sub_summary()

    def _switch_subtab(self, index: int) -> None:
        self.sub_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.subtab_buttons):
            btn.setProperty("active", "true" if i == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _open_engines_tab(self) -> None:
        self._switch_subtab(2)

    def _open_history_dialog(self) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle("Historial de descargas — Descargador Universal")
        dlg.resize(980, 560)
        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(6, 6, 6, 6)
        panel = HistoryPanel(self.history, dlg)
        lay.addWidget(panel)
        dlg.exec()

    def _open_login_for_active_platform(self) -> None:
        domain = PLATFORM_PRESETS[self._active_platform]["domain"]
        dlg = LoginDialog(domain, self.config.cookies_dir, self)
        dlg.exec()
        self._refresh_account_pill()

    def _open_audio_sub_dialog(self) -> None:
        dlg = AudioSubtitlesDialog(self.config, self)
        if dlg.exec():
            self._refresh_audio_sub_summary()

    def _refresh_audio_sub_summary(self) -> None:
        lang = self.config.get("preferred_audio_lang", "es")
        keep_orig = self.config.get("keep_original_audio", True)
        es_dub = self.config.get("include_spanish_dub", True)
        subs_on = self.config.get("embed_subtitles", False)
        sub_langs = ", ".join(self.config.get("subtitle_langs", ["es", "en"]))

        audio_desc = tr(self._lang, "audio_orig") if keep_orig else f"{tr(self._lang, 'audio_lang_prefix')} {lang}"
        if es_dub:
            audio_desc += f" {tr(self._lang, 'audio_es_dub')}"
        sub_desc = f"{tr(self._lang, 'yes')} ({sub_langs})" if subs_on else tr(self._lang, "no")
        self.audio_sub_btn.setText(
            f"   {tr(self._lang, 'audio_subs')}    Audio: {audio_desc} · {tr(self._lang, 'subs_label')}: {sub_desc}   ›"
        )

    # ------------------------------------------------------------------
    # Destination Folder
    # ------------------------------------------------------------------
    def _pick_dest_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de destino", self.config.get("output_dir", ""))
        if chosen:
            self.config.set("output_dir", chosen)
            self._select_platform(self._active_platform)

    def _open_dest_dir(self) -> None:
        p = Path(self.dest_path_edit.text())
        p.mkdir(parents=True, exist_ok=True)
        os.startfile(str(p))

    # ------------------------------------------------------------------
    # URL Paste, Auto-Platform Switch, Analysis & Deep Scan
    # ------------------------------------------------------------------
    def _paste_from_clipboard(self) -> None:
        clip = QApplication.clipboard().text()
        if clip:
            existing = self.url_box.toPlainText().strip()
            new_text = f"{existing}\n{clip}".strip() if existing else clip.strip()
            self.url_box.setPlainText(new_text)

    def _clear_all_input(self) -> None:
        self.url_box.clear()
        self.analyses.clear()
        self._last_analyzed_text = ""
        self.results_table.setRowCount(0)
        self.results_container.hide()
        self.status_lbl.setText("")

    def _on_url_text_changed(self) -> None:
        urls = extract_urls_from_text(self.url_box.toPlainText())
        if urls:
            det = detect_url(urls[0])
            target_key = _PLATFORM_ENUM_TO_KEY.get(det.platform, "Universal")
            if target_key != self._active_platform:
                self._select_platform(target_key)
            self._paste_timer.start()

    def _auto_analyze_if_urls(self) -> None:
        text = self.url_box.toPlainText().strip()
        if not text or text == self._last_analyzed_text:
            return
        if extract_urls_from_text(text):
            self._start_analysis(deep_scan=False)

    def _start_analysis(
        self,
        deep_scan: bool = False,
        override_urls: list[str] | None = None,
        rendered_html: str | None = None,
        captured_urls: list[str] | None = None,
    ) -> None:
        if self._analyze_worker and self._analyze_worker.isRunning():
            return
        urls = override_urls or extract_urls_from_text(self.url_box.toPlainText())
        if not urls:
            self.status_lbl.setText("Pega al menos un enlace válido.")
            return

        if not override_urls:
            self._last_analyzed_text = self.url_box.toPlainText().strip()
            self.analyses.clear()
            self.results_table.setRowCount(0)

        self.analyze_btn.setEnabled(False)
        self.deep_scan_btn.setEnabled(False)
        self.status_lbl.setText(f"Analizando {len(urls)} enlace(s)...")

        self._analyze_worker = BatchAnalyzeWorker(
            urls=urls,
            cookies_dir=self.config.cookies_dir,
            browser_pref=self.config.get("browser_for_cookies", "auto"),
            deep_scan=deep_scan,
            rendered_html=rendered_html,
            captured_urls=captured_urls,
        )
        self._analyze_worker.one_done.connect(self._on_one_analyzed)
        self._analyze_worker.all_done.connect(self._on_all_analyzed)
        self._analyze_worker.start()

    def _run_deep_scan(self) -> None:
        urls = extract_urls_from_text(self.url_box.toPlainText())
        if not urls:
            QMessageBox.information(self, "Buscar a fondo", "Pega primero un enlace web para buscar medios a fondo.")
            return
        target = urls[0]
        dlg = DeepBrowserScanDialog(target, self)
        dlg.exec()
        self._start_analysis(
            deep_scan=True,
            override_urls=[target],
            rendered_html=dlg.rendered_html or None,
            captured_urls=dlg.captured_urls or None,
        )

    def _on_one_analyzed(self, result: AnalysisResult) -> None:
        if result.needs_auth:
            dlg = LoginDialog(result.auth_domain or result.original_url, self.config.cookies_dir, self)
            dlg.exec()
            self._refresh_account_pill()
            if dlg.cookie_file_path and dlg.cookie_file_path.exists():
                self.status_lbl.setText("Sesión guardada. Reanalizando...")
                QTimer.singleShot(200, lambda u=result.original_url: self._start_analysis(override_urls=[u]))
                return

        self.analyses.append(result)
        self._render_results_table()

        if result.detection.points_to_single_in_collection and result.detection.collection_url:
            ans = QMessageBox.question(
                self,
                "Elemento dentro de un conjunto",
                "Este enlace apunta a un elemento concreto dentro de un carrusel, lista o álbum.\n\n"
                "Se bajará solo este elemento. ¿Deseas analizar y descargar el conjunto completo?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if ans == QMessageBox.Yes:
                QTimer.singleShot(
                    150,
                    lambda cu=result.detection.collection_url: self._start_analysis(override_urls=[cu]),
                )

    def _on_all_analyzed(self) -> None:
        self.analyze_btn.setEnabled(True)
        self.deep_scan_btn.setEnabled(True)
        total_items = sum(len(a.items) for a in self.analyses)
        errors = [a.error for a in self.analyses if a.error]
        if total_items > 0:
            self.status_lbl.setText(f"{total_items} elemento(s) listo(s)")
            self.results_container.show()
            if self._auto_download_after_analyze:
                self._auto_download_after_analyze = False
                self._enqueue_selected_downloads()
        elif errors:
            self.status_lbl.setText(errors[0][:75])
            self._auto_download_after_analyze = False
        else:
            self.status_lbl.setText("No se encontraron elementos. Prueba 'Buscar a fondo'.")
            self._auto_download_after_analyze = False

    def _render_results_table(self) -> None:
        selected_type = self.type_filter_combo.currentText()
        self.results_table.setRowCount(0)
        for a_idx, analysis in enumerate(self.analyses):
            for item in analysis.items:
                if selected_type != "Todos" and item.media_type.value != selected_type:
                    continue
                row = self.results_table.rowCount()
                self.results_table.insertRow(row)

                chk = QTableWidgetItem()
                chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
                chk.setCheckState(Qt.Checked)
                chk.setData(Qt.UserRole, (a_idx, item.id))
                self.results_table.setItem(row, 0, chk)
                self.results_table.setItem(row, 1, QTableWidgetItem(item.platform.value))
                self.results_table.setItem(row, 2, QTableWidgetItem(item.media_type.value.capitalize()))
                self.results_table.setItem(row, 3, QTableWidgetItem(item.title))
                detail = item.resolution or item.ext or (f"{int(item.duration)}s" if item.duration else "")
                self.results_table.setItem(row, 4, QTableWidgetItem(detail))

    def _set_all_checked(self, checked: bool) -> None:
        state = Qt.Checked if checked else Qt.Unchecked
        for r in range(self.results_table.rowCount()):
            it = self.results_table.item(r, 0)
            if it:
                it.setCheckState(state)

    # ------------------------------------------------------------------
    # Download Execution
    # ------------------------------------------------------------------
    def _handle_download_click(self) -> None:
        if not self.analyses:
            urls = extract_urls_from_text(self.url_box.toPlainText())
            if not urls:
                QMessageBox.information(self, "Sin enlaces", "Pega al menos un enlace antes de descargar.")
                return
            self._auto_download_after_analyze = True
            self._start_analysis(deep_scan=False)
            return
        self._enqueue_selected_downloads()

    def _build_download_options(
        self,
        selected_item_ids: list[str],
        download_single_only: bool,
    ) -> DownloadOptions:
        raw_fmt = self.format_combo.currentText().lower()
        gdrive_fmt = "pdf" if "pdf" in raw_fmt else "office"
        container = "original"
        for c in ("mp4", "mkv", "webm", "mp3", "m4a"):
            if raw_fmt.startswith(c):
                container = c
                break

        return DownloadOptions(
            output_dir=self.dest_path_edit.text(),
            container=container,
            quality=self.quality_combo.currentText(),
            max_compatibility_h264=self.h264_check.isChecked(),
            save_thumbnail=self.thumb_check.isChecked(),
            embed_metadata=self.meta_check.isChecked(),
            audio_only=container in ("mp3", "m4a"),
            tiktok_watermark=self.tiktok_wm_check.isChecked(),
            preferred_audio_lang=self.config.get("preferred_audio_lang", "es"),
            keep_original_audio=bool(self.config.get("keep_original_audio", True)),
            include_spanish_dub=bool(self.config.get("include_spanish_dub", True)),
            embed_subtitles=bool(self.config.get("embed_subtitles", False)),
            subtitle_langs=list(self.config.get("subtitle_langs", ["es", "en"])),
            subtitle_style=self.config.get_subtitle_style(),
            gdrive_office_format=gdrive_fmt,
            auto_group_folder=bool(self.config.get("auto_group_folder", True)),
            auto_zip=bool(self.config.get("auto_zip", False)),
            download_single_only=download_single_only,
            selected_item_ids=selected_item_ids,
            browser_for_cookies=self.config.get("browser_for_cookies", "auto"),
        )

    def _enqueue_selected_downloads(self) -> None:
        selected_by_analysis: dict[int, list[str]] = {}
        for row in range(self.results_table.rowCount()):
            it = self.results_table.item(row, 0)
            if it and it.checkState() == Qt.Checked:
                a_idx, item_id = it.data(Qt.UserRole)
                selected_by_analysis.setdefault(a_idx, []).append(item_id)

        if not selected_by_analysis:
            QMessageBox.information(self, "Sin selección", "Marca al menos un elemento para descargar.")
            return

        for a_idx, item_ids in selected_by_analysis.items():
            analysis = self.analyses[a_idx]
            single_only = analysis.detection.points_to_single_in_collection and len(item_ids) == 1
            opts = self._build_download_options(item_ids, single_only)
            self.queue_panel.enqueue(analysis, opts, self.config.cookies_dir)

        self._switch_subtab(1)

    def _on_download_completed(self, analysis: AnalysisResult, output_path: str) -> None:
        mtype = analysis.items[0].media_type.value if analysis.items else MediaType.UNKNOWN.value
        self.history.add_entry(
            original_url=analysis.original_url,
            title=analysis.title,
            platform=analysis.detection.platform.value,
            media_type=mtype,
            output_path=output_path,
            item_count=max(1, len(analysis.items)),
        )
