#!/usr/bin/env python3
"""
Download and extract a fixed ffmpeg build (7z) and place ffmpeg.exe at ./ffmpeg/ffmpeg.exe
Designed for Windows builds (extracts the binary from the 7z archive).
"""
import os
import sys
import tempfile
import shutil
from pathlib import Path

URL = "https://github.com/GyanD/codexffmpeg/releases/download/8.1.1/ffmpeg-8.1.1-full_build.7z"
OUT_DIR = Path(__file__).resolve().parents[1] / "ffmpeg"


def download_file(url, dest, chunk_size=8192):
    import requests
    from tqdm import tqdm
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    total = int(resp.headers.get("content-length", 0))
    with open(dest, "wb") as f, tqdm(total=total, unit="B", unit_scale=True, desc=dest.name) as pbar:
        for chunk in resp.iter_content(chunk_size=chunk_size):
            if not chunk:
                continue
            f.write(chunk)
            pbar.update(len(chunk))


def extract_ffmpeg_from_7z(archive_path, out_dir: Path):
    import py7zr
    with py7zr.SevenZipFile(archive_path, mode='r') as z:
        allnames = z.getnames()
        # find candidate entries that look like ffmpeg.exe
        candidates = [n for n in allnames if n.lower().endswith('ffmpeg.exe')]
        if not candidates:
            raise RuntimeError('ffmpeg.exe not found inside archive')
        # prefer bin/ffmpeg.exe
        chosen = None
        for c in candidates:
            if '/bin/ffmpeg.exe' in c.replace('\\', '/').lower():
                chosen = c
                break
        if chosen is None:
            chosen = candidates[0]
        # extract only that file
        tmpdir = out_dir / "tmp_extract"
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir(parents=True)
        z.extract(targets=[chosen], path=tmpdir)
        # locate extracted file
        extracted = None
        for p in tmpdir.rglob('ffmpeg.exe'):
            extracted = p
            break
        if extracted is None:
            raise RuntimeError('extraction failed; ffmpeg.exe not found after extract')
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / 'ffmpeg.exe'
        shutil.move(str(extracted), str(dest))
        shutil.rmtree(tmpdir)
        return dest


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        archive_path = td / "ffmpeg.7z"
        print(f"Downloading {URL} -> {archive_path}")
        download_file(URL, archive_path)
        print("Extracting ffmpeg.exe from archive...")
        dest = extract_ffmpeg_from_7z(archive_path, OUT_DIR)
        print(f"ffmpeg extracted to: {dest}")
        print("Done. You can now build the Windows executable (see README or run build script).")


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('ERROR:', e)
        sys.exit(1)
