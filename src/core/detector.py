"""URL platform detection, collection/single-item inspection, and Google Drive parsing."""
from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

from src.models import DetectionInfo, Platform


_GDRIVE_PATTERNS = [
    ("docs", re.compile(r"docs\.google\.com/document/d/([a-zA-Z0-9_-]+)")),
    ("sheets", re.compile(r"docs\.google\.com/spreadsheets/d/([a-zA-Z0-9_-]+)")),
    ("slides", re.compile(r"docs\.google\.com/presentation/d/([a-zA-Z0-9_-]+)")),
    ("folder", re.compile(r"drive\.google\.com/drive/(?:u/\d+/)?folders/([a-zA-Z0-9_-]+)")),
    ("file", re.compile(r"drive\.google\.com/file/d/([a-zA-Z0-9_-]+)")),
    ("file", re.compile(r"drive\.google\.com/open\?id=([a-zA-Z0-9_-]+)")),
    ("file", re.compile(r"drive\.google\.com/uc\?.*id=([a-zA-Z0-9_-]+)")),
]


def extract_urls_from_text(text: str) -> list[str]:
    """Extract all HTTP(S) URLs from pasted text (supports multi-line batch paste)."""
    raw_urls = re.findall(r"https?://[^\s<>\"'\]\)]+", text or "")
    seen: set[str] = set()
    result: list[str] = []
    for u in raw_urls:
        cleaned = u.rstrip(".,;:!?")
        if cleaned not in seen:
            seen.add(cleaned)
            result.append(cleaned)
    return result


def detect_url(url: str) -> DetectionInfo:
    """Identify the platform and whether the URL points to a single item inside a collection."""
    url = url.strip()
    parsed = urlparse(url)
    host = (parsed.netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    path = parsed.path or ""
    qs = parse_qs(parsed.query)

    # 1. YouTube
    if any(d in host for d in ("youtube.com", "youtu.be", "music.youtube.com")):
        has_list = "list" in qs
        has_video = "v" in qs or host == "youtu.be" or "/shorts/" in path
        points_single = bool(has_list and has_video)
        single_id = qs.get("v", [None])[0]
        collection_url = f"https://www.youtube.com/playlist?list={qs['list'][0]}" if has_list else None
        return DetectionInfo(
            url=url,
            platform=Platform.YOUTUBE,
            is_collection_hint=has_list or "/playlist" in path,
            points_to_single_in_collection=points_single,
            single_item_identifier=single_id,
            collection_url=collection_url,
        )

    # 2. TikTok Creative Center Ads
    if "ads.tiktok.com" in host or ("tiktok.com" in host and "creativecenter" in path.lower()):
        return DetectionInfo(
            url=url,
            platform=Platform.TIKTOK_ADS,
            is_collection_hint=False,
        )

    # 3. TikTok
    if "tiktok.com" in host:
        is_photo = "/photo/" in path
        return DetectionInfo(
            url=url,
            platform=Platform.TIKTOK,
            is_collection_hint=is_photo,
        )

    # 4. Instagram
    if "instagram.com" in host or "instagr.am" in host:
        is_story = "/stories/" in path
        img_index = qs.get("img_index", [None])[0]
        points_single = img_index is not None
        collection_url = f"https://www.instagram.com{path}" if points_single else None
        return DetectionInfo(
            url=url,
            platform=Platform.INSTAGRAM,
            requires_auth_maybe=is_story,
            is_collection_hint=("/p/" in path or is_story),
            points_to_single_in_collection=points_single,
            single_item_identifier=img_index,
            collection_url=collection_url,
        )

    # 5. Facebook Ad Library
    if ("facebook.com" in host or "fb.com" in host) and "/ads/library" in path.lower():
        return DetectionInfo(
            url=url,
            platform=Platform.FACEBOOK_ADS,
            is_collection_hint=False,
        )

    # 6. Facebook
    if any(d in host for d in ("facebook.com", "fb.watch", "fb.com", "m.facebook.com")):
        is_story = "/stories/" in path
        has_fbid = "fbid" in qs
        has_set = "set" in qs
        points_single = bool(has_fbid and has_set)
        collection_url = f"https://www.facebook.com/media/set/?set={qs['set'][0]}" if has_set else None
        return DetectionInfo(
            url=url,
            platform=Platform.FACEBOOK,
            requires_auth_maybe=is_story,
            is_collection_hint=("/media/set" in path or "/photos" in path or "/posts/" in path or has_set),
            points_to_single_in_collection=points_single,
            single_item_identifier=qs.get("fbid", [None])[0],
            collection_url=collection_url,
        )

    # 7. Pinterest
    if "pinterest." in host or host == "pin.it":
        is_pin = "/pin/" in path or host == "pin.it"
        # Board URLs typically look like pinterest.com/<user>/<board>/
        segments = [s for s in path.split("/") if s]
        is_board = (not is_pin) and len(segments) >= 2 and segments[0] not in ("pin", "search", "ideas")
        return DetectionInfo(
            url=url,
            platform=Platform.PINTEREST,
            is_collection_hint=is_board,
        )

    # 8. Google Drive / Docs / Sheets / Slides
    if "drive.google.com" in host or "docs.google.com" in host:
        for kind, pattern in _GDRIVE_PATTERNS:
            m = pattern.search(url)
            if m:
                return DetectionInfo(
                    url=url,
                    platform=Platform.GOOGLE_DRIVE,
                    is_collection_hint=(kind == "folder"),
                    gdrive_kind=kind,
                    gdrive_id=m.group(1),
                )
        return DetectionInfo(url=url, platform=Platform.GOOGLE_DRIVE)

    # 9. X / Twitter
    if host in ("x.com", "twitter.com", "mobile.twitter.com", "mobile.x.com"):
        m_photo = re.search(r"/photo/(\d+)", path)
        points_single = m_photo is not None
        collection_url = re.sub(r"/photo/\d+.*$", "", url) if points_single else None
        return DetectionInfo(
            url=url,
            platform=Platform.X,
            is_collection_hint=points_single,
            points_to_single_in_collection=points_single,
            single_item_identifier=m_photo.group(1) if m_photo else None,
            collection_url=collection_url,
        )

    # 10. Vimeo
    if "vimeo.com" in host:
        return DetectionInfo(url=url, platform=Platform.VIMEO)

    # 11. Reddit
    if "reddit.com" in host or host == "redd.it":
        return DetectionInfo(
            url=url,
            platform=Platform.REDDIT,
            is_collection_hint="/gallery/" in path,
        )

    # 12. Generic website
    return DetectionInfo(url=url, platform=Platform.GENERIC)
