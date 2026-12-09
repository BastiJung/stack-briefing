"""Rendert ein Reel (1080x1920, 30 fps) aus einer reel.html.

Die HTML-Datei muss window.render(t), window.SCENES = [[id, start, ende], ...] und window.TOTAL definieren.
Usage: python3 tools/render_reel.py reels/<ordner>/reel.html reels/<ordner>/reel.mp4
"""
import subprocess, os, sys, tempfile, pathlib
from playwright.sync_api import sync_playwright

FPS = 30
html, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
work = pathlib.Path(tempfile.mkdtemp())
files = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(html.as_uri()); pg.wait_for_timeout(400)
    for i, (sid, a, e) in enumerate(pg.evaluate("SCENES")):
        tmp, fin = work / f"s{i}.tmp.mp4", work / f"s{i}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                               "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                               "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)], stdin=subprocess.PIPE)
        for f in range(round((e - a) * FPS)):
            pg.evaluate(f"render({a + f / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        if ff.wait() != 0: sys.exit(f"ffmpeg fehlgeschlagen in Szene {sid}")
        os.rename(tmp, fin); files.append(fin)
    b.close()
lst = work / "list.txt"; lst.write_text("".join(f"file '{f}'\n" for f in files))
joined = work / "joined.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)], check=True)
print("fertig", out)
