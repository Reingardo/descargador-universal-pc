<p align="center">
  <img src="assets/app_logo.png" alt="Descargador Universal PC Logo" width="110" />
</p>

<h1 align="center">Descargador Universal PC</h1>

<p align="center">
  <strong>Videos, reels, historias, fotos, álbumes, listas, carpetas y anuncios — todo desde un solo panel moderno para Windows.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows" alt="Windows" />
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/PySide6-Qt6-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6" />
  <img src="https://img.shields.io/badge/Motores-yt--dlp%20%2B%20gallery--dl%20%2B%20FFmpeg-F43F5E?style=for-the-badge" alt="Engines" />
</p>

## ⬇️ Descarga directa

Descarga el ejecutable portable para **Windows 10 / 11 (64-bit)** con todos los motores incluidos (`yt-dlp`, `gallery-dl` y `FFmpeg`), sin necesidad de instalar Python:

<p align="center">
  <a href="https://github.com/Reingardo/descargador-universal-pc/releases/latest/download/Descargador-Universal-PC-v1.0.0-Windows-x64.zip">
    <img src="https://img.shields.io/badge/Descargar%20Ejecutable%20para%20Windows%20(.exe)-v1.0.0-E11D48?style=for-the-badge&logo=windows&logoColor=white" alt="Descargar Ejecutable Windows" />
  </a>
</p>

- **Link directo**: [Descargar Descargador-Universal-PC-v1.0.0-Windows-x64.zip](https://github.com/Reingardo/descargador-universal-pc/releases/latest/download/Descargador-Universal-PC-v1.0.0-Windows-x64.zip)
- **Página del Release**: [Ver Release v1.0.0](https://github.com/Reingardo/descargador-universal-pc/releases/tag/v1.0.0)

---

<p align="center">
  <img src="docs/screenshots/01-youtube-principal.png" alt="Pantalla principal de Descargador Universal PC" width="100%" />
</p>

## Plataformas soportadas

- **YouTube**: video en `MP4`, `MKV`, `WEBM` o solo audio en `MP3` y `M4A`. Calidad desde `720p` hasta `8K` (`4320p`), listas completas, Shorts, canales y opción de **Máxima compatibilidad (H.264)**.
- **TikTok**: video en `MP4`, `MP3` o formato original, **con o sin marca de agua**, fotos de publicaciones en carrusel y anuncios del **Centro Creativo de TikTok**.
- **Instagram**: reels, videos, carruseles completos en resolución original (sin necesidad de iniciar sesión en publicaciones públicas) e historias con tu sesión.
- **Facebook**: publicaciones con varias fotos o varios videos, álbumes, reels, historias (con tu sesión) y anuncios de la **Biblioteca de Anuncios**.
- **Pinterest**: un pin (foto o video), un tablero completo o enlaces cortos (`pin.it`).
- **Google Drive**: un archivo, una carpeta completa o **Google Docs, Hojas y Presentaciones** exportados en formato **Office (`.docx`, `.xlsx`, `.pptx`)** o **PDF**.
- **Cualquier otra web (Universal)**: X/Twitter, Vimeo, Reddit y páginas con video. Si el enlace no se reconoce, la app inspecciona la página buscando videos, audios, imágenes e iframes, e incluye el botón **"Buscar a fondo"** con navegador integrado e interceptor de red.

---

## Lo que la diferencia de un descargador común

- **Agrupación automática de fotos y archivos**: cuando un enlace contiene varios elementos, se guardan en una carpeta propia con el nombre de la publicación, con opción de comprimirlos automáticamente en un archivo `.zip`.
- **Elección de un solo elemento**: si el enlace apunta a una foto o video concreto dentro de un carrusel, lista o álbum, la app baja solo ese y te pregunta si deseas el conjunto completo.
- **Audio e idiomas**: elige el idioma de audio preferido, conserva el audio original como segunda pista e incluye el doblaje en español de la plataforma cuando está disponible.
- **Subtítulos activables**: se guardan como pistas suaves que se encienden y apagan en el reproductor (VLC, MPV, etc.), con **fuente, tamaño, color de texto, color de fondo y opacidad** personalizables.
- **Historial**: guarda el enlace original para abrirlo o copiarlo otra vez, abrir la carpeta de destino, borrar entradas individuales o limpiar todo.
- **Sesión sin preguntas**: toma automáticamente la sesión de tu navegador (Edge, Chrome, Brave, Firefox); si se requiere inicio de sesión, abre una ventana integrada y continúa automáticamente al cerrarla.
- **Pegado y análisis rápidos**: al pegar uno o varios enlaces se detecta la plataforma y se analiza automáticamente, con filtro por tipo (`video`, `audio`, `imagen`, `documento`, `iframe`).
- **Motores actualizables**: actualiza `yt-dlp` y `gallery-dl` directamente desde la aplicación sin reinstalarla.
- **Idiomas y temas personalizables (⚙)**: cambia al instante entre **6 idiomas** (Español, English, Português, Français, Deutsch, Italiano) y **6 temas visuales** (*Cosmic Crimson*, *Ocean Cyan*, *Emerald Neon*, *Royal Purple*, *Sunset Amber* y *Light Frost* claro).

---

## Capturas de pantalla

### Modo Universal y "Buscar a fondo"
<p align="center">
  <img src="docs/screenshots/02-universal-buscar-a-fondo.png" alt="Modo Universal y Buscar a fondo" width="100%" />
</p>

### Audio multi-pista, subtítulos activables y agrupación ZIP
<p align="center">
  <img src="docs/screenshots/04-audio-subtitulos.png" alt="Configuración de audio y subtítulos" width="70%" />
</p>

### Configuración y actualización de motores (`yt-dlp`, `gallery-dl`, `FFmpeg`)
<p align="center">
  <img src="docs/screenshots/03-motores-configuracion.png" alt="Motores actualizables y configuración" width="100%" />
</p>

### Preferencias de idioma y temas visuales (⚙)
<p align="center">
  <img src="docs/screenshots/05-preferencias-idioma-temas.png" alt="Selector de idioma y 6 temas visuales" width="70%" />
</p>

---

## Requisitos

- **Windows 10 / 11** (64-bit)
- **Python 3.11 o superior** ([descargar Python](https://www.python.org/downloads/))
- *(No necesitas instalar FFmpeg aparte: el proyecto incluye `imageio-ffmpeg` automáticamente.)*

---

## Instalación y uso

### Opción A — Descarga directa del ejecutable (sin instalar Python)

1. Descarga el archivo portable desde el enlace directo:
   - **[Descargar Descargador-Universal-PC-v1.0.0-Windows-x64.zip](https://github.com/Reingardo/descargador-universal-pc/releases/latest/download/Descargador-Universal-PC-v1.0.0-Windows-x64.zip)**
2. Descomprime el `.zip` en la carpeta que prefieras.
3. Haz doble clic en **`Descargador Universal PC.exe`**.

*(Si Windows SmartScreen muestra un aviso por ser un ejecutable sin firma comercial, haz clic en **Más información → Ejecutar de todas formas**. Si tu PC tiene Windows Smart App Control estricto activado, usa la Opción B con Python.)*

### Opción B — Ejecutar desde código fuente (Python)

#### 1. Clonar el repositorio

```powershell
git clone https://github.com/Reingardo/descargador-universal-pc.git
cd descargador-universal-pc
```

### 2. Crear el entorno virtual e instalar dependencias

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```powershell
.\.venv\Scripts\python.exe run.py
```

*(O sin ventana de consola usando `pythonw.exe`:)*

```powershell
.\.venv\Scripts\pythonw.exe run.py
```

---

## Crear acceso directo de escritorio en Windows (opcional)

Ejecuta este bloque en PowerShell dentro de la carpeta del proyecto para crear el acceso directo en tu Escritorio con el ícono de la app:

```powershell
$proj = (Get-Location).Path
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "Descargador Universal PC.lnk"))
$sc.TargetPath = "$proj\.venv\Scripts\pythonw.exe"
$sc.Arguments = "`"$proj\run.py`""
$sc.WorkingDirectory = $proj
$sc.IconLocation = "$proj\assets\app_logo.ico"
$sc.Save()
```

## Compilar ejecutable `.exe` (opcional)

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller pillow
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed --onedir `
  --name "Descargador Universal PC" `
  --icon "assets\app_logo.ico" `
  --add-data "assets;assets" `
  --collect-binaries imageio_ffmpeg `
  --hidden-import yt_dlp --hidden-import gallery_dl --hidden-import gdown --hidden-import bs4 `
  run.py
```

El ejecutable se generará en `dist\Descargador Universal PC\Descargador Universal PC.exe`.

---

## Ejecutar pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```
