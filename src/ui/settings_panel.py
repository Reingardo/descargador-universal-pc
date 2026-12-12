"""Settings and updatable engines (yt-dlp, gallery-dl, FFmpeg) panel."""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.config import AppConfig
from src.core.cookies import SUPPORTED_BROWSERS, detect_installed_browsers
from src.core.engines import get_all_engine_statuses, update_engine


class EngineUpdateWorker(QThread):
    log_line = Signal(str)
    finished_update = Signal(bool, str)

    def __init__(self, package_name: str) -> None:
        super().__init__()
        self.package_name = package_name

    def run(self) -> None:
        ok, msg = update_engine(self.package_name, log_callback=self.log_line.emit)
        self.finished_update.emit(ok, msg)


class SettingsPanel(QWidget):
    def __init__(self, config: AppConfig, parent=None) -> None:
        super().__init__(parent)
        self.config = config
        self._updater: EngineUpdateWorker | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        hdr = QLabel("Motores y Ajustes")
        hdr.setObjectName("SectionHeader")
        layout.addWidget(hdr)

        # 1. General Settings
        gen_group = QGroupBox("Carpetas y Sesión del Navegador")
        gen_form = QFormLayout(gen_group)

        dir_row = QHBoxLayout()
        self.dir_edit = QLineEdit(self.config.get("output_dir", ""))
        self.dir_edit.setReadOnly(True)
        dir_btn = QPushButton("Cambiar carpeta...")
        dir_btn.clicked.connect(self._pick_dir)
        dir_row.addWidget(self.dir_edit, 1)
        dir_row.addWidget(dir_btn)
        gen_form.addRow("Carpeta de descargas:", dir_row)

        self.browser_combo = QComboBox()
        installed = detect_installed_browsers()
        self.browser_combo.addItem(f"auto (detectado: {', '.join(installed) or 'ninguno'})", "auto")
        for b in SUPPORTED_BROWSERS:
            self.browser_combo.addItem(b.capitalize(), b)
        self.browser_combo.addItem("Sin cookies del navegador", "none")

        current_pref = self.config.get("browser_for_cookies", "auto")
        for i in range(self.browser_combo.count()):
            if self.browser_combo.itemData(i) == current_pref:
                self.browser_combo.setCurrentIndex(i)
                break
        self.browser_combo.currentIndexChanged.connect(self._save_browser_pref)
        gen_form.addRow("Sesión sin preguntas:", self.browser_combo)

        layout.addWidget(gen_group)

        # 2. Engines & Self-Updater
        eng_group = QGroupBox("Motores actualizables (yt-dlp, gallery-dl, FFmpeg)")
        eng_layout = QVBoxLayout(eng_group)

        self.status_labels: dict[str, QLabel] = {}
        for st in get_all_engine_statuses():
            row = QHBoxLayout()
            lbl = QLabel(f"{st.name}: {st.version}")
            lbl.setStyleSheet("font-weight: 600;")
            self.status_labels[st.name] = lbl
            row.addWidget(lbl, 1)
            if st.name in ("yt-dlp", "gallery-dl"):
                btn = QPushButton(f"Actualizar {st.name}")
                btn.setObjectName("PrimaryBtn")
                btn.clicked.connect(lambda _=False, pkg=st.name: self._run_update(pkg))
                row.addWidget(btn)
            eng_layout.addLayout(row)

        self.log_box = QPlainTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setPlaceholderText("Aquí aparecerá el progreso de actualización de los motores...")
        self.log_box.setMaximumHeight(180)
        eng_layout.addWidget(self.log_box)

        layout.addWidget(eng_group)
        layout.addStretch()

    def _pick_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de descargas", self.dir_edit.text())
        if chosen:
            self.dir_edit.setText(chosen)
            self.config.set("output_dir", chosen)

    def _save_browser_pref(self) -> None:
        val = self.browser_combo.currentData()
        if val:
            self.config.set("browser_for_cookies", val)

    def _refresh_engine_labels(self) -> None:
        for st in get_all_engine_statuses():
            if st.name in self.status_labels:
                self.status_labels[st.name].setText(f"{st.name}: {st.version}")

    def _run_update(self, package_name: str) -> None:
        if self._updater and self._updater.isRunning():
            return
        self.log_box.clear()
        self.log_box.appendPlainText(f"Iniciando actualización de {package_name}...")
        self._updater = EngineUpdateWorker(package_name)
        self._updater.log_line.connect(self.log_box.appendPlainText)
        self._updater.finished_update.connect(self._on_update_done)
        self._updater.start()

    def _on_update_done(self, ok: bool, msg: str) -> None:
        self.log_box.appendPlainText(f"\n{'[OK]' if ok else '[ERROR]'} {msg}")
        self._refresh_engine_labels()
