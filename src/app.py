#!/usr/bin/env python3
"""
Windows-oriented MP4 size reducer using a fixed ffmpeg binary.
- Looks for ffmpeg at: env FFMPEG_PATH, ./ffmpeg/ffmpeg.exe
- Accepts file paths as command-line args (drag-and-drop onto exe), or opens a GUI file selector when no args provided.
- Produces {orig}_reduced.mp4 in same directory, avoiding name collisions.
"""
import sys
import os
from pathlib import Path
import subprocess
import shlex

SCRIPT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_FFMPEG = SCRIPT_DIR / 'ffmpeg' / 'ffmpeg.exe'


def ffmpeg_path():
    env = os.environ.get('FFMPEG_PATH')
    if env:
        return Path(env)
    if DEFAULT_FFMPEG.exists():
        return DEFAULT_FFMPEG
    # also accept ffmpeg/bin/ffmpeg.exe
    alt = SCRIPT_DIR / 'ffmpeg' / 'bin' / 'ffmpeg.exe'
    if alt.exists():
        return alt
    return None


def make_output_path(inp: Path) -> Path:
    base = inp.stem
    out_dir = inp.parent
    candidate = out_dir / f"{base}_reduced.mp4"
    if not candidate.exists():
        return candidate
    i = 1
    while True:
        cand = out_dir / f"{base}_reduced_{i}.mp4"
        if not cand.exists():
            return cand
        i += 1


def run_ffmpeg(input_path: Path, output_path: Path, ffmpeg_bin: Path, logger=None) -> bool:
    cmd = [str(ffmpeg_bin), '-y', '-i', str(input_path), str(output_path)]
    if logger:
        logger(f"Running: {' '.join(shlex.quote(p) for p in cmd)}\n")
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            if logger:
                logger(line)
        proc.wait()
        return proc.returncode == 0
    except FileNotFoundError:
        if logger:
            logger(f"ffmpeg not found at {ffmpeg_bin}\n")
        return False
    except Exception as e:
        if logger:
            logger(f"Error running ffmpeg: {e}\n")
        return False


def process_files(paths, logger=None):
    ff = ffmpeg_path()
    if not ff or not ff.exists():
        msg = f"ffmpeg binary not found. Run scripts\\download_ffmpeg.py to fetch the fixed ffmpeg build, or set FFMPEG_PATH.\n"
        if logger:
            logger(msg)
        else:
            print(msg, file=sys.stderr)
        return
    for p in paths:
        p = Path(p)
        if not p.exists() or not p.is_file():
            if logger:
                logger(f"Skipping (not a file): {p}\n")
            continue
        if p.suffix.lower() != '.mp4':
            if logger:
                logger(f"Skipping (not .mp4): {p}\n")
            continue
        out = make_output_path(p)
        if logger:
            logger(f"Processing: {p} -> {out}\n")
        ok = run_ffmpeg(p, out, ff, logger)
        if logger:
            logger(f"Result: {'OK' if ok else 'FAILED'}\n\n")


# Minimal GUI fallback when no args are provided

def run_gui():
    try:
        import tkinter as tk
        from tkinter import filedialog, scrolledtext
    except Exception:
        print('Tkinter not available. Please provide files as command-line arguments.', file=sys.stderr)
        return
    root = tk.Tk()
    root.title('MP4 Size Reducer')
    root.geometry('640x360')
    lbl = tk.Label(root, text='Drag files onto the exe or use the button to select MP4 files')
    lbl.pack(pady=6)
    txt = scrolledtext.ScrolledText(root, height=15)
    txt.pack(fill='both', expand=True, padx=8, pady=8)

    def logger(s):
        txt.insert('end', s)
        txt.see('end')

    def select_files():
        paths = filedialog.askopenfilenames(title='Select MP4 files', filetypes=[('MP4 files','*.mp4'), ('All files','*.*')])
        if paths:
            logger(f"Selected: {paths}\n")
            root.after(50, lambda: process_files(paths, logger))

    btn = tk.Button(root, text='Select MP4 files...', command=select_files)
    btn.pack(pady=6)

    root.mainloop()


def main():
    args = sys.argv[1:]
    if args:
        process_files(args, logger=lambda s: print(s, end=''))
    else:
        run_gui()


if __name__ == '__main__':
    main()
