"""Embedded browser dialogs for 'Sesión sin preguntas' and 'Buscar a fondo' (JS-rendered deep scan)."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from src.core.cookies import get_cookie_file_path, get_login_url_for_domain, save_netscape_cookies

try:
    from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineUrlRequestInterceptor
    from PySide6.QtWebEngineWidgets import QWebEngineView
    WEBENGINE_AVAILABLE = True
except Exception:
    WEBENGINE_AVAILABLE = False


class LoginDialog(QDialog):
    """
    Opens an embedded browser window so the user can log into Instagram, Facebook, TikTok, etc.
    Automatically captures cookies and saves them in Netscape format when closed.
    """

    def __init__(self, target_url_or_domain: str, cookies_dir: Path, parent=None) -> None:
        super().__init__(parent)
        self.target = target_url_or_domain
        self.cookies_dir = cookies_dir
        self.cookie_file_path: Path | None = None
        self._captured_cookies: dict[tuple[str, str, str], dict] = {}

        self.setWindowTitle(f"Iniciar sesión — {target_url_or_domain}")
        self.resize(960, 720)

        layout = QVBoxLayout(self)
        info = QLabel(
            "Inicia sesión en tu cuenta y cierra esta ventana (o pulsa 'Continuar') "
            "para reanudar el análisis automáticamente."
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        if WEBENGINE_AVAILABLE:
            self.profile = QWebEngineProfile(self)
            self.cookie_store = self.profile.cookieStore()
            self.cookie_store.cookieAdded.connect(self._on_cookie_added)
            self.cookie_store.loadAllCookies()

            self.web = QWebEngineView(self)
            self.page = QWebEnginePage(self.profile, self.web)
            self.web.setPage(self.page)
            self.web.setUrl(QUrl(get_login_url_for_domain(target_url_or_domain)))
            layout.addWidget(self.web, 1)
        else:
            fallback = QLabel(
                "QtWebEngine no está disponible en este entorno. "
                "Inicia sesión en tu navegador (Edge/Chrome/Firefox) y vuelve a intentarlo."
            )
            fallback.setWordWrap(True)
            layout.addWidget(fallback, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.done_btn = QPushButton("Listo, continuar con la descarga")
        self.done_btn.setObjectName("PrimaryBtn")
        self.done_btn.clicked.connect(self.accept)
        btn_row.addWidget(self.done_btn)
        layout.addLayout(btn_row)

    def _on_cookie_added(self, cookie) -> None:
        domain = cookie.domain()
        name = bytes(cookie.name()).decode("utf-8", errors="ignore")
        value = bytes(cookie.value()).decode("utf-8", errors="ignore")
        path = cookie.path() or "/"
        expiry = cookie.expirationDate().toSecsSinceEpoch() if cookie.expirationDate().isValid() else 0
        key = (domain, path, name)
        self._captured_cookies[key] = {
            "domain": domain,
            "path": path,
            "name": name,
            "value": value,
            "secure": cookie.isSecure(),
            "expiry": max(0, int(expiry)),
        }

    def _persist_cookies(self) -> None:
        if self._captured_cookies:
            dest = get_cookie_file_path(self.cookies_dir, self.target)
            save_netscape_cookies(dest, list(self._captured_cookies.values()))
            self.cookie_file_path = dest

    def closeEvent(self, event) -> None:
        self._persist_cookies()
        super().closeEvent(event)

    def accept(self) -> None:
        self._persist_cookies()
        super().accept()


if WEBENGINE_AVAILABLE:
    class _MediaRequestSniffer(QWebEngineUrlRequestInterceptor):
        MEDIA_EXTS = (".m3u8", ".mpd", ".mp4", ".webm", ".mp3", ".m4a", ".jpg", ".jpeg", ".png", ".webp")

        def __init__(self, captured: list[str], parent=None) -> None:
            super().__init__(parent)
            self.captured = captured

        def interceptRequest(self, info) -> None:
            url = info.requestUrl().toString()
            low = url.lower().split("?", 1)[0]
            if any(low.endswith(ext) for ext in self.MEDIA_EXTS):
                if url not in self.captured:
                    self.captured.append(url)


class DeepBrowserScanDialog(QDialog):
    """
    Renders a page inside QWebEngineView, intercepts media network requests (.m3u8, .mp4, etc.),
    and extracts the rendered HTML DOM for 'Buscar a fondo'.
    """

    def __init__(self, url: str, parent=None) -> None:
        super().__init__(parent)
        self.url = url
        self.rendered_html: str = ""
        self.captured_urls: list[str] = []

        self.setWindowTitle("Buscar a fondo — Explorando página")
        self.resize(900, 620)

        layout = QVBoxLayout(self)
        self.status_label = QLabel(f"Cargando y analizando medios en: {url}")
        layout.addWidget(self.status_label)

        if WEBENGINE_AVAILABLE:
            self.profile = QWebEngineProfile(self)
            self.sniffer = _MediaRequestSniffer(self.captured_urls, self)
            self.profile.setUrlRequestInterceptor(self.sniffer)
            self.web = QWebEngineView(self)
            self.page = QWebEnginePage(self.profile, self.web)
            self.web.setPage(self.page)
            self.web.loadFinished.connect(self._on_loaded)
            self.web.setUrl(QUrl(url))
            layout.addWidget(self.web, 1)
        else:
            layout.addWidget(QLabel("QtWebEngine no disponible; se usará escaneo HTML profundo."))

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.capture_btn = QPushButton("Extraer medios ahora")
        self.capture_btn.setObjectName("PrimaryBtn")
        self.capture_btn.clicked.connect(self._extract_and_close)
        btn_row.addWidget(self.capture_btn)
        layout.addLayout(btn_row)

    def _on_loaded(self, ok: bool) -> None:
        self.status_label.setText(
            f"Página cargada ({len(self.captured_urls)} recursos interceptados). "
            "Puedes reproducir el video para capturarlo o pulsar 'Extraer medios ahora'."
        )
        # Auto-extract after 3 seconds if user doesn't interact, or let them click
        QTimer.singleShot(3500, self._update_count)

    def _update_count(self) -> None:
        if self.isVisible():
            self.status_label.setText(
                f"Recursos de red detectados: {len(self.captured_urls)}. "
                "Pulsa 'Extraer medios ahora' cuando estés listo."
            )

    def _extract_and_close(self) -> None:
        if WEBENGINE_AVAILABLE:
            self.page.toHtml(self._on_html_ready)
        else:
            self.accept()

    def _on_html_ready(self, html: str) -> None:
        self.rendered_html = html or ""
        self.accept()
