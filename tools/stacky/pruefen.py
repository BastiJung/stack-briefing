"""Prüfungen für Stacky-Reels vor dem Rendern.

Usage:
  python3 tools/stacky/pruefen.py reels/<ordner>/scene.json            # alle Prüfungen
  python3 tools/stacky/pruefen.py reels/<ordner>/scene.json --mute-breaths   # gefundene Luftholer stummschalten
  python3 tools/stacky/pruefen.py reels/<ordner>/scene.json --cut 23.09 28.92  # Bereich (Sekunden in voice_roh) herausschneiden

Prüft
  1. Wortgrenzen: berechnete Wortgrenzen gegen kurze Atempausen. Abweichung über 0,3 s heißt, Untertitel laufen hinterher oder vor.
  2. Doppelte Durchgänge: Sprechabschnitte, die fast gleich klingen (Versprecher, Satz neu eingesprochen).
     Behalten wird immer der letzte Durchgang, der erste wird mit --cut entfernt.
  3. Luftholer: hörbare, leise Geräusche in den Pausen zwischen den Sätzen.

Vor jeder Änderung wird die Originalaufnahme einmalig als voice_roh.m4a gesichert. --cut und --mute-breaths
arbeiten immer auf voice_roh.m4a plus den bereits gespeicherten Änderungen in edits.json, damit Zeiten stabil bleiben.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_stacky as R

SR = 16000


def load_pcm(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)


def feats(a, s, e):
    x = a[int(s * SR):int(e * SR)]
    n, h = 512, 160
    if len(x) < n * 2:
        return None
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::h] * np.hanning(n)
    sp = np.abs(np.fft.rfft(fr, axis=1))[:, 3:160]
    f = np.log(np.stack([q.sum(1) for q in np.array_split(sp, 24, axis=1)], 1) + 1e-3)
    f -= f.mean(0)
    return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-6)


def dtw(A, B):
    C = 1 - A @ B.T
    n, m = C.shape
    D = np.full((n + 1, m + 1), np.inf); D[0, 0] = 0
    for i in range(1, n + 1):
        Di, Dp, Ci = D[i], D[i - 1], C[i - 1]
        for j in range(1, m + 1):
            Di[j] = Ci[j - 1] + min(Dp[j], Di[j - 1], Dp[j - 1])
    return D[n, m] / (n + m)


def trim_of(sc, segs):
    t = sc.get("trim_start")
    return t if t is not None else max(0.0, segs[0][0] - 0.25)


def check_words(sc, src, segs, trim):
    units = R.units_from(sc["sentences"])
    if sc.get("segments"):
        groups = [(s - trim, e - trim, idx) for s, e, idx in sc["segments"]]
    else:
        groups = R.align([[a - trim, b - trim] for a, b in segs], units)
    words = R.words_from_groups(groups, units)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-ac", "1", "-af",
                          "silencedetect=noise=-30dB:d=0.07", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) - trim for x in re.findall(r"silence_start: ([\d.]+)", err)]
    en = [float(x) - trim for x in re.findall(r"silence_end: ([\d.]+)", err)]
    bad = []
    for a, b in zip(st, en):
        if b - a >= 0.25 or a <= 0:
            continue
        m = (a + b) / 2
        i = min(range(len(words)), key=lambda k: abs(words[k]["e"] - m))
        w = words[i]
        # Mikropause mitten in einem langen Wort ist normal, nur melden wenn sie nicht im Wort liegt
        inside = any(x["s"] + 0.05 < m < x["e"] - 0.05 and len(x["w"]) > 9 for x in words)
        dev = w["e"] - m
        if abs(dev) > 0.3 and not inside:
            nxt = words[i + 1]["w"] if i + 1 < len(words) else ""
            bad.append((m, w["w"], nxt, dev))
    print("\n[1] Wortgrenzen")
    if not bad:
        print("  OK, alle Wortgrenzen liegen höchstens 0,3 s neben den Atempausen")
    for m, w, n, d in bad:
        print(f"  {m:6.2f}s  {w} | {n}  Untertitel {'zu spät' if d > 0 else 'zu früh'} um {abs(d):.2f}s")
    return bad


def check_dupes(a, segs, trim):
    print("\n[2] Doppelte Durchgänge")
    cands = []
    for i in range(len(segs)):
        for li in (1, 2):
            if i + li > len(segs): continue
            s1, e1 = segs[i][0], segs[i + li - 1][1]
            A = feats(a, s1, e1)
            if A is None: continue
            for j in range(i + li, len(segs)):
                for lj in (1, 2):
                    if j + lj > len(segs): continue
                    s2, e2 = segs[j][0], segs[j + lj - 1][1]
                    r = (e2 - s2) / (e1 - s1)
                    if not 0.75 < r < 1.33 or s2 - e1 > 12: continue
                    B = feats(a, s2, e2)
                    if B is None: continue
                    d = dtw(A, B)
                    if d < 0.15:
                        cands.append((d, s1, e1, s2, e2))
    if not cands:
        print("  OK, keine Wiederholung gefunden")
    for d, s1, e1, s2, e2 in sorted(cands)[:6]:
        print(f"  Abstand {d:.3f}  {s1 - trim:6.2f}-{e1 - trim:6.2f}s klingt wie {s2 - trim:6.2f}-{e2 - trim:6.2f}s "
              f"(roh {s1:.2f}-{e1:.2f} / {s2:.2f}-{e2:.2f})")
    if cands:
        print("  Unter 0,12 ist fast sicher eine Wiederholung. Den ersten Durchgang mit --cut <roh_start> <roh_start_zweiter> entfernen.")
    return cands


def find_breaths(a, segs):
    out = []
    b = int(0.02 * SR)
    for (s0, e0), (s1, e1) in zip(segs, segs[1:]):
        lo, hi = e0 + 0.05, s1 - 0.05
        if hi - lo < 0.2: continue
        x = a[int(lo * SR):int(hi * SR)]
        n = len(x) // b
        if n < 5: continue
        fr = x[:n * b].reshape(n, b)
        db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) / 32768 + 1e-9)
        act = db > -62
        # laengsten zusammenhaengenden Block suchen
        best, cur, start, bs = 0, 0, 0, 0
        for k, v in enumerate(act):
            if v:
                if cur == 0: start = k
                cur += 1
                if cur > best: best, bs = cur, start
            else:
                cur = 0
        if best * 0.02 >= 0.15 and db[bs:bs + best].max() < -38:
            out.append((lo + bs * 0.02 - 0.03, lo + (bs + best) * 0.02 + 0.03, float(db[bs:bs + best].max())))
    return out


def edits_path(d): return os.path.join(d, "edits.json")


def apply_edits(d):
    raw = os.path.join(d, "voice_roh.m4a")
    ed = json.load(open(edits_path(d))) if os.path.exists(edits_path(d)) else {"mute": [], "cut": []}
    filt = []
    for s, e in ed["mute"]:
        filt.append(f"volume=enable='between(t,{s:.3f},{e:.3f})':volume=0")
    if ed["cut"]:
        cond = "+".join(f"between(t,{s:.4f},{e:.4f})" for s, e in ed["cut"])
        filt.append(f"aselect='not({cond})',asetpts=N/SR/TB")
    args = ["ffmpeg", "-v", "error", "-y", "-i", raw]
    if filt: args += ["-af", ",".join(filt)]
    subprocess.run(args + ["-c:a", "aac", "-b:a", "192k", os.path.join(d, "voice.m4a")], check=True)
    print(f"  voice.m4a neu geschrieben ({len(ed['mute'])} stummgeschaltet, {len(ed['cut'])} geschnitten)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene")
    ap.add_argument("--mute-breaths", action="store_true")
    ap.add_argument("--cut", nargs=2, type=float, metavar=("ROH_START", "ROH_ENDE"))
    a_ = ap.parse_args()
    d = os.path.dirname(os.path.abspath(a_.scene))
    sc = json.load(open(a_.scene))
    voice = os.path.join(d, sc["audio"])
    raw = os.path.join(d, "voice_roh.m4a")
    if (a_.cut or a_.mute_breaths) and not os.path.exists(raw):
        os.replace(voice, raw)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c", "copy", voice], check=True)
    if a_.cut or a_.mute_breaths:
        ed = json.load(open(edits_path(d))) if os.path.exists(edits_path(d)) else {"mute": [], "cut": []}
        if a_.cut:
            ed["cut"].append(list(a_.cut))
        if a_.mute_breaths:
            ra = load_pcm(raw)
            rsegs, _ = R.silence_segments(raw)
            ed["mute"] = [[s, e] for s, e, _ in find_breaths(ra, rsegs)]
        json.dump(ed, open(edits_path(d), "w"), indent=1)
        apply_edits(d)

    segs, dur = R.silence_segments(voice)
    trim = trim_of(sc, segs)
    a = load_pcm(voice)
    print(f"Aufnahme {dur:.1f}s, {len(segs)} Sprechabschnitte, Stille am Anfang {trim:.2f}s")
    check_words(sc, voice, segs, trim)
    check_dupes(a, segs, trim)
    print("\n[3] Luftholer in Pausen")
    br = find_breaths(a, segs)
    if not br:
        print("  OK, keine hörbaren Geräusche in den Pausen")
    for s, e, db in br:
        print(f"  {s - trim:6.2f}-{e - trim:6.2f}s im Reel (roh {s:.2f}-{e:.2f}), bis {db:.0f} dB")
    if br and not a_.mute_breaths:
        print("  Stummschalten mit --mute-breaths")


if __name__ == "__main__":
    main()
