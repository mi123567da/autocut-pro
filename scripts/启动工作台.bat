@echo off
setlocal
cd /d "%~dp0.."
set "previousCp="
for /f "tokens=2 delims=:" %%A in ('chcp') do set "previousCp=%%A"
chcp 65001 >nul
if not exist ".venv\Scripts\python.exe" (
  echo 未找到项目的 Python 环境。请先按 README.md 的 Windows 步骤创建 .venv 并安装依赖。
  echo Please follow README.md to create .venv and install AutoCut Pro.
  if defined previousCp chcp %previousCp% >nul
  pause
  exit /b 1
)
echo 服务启动后，请在浏览器中打开 http://127.0.0.1:8765 ，按 Ctrl+C 停止服务。
echo Open http://127.0.0.1:8765 in a browser. Ctrl+C to stop.
if defined previousCp chcp %previousCp% >nul
".venv\Scripts\python.exe" -m autocut_pro serve --host 127.0.0.1 --port 8765
if errorlevel 1 pause
