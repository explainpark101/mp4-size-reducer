MP4 Size Reducer (Windows)

This project provides a simple Python app that uses a fixed ffmpeg build to re-encode MP4 files using the command:

    ffmpeg -i input.mp4 output.mp4

Output file name format: {original}_reduced.mp4

Getting started (Windows build):

1. On a Windows machine (or CI runner), run:

    build_windows.bat

   This will create a virtualenv, install requirements, download the fixed ffmpeg build (from GyanD codexffmpeg 8.1.1), and produce a one-file executable in dist\mp4_size_reducer.exe.

2. After build, you can drag-and-drop MP4 files onto the exe, or run it from the command-line:

    mp4_size_reducer.exe file1.mp4 file2.mp4

Notes:
- The download script extracts ffmpeg.exe into ./ffmpeg/ffmpeg.exe.
- If you prefer to provide your own ffmpeg, set the environment variable FFMPEG_PATH to point to the ffmpeg.exe path.

If you want a macOS build or help packaging into an installer, say so.
