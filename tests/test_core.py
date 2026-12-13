"""Unit and smoke tests for Descargador Universal PC."""
from __future__ import annotations

import os
import zipfile
from pathlib import Path

from src.core.deep_scanner import scan_webpage
from src.core.detector import detect_url, extract_urls_from_text
from src.core.downloader import _build_ytdlp_format_string, create_zip_from_directory
from src.core.engines import get_all_engine_statuses
from src.core.history import HistoryManager
from src.core.subtitles import convert_srt_or_vtt_to_styled_ass, hex_to_ass_color
from src.models import DownloadOptions, MediaType, Platform, SubtitleStyle


def test_extract_urls_from_text():
    text = """
    Mira estos videos:
    https://www.youtube.com/watch?v=dQw4w9WgXcQ
    y también https://pin.it/abc1234.
    https://www.youtube.com/watch?v=dQw4w9WgXcQ
    """
    urls = extract_urls_from_text(text)
    assert urls == [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://pin.it/abc1234",
    ]


def test_platform_detection_and_single_item_in_collection():
    yt = detect_url("https://www.youtube.com/watch?v=abc123&list=PL999")
    assert yt.platform == Platform.YOUTUBE
    assert yt.points_to_single_in_collection is True
    assert yt.collection_url == "https://www.youtube.com/playlist?list=PL999"

    tt_ads = detect_url("https://ads.tiktok.com/business/creativecenter/inspiration/topads/pc/en")
    assert tt_ads.platform == Platform.TIKTOK_ADS

    ig_single = detect_url("https://www.instagram.com/p/Cx12345/?img_index=2")
    assert ig_single.platform == Platform.INSTAGRAM
    assert ig_single.points_to_single_in_collection is True
    assert ig_single.single_item_identifier == "2"

    ig_story = detect_url("https://www.instagram.com/stories/user/12345/")
    assert ig_story.requires_auth_maybe is True

    fb_ads = detect_url("https://www.facebook.com/ads/library/?id=123456")
    assert fb_ads.platform == Platform.FACEBOOK_ADS

    fb_single = detect_url("https://www.facebook.com/photo/?fbid=111&set=a.222")
    assert fb_single.platform == Platform.FACEBOOK
    assert fb_single.points_to_single_in_collection is True

    pin_board = detect_url("https://www.pinterest.com/creator/mi-tablero/")
    assert pin_board.platform == Platform.PINTEREST
    assert pin_board.is_collection_hint is True

    pin_short = detect_url("https://pin.it/1a2b3c")
    assert pin_short.platform == Platform.PINTEREST
    assert pin_short.is_collection_hint is False

    gdoc = detect_url("https://docs.google.com/document/d/1AbCdEfGhIj/edit")
    assert gdoc.platform == Platform.GOOGLE_DRIVE
    assert gdoc.gdrive_kind == "docs"
    assert gdoc.gdrive_id == "1AbCdEfGhIj"

    gfolder = detect_url("https://drive.google.com/drive/folders/1FolderIdXYZ")
    assert gfolder.platform == Platform.GOOGLE_DRIVE
    assert gfolder.gdrive_kind == "folder"
    assert gfolder.is_collection_hint is True


def test_ytdlp_format_builder():
    opts = DownloadOptions(
        output_dir=".",
        container="mp4",
        quality="4320p (8K)",
        max_compatibility_h264=True,
        preferred_audio_lang="es",
        keep_original_audio=True,
    )
    fmt, allow_multi = _build_ytdlp_format_string(opts, Platform.YOUTUBE)
    assert "4320" in fmt
    assert "avc1" in fmt
    assert allow_multi is True

    tt_opts = DownloadOptions(output_dir=".", tiktok_watermark=False)
    tt_fmt, _ = _build_ytdlp_format_string(tt_opts, Platform.TIKTOK)
    assert "watermark" in tt_fmt


def test_subtitle_styled_ass_conversion(tmp_path: Path):
    srt = tmp_path / "sample.srt"
    srt.write_text(
        "1\n00:00:01,500 --> 00:00:04,000\nHola mundo\nSegunda línea\n",
        encoding="utf-8",
    )
    style = SubtitleStyle(
        font_name="Verdana",
        font_size=26,
        text_color="#FFFF00",
        background_color="#112233",
        background_opacity=80,
    )
    out = tmp_path / "sample.ass"
    convert_srt_or_vtt_to_styled_ass(srt, out, style)
    content = out.read_text(encoding="utf-8")
    assert "Verdana" in content
    assert "Dialogue: 0,0:00:01.50,0:00:04.00,Default,,0,0,0,,Hola mundo\\NSegunda línea" in content
    assert hex_to_ass_color("#FFFF00", 100) == "&H0000FFFF"


def test_deep_webpage_scanner():
    html = """
    <html><head><title>Demo Page</title></head>
    <body>
      <video src="/media/clip.mp4"></video>
      <audio src="/media/song.mp3"></audio>
      <img src="/img/photo.jpg" alt="Foto 1" />
      <iframe src="https://player.vimeo.com/video/12345"></iframe>
      <script>var stream = "https:\\/\\/cdn.example.com\\/live\\/master.m3u8?token=abc";</script>
    </body></html>
    """
    title, items = scan_webpage("https://example.com/post", deep=True, extra_html=html)
    assert title == "Demo Page"
    types = {it.media_type for it in items}
    assert MediaType.VIDEO in types
    assert MediaType.AUDIO in types
    assert MediaType.IMAGE in types
    assert MediaType.IFRAME in types
    assert any("master.m3u8" in it.url for it in items)


def test_history_manager_crud(tmp_path: Path):
    hm = HistoryManager(tmp_path / "hist.db")
    eid1 = hm.add_entry("https://youtu.be/1", "Video 1", "YouTube", "video", "C:/dl/v1.mp4", 1)
    eid2 = hm.add_entry("https://pin.it/2", "Tablero", "Pinterest", "imagen", "C:/dl/pin", 12)
    assert len(hm.list_entries()) == 2
    assert len(hm.list_entries(search="Tablero")) == 1

    hm.delete_entry(eid1)
    assert len(hm.list_entries()) == 1

    hm.clear_all()
    assert len(hm.list_entries()) == 0
    assert eid2 > eid1


def test_auto_zip_directory(tmp_path: Path):
    folder = tmp_path / "carrusel"
    folder.mkdir()
    (folder / "foto1.jpg").write_bytes(b"jpgdata1")
    (folder / "foto2.jpg").write_bytes(b"jpgdata2")
    zp = create_zip_from_directory(folder)
    assert zp.exists()
    with zipfile.ZipFile(zp, "r") as zf:
        assert sorted(zf.namelist()) == ["foto1.jpg", "foto2.jpg"]


def test_engines_installed():
    statuses = {s.name: s for s in get_all_engine_statuses()}
    assert statuses["yt-dlp"].installed is True
    assert statuses["gallery-dl"].installed is True
    assert statuses["FFmpeg"].installed is True


def test_i18n_and_themes():
    from src.i18n import LANGUAGES, tr
    from src.ui.theme import THEMES, build_qss

    assert {"es", "en", "pt", "fr", "de", "it"}.issubset(set(LANGUAGES.keys()))
    assert tr("en", "download_all") == "Download all"
    assert tr("es", "download_all") == "Descargar todo"
    assert len(THEMES) >= 6
    for tid in THEMES:
        qss = build_qss(tid)
        assert "QMainWindow" in qss


def test_pyside6_mainwindow_smoke():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from src.ui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    win = MainWindow()
    assert "Descargador Universal PC" in win.windowTitle()
    win.apply_theme("ocean_cyan")
    win.apply_language("en")
    assert win.download_btn.text() == "Download all"
    win.apply_language("es")
    win.apply_theme("cosmic_crimson")
    win.close()
    app.processEvents()
