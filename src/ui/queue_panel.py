"""Download queue panel with live progress, cancellation, and open-folder actions."""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.core.downloader import execute_download
from src.models import AnalysisResult, DownloadOptions, DownloadStatus


class DownloadWorker(QThread):
    progress = Signal(float, str)
    finished_ok = Signal(str)
    failed = Signal(str)

    def __init__(self, analysis: AnalysisResult, options: DownloadOptions, cookies_dir: Path) -> None:
        super().__init__()
        self.analysis = analysis
        self.options = options
        self.cookies_dir = cookies_dir
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        try:
            out_path = execute_download(
                analysis=self.analysis,
                options=self.options,
                cookies_dir=self.cookies_dir,
                progress_cb=lambda pct, msg: self.progress.emit(pct, msg),
                cancel_check=lambda: self._cancelled,
            )
            self.finished_ok.emit(str(out_path))
        except Exception as exc:
            self.failed.emit(str(exc))


class DownloadRowWidget(QFrame):
    completed = Signal(object, str)  # (AnalysisResult, output_path)

    def __init__(self, analysis: AnalysisResult, options: DownloadOptions, cookies_dir: Path, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.analysis = analysis
        self.options = options
        self.output_path: str = ""
        self.status = DownloadStatus.QUEUED

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        top = QHBoxLayout()
        self.title_lbl = QLabel(f"[{analysis.detection.platform.value}] {analysis.title}")
        self.title_lbl.setStyleSheet("font-weight: 700; font-size: 13px;")
        top.addWidget(self.title_lbl, 1)

        self.open_btn = QPushButton("Abrir ubicación")
        self.open_btn.setEnabled(False)
        self.open_btn.clicked.connect(self._open_location)
        top.addWidget(self.open_btn)

        self.cancel_btn = QPushButton("Cancelar")
        self.cancel_btn.setObjectName("DangerBtn")
        self.cancel_btn.clicked.connect(self._cancel)
        top.addWidget(self.cancel_btn)
        layout.addLayout(top)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.status_lbl = QLabel("Iniciando descarga...")
        self.status_lbl.setStyleSheet("color: #9DA7C2; font-size: 12px;")
        layout.addWidget(self.status_lbl)

        self.worker = DownloadWorker(analysis, options, cookies_dir)
        self.worker.progress.connect(self._on_progress)
        self.worker.finished_ok.connect(self._on_done)
        self.worker.failed.connect(self._on_failed)
        self.worker.start()

    def _on_progress(self, pct: float, msg: str) -> None:
        self.status = DownloadStatus.DOWNLOADING
        self.progress_bar.setValue(int(pct))
        self.status_lbl.setText(msg)

    def _on_done(self, out_path: str) -> None:
        self.status = DownloadStatus.COMPLETED
        self.output_path = out_path
        self.progress_bar.setValue(100)
        self.status_lbl.setText(f"Completado: {out_path}")
        self.status_lbl.setStyleSheet("color: #34D399; font-size: 12px;")
        self.open_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        self.completed.emit(self.analysis, out_path)

    def _on_failed(self, err: str) -> None:
        self.status = DownloadStatus.FAILED
        self.status_lbl.setText(f"Error: {err}")
        self.status_lbl.setStyleSheet("color: #F87171; font-size: 12px;")
        self.cancel_btn.setEnabled(False)

    def _cancel(self) -> None:
        self.worker.cancel()
        self.status = DownloadStatus.CANCELLED
        self.status_lbl.setText("Cancelando...")
        self.cancel_btn.setEnabled(False)

    def _open_location(self) -> None:
        if not self.output_path:
            return
        p = Path(self.output_path)
        target = p if p.is_dir() else p.parent
        if target.exists():
            os.startfile(str(target))


class QueuePanel(QWidget):
    download_completed = Signal(object, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        header_row = QHBoxLayout()
        hdr = QLabel("Cola de descargas")
        hdr.setObjectName("SectionHeader")
        header_row.addWidget(hdr)
        header_row.addStretch()

        clear_btn = QPushButton("Limpiar completadas")
        clear_btn.clicked.connect(self.clear_finished)
        header_row.addWidget(clear_btn)
        layout.addLayout(header_row)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setAlignment(Qt.AlignTop)
        self.list_layout.setSpacing(10)
        self.scroll.setWidget(self.list_container)
        layout.addWidget(self.scroll, 1)

        self.empty_label = QLabel("No hay descargas activas. Pega uno o varios enlaces en la pestaña Descargar.")
        self.empty_label.setStyleSheet("color: #8B95B0; padding: 24px;")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.list_layout.addWidget(self.empty_label)

        self.rows: list[DownloadRowWidget] = []

    def enqueue(self, analysis: AnalysisResult, options: DownloadOptions, cookies_dir: Path) -> DownloadRowWidget:
        self.empty_label.hide()
        row = DownloadRowWidget(analysis, options, cookies_dir, self)
        row.completed.connect(self.download_completed.emit)
        self.list_layout.insertWidget(0, row)
        self.rows.append(row)
        return row

    def clear_finished(self) -> None:
        remaining: list[DownloadRowWidget] = []
        for row in self.rows:
            if row.status in (DownloadStatus.COMPLETED, DownloadStatus.FAILED, DownloadStatus.CANCELLED):
                row.setParent(None)
                row.deleteLater()
            else:
                remaining.append(row)
        self.rows = remaining
        if not self.rows:
            self.empty_label.show()
