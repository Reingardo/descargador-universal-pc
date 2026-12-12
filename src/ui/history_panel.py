"""History panel: stores original URLs with open, copy, delete single, and clear all."""
from __future__ import annotations

import os
import webbrowser
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.history import HistoryManager


class HistoryPanel(QWidget):
    def __init__(self, history_manager: HistoryManager, parent=None) -> None:
        super().__init__(parent)
        self.history = history_manager

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        top = QHBoxLayout()
        hdr = QLabel("Historial de descargas")
        hdr.setObjectName("SectionHeader")
        top.addWidget(hdr)
        top.addStretch()

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Buscar por título, plataforma o enlace...")
        self.search_edit.setMinimumWidth(260)
        self.search_edit.textChanged.connect(self.refresh)
        top.addWidget(self.search_edit)

        clear_btn = QPushButton("Limpiar todo")
        clear_btn.setObjectName("DangerBtn")
        clear_btn.clicked.connect(self._clear_all)
        top.addWidget(clear_btn)
        layout.addLayout(top)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Fecha", "Plataforma", "Título", "Enlace original", "Elementos", "Acciones"]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        layout.addWidget(self.table, 1)

        self.refresh()

    def refresh(self) -> None:
        entries = self.history.list_entries(search=self.search_edit.text())
        self.table.setRowCount(0)
        for row_idx, entry in enumerate(entries):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(entry.created_at))
            self.table.setItem(row_idx, 1, QTableWidgetItem(entry.platform))
            self.table.setItem(row_idx, 2, QTableWidgetItem(entry.title))
            self.table.setItem(row_idx, 3, QTableWidgetItem(entry.original_url))
            cnt_item = QTableWidgetItem(str(entry.item_count))
            cnt_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 4, cnt_item)

            actions = QWidget()
            al = QHBoxLayout(actions)
            al.setContentsMargins(4, 2, 4, 2)
            al.setSpacing(4)

            btn_open = QPushButton("Abrir URL")
            btn_open.clicked.connect(lambda _=False, u=entry.original_url: webbrowser.open(u))
            al.addWidget(btn_open)

            btn_copy = QPushButton("Copiar URL")
            btn_copy.clicked.connect(lambda _=False, u=entry.original_url: QApplication.clipboard().setText(u))
            al.addWidget(btn_copy)

            btn_dir = QPushButton("Carpeta")
            btn_dir.clicked.connect(lambda _=False, p=entry.output_path: self._open_path(p))
            al.addWidget(btn_dir)

            btn_del = QPushButton("Borrar")
            btn_del.setObjectName("DangerBtn")
            btn_del.clicked.connect(lambda _=False, eid=entry.id: self._delete_one(eid))
            al.addWidget(btn_del)

            self.table.setCellWidget(row_idx, 5, actions)
            self.table.setRowHeight(row_idx, 40)

    def _open_path(self, path_str: str) -> None:
        p = Path(path_str)
        target = p if p.is_dir() else p.parent
        if target.exists():
            os.startfile(str(target))
        else:
            QMessageBox.information(self, "Ubicación no encontrada", f"La ruta ya no existe:\n{path_str}")

    def _delete_one(self, entry_id: int | None) -> None:
        if entry_id is not None:
            self.history.delete_entry(entry_id)
            self.refresh()

    def _clear_all(self) -> None:
        ans = QMessageBox.question(
            self,
            "Limpiar historial",
            "¿Seguro que deseas borrar todas las entradas del historial?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if ans == QMessageBox.Yes:
            self.history.clear_all()
            self.refresh()
