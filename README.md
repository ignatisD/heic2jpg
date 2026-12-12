# heic2jpg

Small Windows app that converts iPhone HEIC photos to JPEG for photo albums.

- Output goes into a `jpeg` subfolder next to the originals (`IMG_1234.HEIC` → `jpeg\IMG_1234.jpg`).
- Photos come out upright, converted to sRGB, with EXIF/XMP metadata kept (including GPS location).
- Long edge capped at 4032 px (prints up to ~34 cm at 300 dpi), JPEG quality 90.
- Files whose JPEG already exists are skipped, so re-running a folder is safe.
- Reads `.heic` and `.heif`; folders are not searched recursively.
- HDR is dropped: the JPEG is standard dynamic range.
- No Windows HEVC extension needed; the decoder is bundled.

## Usage

`heic2jpg.exe` is a single portable file for Windows 10/11 x64. Copy it to a local folder and run it:

- **Drag and drop**: drop HEIC files or a folder onto `heic2jpg.exe`.
- **Window**: open it and use *Choose photos…* or *Choose folder…*.
- **Send to** (optional): press `Win+R`, open `shell:sendto` and put a shortcut to `heic2jpg.exe` there. Then right-click photos → *Send to* → the shortcut.

Notes:
- Run it from a local drive. Launched from a network share or `\\wsl.localhost`, Windows may stop it with a security prompt.
- The exe is unsigned. If it arrives by download or email, Windows SmartScreen may warn: *More info* → *Run anyway*.
- Startup takes 1–2 s because the single-file exe unpacks itself to a temp folder.

## Build

Builds on Windows only (PyInstaller does not cross-compile).

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/): `winget install --id=astral-sh.uv -e`
2. From the project folder: `powershell -ExecutionPolicy Bypass -File build.ps1`

The exe lands in `dist\heic2jpg.exe`. uv installs Python 3.13 and the dependencies itself. The build environment lives in `%LOCALAPPDATA%\heic2jpg\venv` and the build files in `%TEMP%\heic2jpg-build`, so the project folder can be shared with WSL.

## Development

```sh
uv sync
uv run pytest
uv run python src/app.py [files or folders]   # needs a Python with Tk
```

- `src/convert.py`: the conversion (pillow-heif + Pillow).
- `src/app.py`: the Tkinter window and command-line handling.
- Settings (`MAX_EDGE`, `QUALITY`, `OUT_DIR`, `EXTENSIONS`) are constants at the top of `src/convert.py`.
