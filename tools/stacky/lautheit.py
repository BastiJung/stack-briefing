#!/usr/bin/env python3
"""Bringt den Ton auf Social-Media-Lautstaerke (etwa -15 LUFS, Spitzen unter -1 dB).

render_stacky.py ruft das am Ende selbst auf. Fuer ein vorhandenes Video von Hand:
  python3 tools/stacky/lautheit.py reels/<ordner>/reel.mp4
Das Bild wird nur kopiert. Ist der Ton schon laut genug, bleibt die Datei unveraendert.
"""
import os, re, subprocess, sys

ZIEL = -15.0
VOR = "highpass=f=70,acompressor=threshold=-26dB:ratio=2.5:attack=8:release=150:makeup=1"


def lufs(pfad, vor=""):
    f = (vor + "," if vor else "") + "ebur128"
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", pfad, "-af", f, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])


def angleichen(video, ziel=ZIEL):
    vorher = lufs(video)
    if vorher > ziel - 1.5:
        return vorher, vorher
    gain = ziel - lufs(video, VOR)
    tmp = video + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-c:v", "copy", "-af",
                    f"{VOR},volume={gain:.1f}dB,aresample=192000,"
                    "alimiter=limit=0.80:attack=3:release=60:level=false,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, video)
    return vorher, lufs(video)


if __name__ == "__main__":
    for v in sys.argv[1:]:
        a, b = angleichen(v)
        print(f"{v}  {a:.1f} -> {b:.1f} LUFS")
