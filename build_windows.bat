@echo off
REM Build script for Windows. Run in a Windows environment (e.g., Windows machine or CI runner).
REM Steps: create virtualenv, install requirements, download ffmpeg, build one-file exe with PyInstaller.
:: Create venv
python -m venv .venv
.venv\Scripts\activate
:: Upgrade pip and install requirements
pip install --upgrade pip
pip install -r requirements.txt
:: Download fixed ffmpeg build into ./ffmpeg
python scripts\download_ffmpeg.py
:: Build with PyInstaller (include ffmpeg directory)
REM --noconsole to make GUI app; remove if you want console output in the exe.
pyinstaller --onefile --noconsole --add-data "ffmpeg;ffmpeg" --name mp4_size_reducer src\app.py
necho Build complete. The executable will be in dist\mp4_size_reducer.exe
pause
