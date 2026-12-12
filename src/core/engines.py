"""Engine discovery (yt-dlp, gallery-dl, ffmpeg) and in-app updater."""
from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass
class EngineStatus:
    name: str
    installed: bool
    version: str
    path: str


def get_ffmpeg_path() -> str | None:
    """Return path to ffmpeg executable (PATH first, then bundled imageio-ffmpeg)."""
    sys_ff = shutil.which("ffmpeg")
    if sys_ff:
        return sys_ff
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).exists():
            return exe
    except Exception:
        pass
    return None


def get_ytdlp_version() -> EngineStatus:
    try:
        import yt_dlp
        ver = getattr(yt_dlp.version, "__version__", "desconocida")
        return EngineStatus("yt-dlp", True, ver, yt_dlp.__file__ or sys.executable)
    except Exception:
        return EngineStatus("yt-dlp", False, "No instalado", "")


def get_gallery_dl_version() -> EngineStatus:
    try:
        import gallery_dl.version as gver
        ver = getattr(gver, "__version__", "desconocida")
        return EngineStatus("gallery-dl", True, ver, gver.__file__ or sys.executable)
    except Exception:
        return EngineStatus("gallery-dl", False, "No instalado", "")


def get_ffmpeg_status() -> EngineStatus:
    ff = get_ffmpeg_path()
    if not ff:
        return EngineStatus("FFmpeg", False, "No encontrado", "")
    try:
        out = subprocess.check_output(
            [ff, "-version"],
            stderr=subprocess.STDOUT,
            text=True,
            timeout=5,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        first_line = out.splitlines()[0] if out else "Instalado"
        parts = first_line.split()
        ver = parts[2] if len(parts) >= 3 else first_line
        return EngineStatus("FFmpeg", True, ver, ff)
    except Exception:
        return EngineStatus("FFmpeg", True, "Disponible", ff)


def get_all_engine_statuses() -> list[EngineStatus]:
    return [get_ytdlp_version(), get_gallery_dl_version(), get_ffmpeg_status()]


def update_engine(
    package_name: str,
    log_callback: Callable[[str], None] | None = None,
) -> tuple[bool, str]:
    """Update yt-dlp or gallery-dl via pip inside the active Python environment."""
    allowed = {"yt-dlp", "gallery-dl"}
    if package_name not in allowed:
        return False, f"Motor no soportado para actualización: {package_name}"

    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", package_name]
    if log_callback:
        log_callback(f"Ejecutando: {' '.join(cmd)}")

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        lines: list[str] = []
        assert proc.stdout is not None
        for line in proc.stdout:
            clean = line.rstrip()
            lines.append(clean)
            if log_callback:
                log_callback(clean)
        proc.wait()
        if proc.returncode == 0:
            return True, f"{package_name} actualizado correctamente."
        return False, f"Error actualizando {package_name} (código {proc.returncode})."
    except Exception as exc:
        return False, f"Excepción al actualizar {package_name}: {exc}"
