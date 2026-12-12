"""Soft-subtitle styling (ASS generation with custom font, size, color, background) and FFmpeg muxing."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from src.models import SubtitleStyle


def hex_to_ass_color(hex_rgb: str, opacity_percent: int = 100) -> str:
    """Convert #RRGGBB + opacity (0..100) to ASS &HAABBGGRR format (AA=00 opaque, FF transparent)."""
    h = (hex_rgb or "#FFFFFF").lstrip("#")
    if len(h) != 6:
        h = "FFFFFF"
    r, g, b = h[0:2], h[2:4], h[4:6]
    alpha = int(round((100 - max(0, min(100, opacity_percent))) * 255 / 100))
    return f"&H{alpha:02X}{b.upper()}{g.upper()}{r.upper()}"


def _parse_time_to_ass(ts: str) -> str:
    """Convert SRT/VTT timestamp (HH:MM:SS,mmm or MM:SS.mmm) to ASS H:MM:SS.cc."""
    ts = ts.strip().replace(",", ".")
    parts = ts.split(":")
    if len(parts) == 2:
        h = 0
        m = int(parts[0])
        sec_part = parts[1]
    elif len(parts) == 3:
        h = int(parts[0])
        m = int(parts[1])
        sec_part = parts[2]
    else:
        return "0:00:00.00"
    if "." in sec_part:
        s_str, ms_str = sec_part.split(".", 1)
        s = int(s_str)
        cs = int(ms_str[:2].ljust(2, "0"))
    else:
        s = int(sec_part)
        cs = 0
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def convert_srt_or_vtt_to_styled_ass(
    input_path: Path,
    output_ass_path: Path,
    style: SubtitleStyle,
) -> Path:
    """Convert .srt or .vtt subtitle file into a styled .ass subtitle track (activable in player)."""
    raw = input_path.read_text(encoding="utf-8", errors="replace")
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")

    primary_color = hex_to_ass_color(style.text_color, 100)
    back_color = hex_to_ass_color(style.background_color, style.background_opacity)
    outline_color = back_color if style.background_opacity > 0 else "&H00000000"
    border_style = 3 if style.background_opacity > 0 else 1  # 3 = opaque box background

    header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1920\n"
        "PlayResY: 1080\n"
        "WrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Default,{style.font_name},{style.font_size * 2},{primary_color},&H000000FF,"
        f"{outline_color},{back_color},0,0,0,0,100,100,0,0,{border_style},{style.outline_size},0,2,40,40,45,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    time_re = re.compile(
        r"(?P<start>(?:\d{1,2}:)?\d{2}:\d{2}[,.]\d{1,3})\s*-->\s*(?P<end>(?:\d{1,2}:)?\d{2}:\d{2}[,.]\d{1,3})"
    )

    events: list[str] = []
    blocks = re.split(r"\n{2,}", raw)
    for block in blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        match_idx = -1
        m = None
        for i, ln in enumerate(lines):
            m = time_re.search(ln)
            if m:
                match_idx = i
                break
        if match_idx < 0 or m is None:
            continue
        text_lines = lines[match_idx + 1 :]
        if not text_lines:
            continue
        # Strip simple HTML/VTT tags
        clean_text = "\\N".join(re.sub(r"<[^>]+>", "", t) for t in text_lines)
        start = _parse_time_to_ass(m.group("start"))
        end = _parse_time_to_ass(m.group("end"))
        events.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{clean_text}")

    output_ass_path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return output_ass_path


def mux_soft_subtitles(
    ffmpeg_path: str,
    video_path: Path,
    subtitle_files: list[tuple[str, Path]],
    style: SubtitleStyle,
) -> Path:
    """
    Mux styled soft subtitles as selectable tracks inside the video container
    (never burned-in, so they can be toggled on/off in VLC, MPV, etc.).
    """
    if not subtitle_files or not video_path.exists():
        return video_path

    ext = video_path.suffix.lower()
    prepared_subs: list[tuple[str, Path]] = []
    temp_files: list[Path] = []

    for idx, (lang, sub_path) in enumerate(subtitle_files):
        if ext in (".mkv", ".webm"):
            ass_path = sub_path.with_suffix(f".styled_{idx}.ass")
            convert_srt_or_vtt_to_styled_ass(sub_path, ass_path, style)
            prepared_subs.append((lang, ass_path))
            temp_files.append(ass_path)
        else:
            # MP4 supports mov_text soft subtitles
            prepared_subs.append((lang, sub_path))

    tmp_out = video_path.with_name(f"{video_path.stem}.submux{video_path.suffix}")
    cmd = [ffmpeg_path, "-y", "-i", str(video_path)]
    for _, sp in prepared_subs:
        cmd.extend(["-i", str(sp)])

    cmd.extend(["-map", "0:v?", "-map", "0:a?"])
    for i in range(len(prepared_subs)):
        cmd.extend(["-map", f"{i + 1}:0"])

    sub_codec = "ass" if ext == ".mkv" else ("webvtt" if ext == ".webm" else "mov_text")
    cmd.extend(["-c:v", "copy", "-c:a", "copy", "-c:s", sub_codec])

    for i, (lang, _) in enumerate(prepared_subs):
        lang_code = (lang or "und")[:3]
        cmd.extend([f"-metadata:s:s:{i}", f"language={lang_code}"])
        cmd.extend([f"-metadata:s:s:{i}", f"title={lang.upper()}"])

    cmd.append(str(tmp_out))

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    for tf in temp_files:
        try:
            tf.unlink(missing_ok=True)
        except Exception:
            pass

    if proc.returncode == 0 and tmp_out.exists():
        video_path.unlink(missing_ok=True)
        tmp_out.rename(video_path)
    else:
        tmp_out.unlink(missing_ok=True)
    return video_path
