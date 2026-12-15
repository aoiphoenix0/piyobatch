@echo off
rem PiyoBatch Windows setup - creates .venv and installs dependencies.
setlocal
cd /d %~dp0

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python not found. Install Python 3.12 from https://www.python.org/downloads/
  echo         and check "Add python.exe to PATH" during installation.
  pause
  exit /b 1
)

where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo [WARN] FFmpeg not found on PATH. Rendering needs FFmpeg:
  echo        winget install Gyan.FFmpeg   ^(or https://ffmpeg.org/download.html^)
)

if not exist .venv (
  echo Creating virtual environment...
  python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -e .

echo.
echo Setup complete! Try:
echo   .venv\Scripts\activate
echo   piyobatch doctor
echo   piyobatch generate --theme "富士山" --genre trivia
echo   piyobatch gui
pause
