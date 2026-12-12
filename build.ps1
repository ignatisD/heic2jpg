# Builds a portable dist\heic2jpg.exe (single file, copy it to any Windows 10/11 x64 PC).
# Needs uv on Windows:  winget install --id=astral-sh.uv -e
# Run:  powershell -ExecutionPolicy Bypass -File build.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

# Keep the Windows venv and build files out of the project folder (the WSL .venv lives there).
$env:UV_PROJECT_ENVIRONMENT = Join-Path $env:LOCALAPPDATA 'heic2jpg\venv'
$work = Join-Path $env:TEMP 'heic2jpg-build'

uv sync
uv run pyinstaller --noconfirm --onefile --windowed --name heic2jpg --paths src `
    --workpath $work --specpath $work --distpath dist src\app.py
Write-Host "Built $(Join-Path $PSScriptRoot 'dist\heic2jpg.exe')"
