@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
  echo Please follow README.md to create .venv and install AutoCut Pro.
  pause
  exit /b 1
)
echo Open http://127.0.0.1:8765 in a browser. Ctrl+C to stop.
".venv\Scripts\python.exe" -m autocut_pro serve --host 127.0.0.1 --port 8765
if errorlevel 1 pause
