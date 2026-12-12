"""Generic webpage media scraper & "Buscar a fondo" deep scanner."""
from __future__ import annotations

import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

from src.models import MediaItem, MediaType, Platform


_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}

_DEEP_STREAM_REGEX = re.compile(
    r"""(?P<url>https?://[^\s"'<>\\]+?\.(?:m3u8|mpd|mp4|webm|mkv|mov|mp3|m4a|ogg|wav|flac|jpg|jpeg|png|webp|gif)(?:\?[^\s"'<>\\]*)?)""",
    re.IGNORECASE,
)


def _guess_media_type(url: str, fallback: MediaType = MediaType.UNKNOWN) -> MediaType:
    path = urlparse(url).path.lower()
    if any(path.endswith(ext) for ext in (".mp4", ".webm", ".mkv", ".mov", ".m3u8", ".mpd")):
        return MediaType.VIDEO
    if any(path.endswith(ext) for ext in (".mp3", ".m4a", ".ogg", ".wav", ".flac", ".aac")):
        return MediaType.AUDIO
    if any(path.endswith(ext) for ext in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")):
        return MediaType.IMAGE
    return fallback


def _ext_from_url(url: str) -> str:
    path = urlparse(url).path
    if "." in path:
        ext = path.rsplit(".", 1)[-1].lower()
        if 1 <= len(ext) <= 5:
            return ext
    return ""


def scan_webpage(
    url: str,
    deep: bool = False,
    platform: Platform = Platform.GENERIC,
    extra_html: str | None = None,
    extra_network_urls: list[str] | None = None,
) -> tuple[str, list[MediaItem]]:
    """
    Scan a web page for videos, audios, images, and iframes.
    When deep=True ("Buscar a fondo"), also inspects inline scripts, JSON blobs,
    data attributes, and optional rendered DOM/network URLs.
    """
    html = extra_html
    if html is None:
        resp = requests.get(url, headers=_HEADERS, timeout=18, allow_redirects=True)
        resp.raise_for_status()
        html = resp.text

    soup = BeautifulSoup(html, "html.parser")
    page_title = (soup.title.string.strip() if soup.title and soup.title.string else urlparse(url).netloc) or "Página web"

    items: list[MediaItem] = []
    seen: set[str] = set()

    def add_item(raw_src: str, mtype: MediaType, label: str = "") -> None:
        if not raw_src or raw_src.startswith("data:") or raw_src.startswith("javascript:"):
            return
        full_url = urljoin(url, raw_src.strip())
        if full_url in seen:
            return
        seen.add(full_url)
        detected_type = _guess_media_type(full_url, mtype)
        ext = _ext_from_url(full_url)
        idx = len(items) + 1
        title = label or f"{page_title} - {detected_type.value} {idx}"
        items.append(
            MediaItem(
                id=f"web-{idx}",
                url=full_url,
                direct_url=full_url,
                source_url=url,
                title=title,
                media_type=detected_type,
                platform=platform,
                ext=ext,
                index=idx,
            )
        )

    # 1. OpenGraph / Twitter Card meta media
    for prop, mtype in (
        ("og:video", MediaType.VIDEO),
        ("og:video:url", MediaType.VIDEO),
        ("og:video:secure_url", MediaType.VIDEO),
        ("og:audio", MediaType.AUDIO),
        ("og:image", MediaType.IMAGE),
    ):
        for tag in soup.find_all("meta", attrs={"property": prop}):
            add_item(tag.get("content", ""), mtype, f"{page_title} ({prop})")

    # 2. <video> and <source>
    for video in soup.find_all("video"):
        if video.get("src"):
            add_item(video["src"], MediaType.VIDEO)
        for src in video.find_all("source"):
            if src.get("src"):
                add_item(src["src"], MediaType.VIDEO)

    # 3. <audio> and <source>
    for audio in soup.find_all("audio"):
        if audio.get("src"):
            add_item(audio["src"], MediaType.AUDIO)
        for src in audio.find_all("source"):
            if src.get("src"):
                add_item(src["src"], MediaType.AUDIO)

    # 4. <iframe> embeds (YouTube, Vimeo, players, etc.)
    for iframe in soup.find_all("iframe"):
        src = iframe.get("src") or iframe.get("data-src")
        if src:
            add_item(src, MediaType.IFRAME, f"Iframe embebido: {urlparse(urljoin(url, src)).netloc}")

    # 5. <img> tags (skip tiny tracking pixels/icons when possible)
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("data-original")
        if not src:
            continue
        low = src.lower()
        if any(skip in low for skip in ("favicon", "sprite", "pixel", "1x1", "blank.gif", "logo-small")):
            continue
        alt = (img.get("alt") or "").strip()
        add_item(src, MediaType.IMAGE, alt[:80] if alt else "")

    # 6. Deep scan ("Buscar a fondo"): regex across full HTML/JS/JSON + captured network URLs
    if deep:
        unescaped_html = html.replace("\\/", "/")
        for match in _DEEP_STREAM_REGEX.finditer(unescaped_html):
            found_url = match.group("url")
            mtype = _guess_media_type(found_url, MediaType.VIDEO)
            add_item(found_url, mtype, f"[Búsqueda a fondo] {mtype.value.capitalize()}")

        # Also check direct links <a href="..."> to media files
        for a in soup.find_all("a", href=True):
            href = a["href"]
            mtype = _guess_media_type(href, MediaType.UNKNOWN)
            if mtype != MediaType.UNKNOWN:
                add_item(href, mtype, (a.get_text(strip=True) or "")[:80])

    if extra_network_urls:
        for net_url in extra_network_urls:
            mtype = _guess_media_type(net_url, MediaType.VIDEO)
            add_item(net_url, mtype, f"[Red capturada] {mtype.value.capitalize()}")

    return page_title, items
