#!/usr/bin/env python3
"""Özet sayfasından MP4 video üretir. Chrome ya da Chromium, playwright ve ffmpeg gerekir.

Kullanım: python3 video.py ozet.html video.mp4
Bunlar yoksa sayfanın son ekranındaki "Videoyu kaydet" düğmesi aynı videoyu tarayıcıda üretir.
"""
import base64
import shutil
import subprocess
import sys
from pathlib import Path

FPS = 30


def fail(message):
    sys.exit(f"VİDEO ÜRETİLEMEDİ: {message}\nKişi sayfanın son ekranındaki 'Videoyu kaydet' düğmesini kullanabilir.")


def launch(p):
    names = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
    paths = [None] + [path for path in map(shutil.which, names) if path]
    for path in paths:
        try:
            return p.chromium.launch(executable_path=path)
        except Exception as e:
            error = e
    fail(f"tarayıcı açılamadı: {str(error).splitlines()[0]}")


def main():
    if len(sys.argv) != 3:
        sys.exit("kullanım: video.py ozet.html video.mp4")
    page_path, out_path = Path(sys.argv[1]).resolve(), sys.argv[2]
    if not page_path.is_file():
        sys.exit(f"HATA: {page_path} bulunamadı")
    if not shutil.which("ffmpeg"):
        fail("ffmpeg kurulu değil")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        fail("playwright kurulu değil")

    with sync_playwright() as p:
        browser = launch(p)
        page = browser.new_page()
        page.goto(page_path.as_uri())
        page.evaluate("recap.ready")
        frames = round(page.evaluate("recap.duration") * FPS)
        encoder = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS),
             "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
             "-c:v", "libx264", "-crf", "17", "-colorspace", "bt709", "-color_primaries", "bt709",
             "-color_trc", "bt709", "-movflags", "+faststart", out_path],
            stdin=subprocess.PIPE)
        for i in range(frames):
            url = page.evaluate("t => { recap.drawAt(t); return recap.canvas.toDataURL('image/jpeg', .93); }", i / FPS)
            encoder.stdin.write(base64.b64decode(url.split(",", 1)[1]))
        encoder.stdin.close()
        browser.close()
        if encoder.wait():
            fail("ffmpeg hata verdi")
    print(f"Yazıldı: {out_path} ({frames / FPS:.1f} sn)")


if __name__ == "__main__":
    main()
