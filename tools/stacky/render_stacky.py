"""Stacky-Reel rendern: Sprachaufnahme + Skript + Szenen-JSON -> fertiges Reel (1080x1920, 30 fps).

Usage:
  python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json            # rendert reel.mp4 in den Ordner
  python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json --stills 3 12 30   # nur Testbilder (Sekunden)
  python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json --timing   # nur Satz-Zuordnung anzeigen

Ablauf:
  1. Pausen in der Aufnahme finden (ffmpeg silencedetect).
  2. Sprechabschnitte per Silben-Schaetzung auf die Saetze (und Komma-Teile) aus scene.json verteilen.
     Klappt gut, wenn das Skript fast woertlich gesprochen wird. Sonst "segments" in scene.json von Hand setzen.
  3. Woerter innerhalb eines Abschnitts nach Silben verteilen -> Untertitel Wort fuer Wort.
  4. Frames mit Cairo zeichnen (Hintergrund, Karte oben, Stacky-Pose mit Mundbewegung nach Lautstaerke, Untertitel)
     und mit ffmpeg zusammen mit dem Ton encodieren.

Benoetigt: ffmpeg, pip install cairocffi numpy pillow. Schriften liegen in tools/stacky/fonts und werden bei Bedarf installiert.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image
import cairocffi as cairo

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
FONT, MONO = "Space Grotesk Light", "JetBrains Mono"


def ensure_fonts():
    out = subprocess.run(["fc-list"], capture_output=True, text=True).stdout
    if "Space Grotesk" in out and "JetBrains Mono" in out:
        return
    dst = os.path.expanduser("~/.fonts"); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(HERE, "fonts")):
        shutil.copy(os.path.join(HERE, "fonts", f), dst)
    subprocess.run(["fc-cache", "-f"], capture_output=True)


def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


CYAN, RED, WHITE, DARK, SKY = hexc("#22D3EE"), hexc("#F87171"), hexc("#F8FAFC"), hexc("#050A14"), hexc("#7DD3FC")
GREY, GREEN = hexc("#94A3B8"), hexc("#4ADE80")

# ---------------------------------------------------------------- timing
SPOKEN_DIGITS = {"0": "null", "1": "eins", "2": "zwei", "3": "drei", "4": "vier", "5": "fünf", "6": "sechs", "7": "sieben", "8": "acht", "9": "neun"}

# Als Wort gesprochene Abkuerzungen und Produktnamen, die die Regeln unten falsch zaehlen
SPOKEN_SYL = {"ram": 1, "rom": 1, "nas": 1, "lan": 1, "wlan": 2, "n100": 3, "gigabyte": 3, "terabyte": 3}


def syl(word):
    w = word.strip(".,?!:;\"'()").lower()
    if w in SPOKEN_SYL:
        return SPOKEN_SYL[w]
    if "-" in w.strip("-"):                 # Mini-PC: Teile einzeln zaehlen, PC wird buchstabiert
        return sum(syl(p) for p in word.strip(".,?!:;\"'()").split("-") if p)
    if re.fullmatch(r"[\wäöü-]+(\.[\wäöü-]+)+", w):  # Dateinamen wie rechnung.pdf.js: "Punkt" plus Endungen buchstabiert
        head, *exts = w.split(".")
        return syl(head) + sum(1 + (len(e) if len(e) <= 4 else syl(e)) for e in exts)
    if re.fullmatch(r"\d+", w):
        return max(2, len(w) * 2)          # Zahlen grob: zwei Silben pro Ziffer
    if re.fullmatch(r"[a-zäöü]{1,4}", w) and w.upper() == word.strip(".,?!"):
        return len(w)                       # Abkuerzungen wie PC, KI, USB
    n = len(re.findall(r"(?:au|ei|eu|äu|ie|[aeiouyäöü])+", w))
    return max(1, n)


def silence_segments(audio, noise_db=-35, min_sil=0.25, min_speech=0.3):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", audio, "-ac", "1", "-af",
                          f"silencedetect=noise={noise_db}dB:d={min_sil}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    hh, mm, ss = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    dur = int(hh) * 3600 + int(mm) * 60 + float(ss)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    sil = []
    for i, e in enumerate(ends):
        s = starts[i] if i < len(starts) else 0.0
        if i == 0 and (not starts or starts[0] > e):  # Stille ab 0
            s = 0.0
        sil.append((s, e))
    if len(starts) > len(ends):
        sil.append((starts[-1], dur))
    sil.sort()
    speech, t = [], 0.0
    for s, e in sil:
        if s - t >= min_speech:
            speech.append([t, s])
        t = max(t, e)
    if dur - t >= min_speech:
        speech.append([t, dur])
    return speech, dur


def units_from(sentences):
    """Satz -> Teile an Kommas. Jede Einheit: (satz_index, [woerter])"""
    units = []
    for si, s in enumerate(sentences):
        part = []
        for tok in s["text"].split():
            part.append(tok)
            if tok.endswith(","):
                units.append((si, part)); part = []
        if part:
            units.append((si, part))
    return units


def align(segments, units):
    """DP: zusammenhaengende Gruppen von Sprechabschnitten <-> Gruppen von Einheiten, Dauer passend zu Silben."""
    us = [sum(syl(w) for w in u[1]) for u in units]
    sd = [b - a for a, b in segments]
    rate = sum(sd) / sum(us)
    n, m = len(units), len(segments)
    INF = 1e18
    cost = [[INF] * (m + 1) for _ in range(n + 1)]; back = {}
    cost[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if cost[i][j] == INF:
                continue
            for k in range(1, 6):
                if i + k > n: break
                for l in range(1, 4):
                    if j + l > m: break
                    d = segments[j + l - 1][1] - segments[j][0]
                    exp = sum(us[i:i + k]) * rate
                    c = math.log(d / exp) ** 2 + 0.15 * (l - 1) + 0.02 * (k - 1)
                    # Abschnittswechsel mitten im Satz (nicht an Komma) leicht bestrafen
                    if l > 1: c += 0.1
                    if cost[i][j] + c < cost[i + k][j + l]:
                        cost[i + k][j + l] = cost[i][j] + c; back[(i + k, j + l)] = (i, j)
    if cost[n][m] == INF:
        sys.exit("Zuordnung fehlgeschlagen: Skript und Aufnahme passen nicht zusammen. Setze 'segments' in scene.json von Hand.")
    groups, ij = [], (n, m)
    while ij != (0, 0):
        pi, pj = back[ij]
        groups.append((segments[pj][0], segments[ij[1] - 1][1], list(range(pi, ij[0]))))
        ij = (pi, pj)
    return groups[::-1]


def words_from_groups(groups, units):
    words = []
    for start, end, uidx in groups:
        toks = [(units[u][0], w) for u in uidx for w in units[u][1]]
        weights = [syl(w) for _, w in toks]
        t, dur, tot = start, end - start, sum(weights)
        for (si, w), wt in zip(toks, weights):
            d = dur * wt / tot
            words.append({"s": round(t, 3), "e": round(t + d, 3), "w": w, "sent": si}); t += d
    return words

# ---------------------------------------------------------------- drawing


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def text(cr, s, x, y, size, color, font=FONT, bold=True, anchor="left", maxw=None):
    cr.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    while maxw and cr.text_extents(s)[4] > maxw and size > 18:
        size -= 2; cr.set_font_size(size)
    adv = cr.text_extents(s)[4]
    if anchor == "center": x -= adv / 2
    cr.move_to(x, y); cr.set_source_rgb(*color); cr.show_text(s)
    return adv


def check_mark(cr, x, y, color):
    cr.set_source_rgb(*color); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x, y); cr.line_to(x + 14, y + 14); cr.line_to(x + 38, y - 14); cr.stroke()


PW, PH = 900, 560


def make_shot(path, crop):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(tuple(crop))
    tmp = os.path.join("/tmp", "stacky_shot.png"); im.save(tmp)
    shot = cairo.ImageSurface.create_from_png(tmp)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); cr = cairo.Context(s)
    rrect(cr, 0, 0, PW, PH, 28); cr.set_source_rgb(1, 1, 1); cr.fill()
    sc = min((PH - 40) / shot.get_height(), (PW - 40) / shot.get_width())
    sw, sh = shot.get_width() * sc, shot.get_height() * sc
    cr.save(); cr.translate((PW - sw) / 2, (PH - sh) / 2); cr.scale(sc, sc); cr.set_source_surface(shot, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_BEST); cr.paint(); cr.restore()
    return s


def make_card(spec):
    """spec: {"style": "check"|"numbered"|"warn"|"list"|"file", "title": str, "items": [str], "note": str}"""
    style = spec.get("style", "list"); warn = style == "warn"
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); cr = cairo.Context(s)
    rrect(cr, 2, 2, PW - 4, PH - 4, 28); cr.set_source_rgb(*hexc("#111C30")); cr.fill_preserve()
    cr.set_source_rgb(*(RED if warn else hexc("#1E3A5F"))); cr.set_line_width(4); cr.stroke()
    items = spec.get("items", [])
    if style == "file":
        rrect(cr, 90, 120, 220, 290, 18); cr.set_source_rgb(*WHITE); cr.fill()
        cr.set_source_rgb(*hexc("#CBD5E1"))
        for i, wd in enumerate([150, 170, 120, 160, 100]):
            rrect(cr, 125, 170 + i * 40, wd, 14, 7); cr.fill()
        rrect(cr, 125, 375, 90, 18, 9); cr.set_source_rgb(*RED); cr.fill()
        text(cr, spec.get("badge", "PDF"), 140, 390, 18, WHITE, MONO)
        text(cr, spec.get("title", ""), 360, 220, 38, WHITE, MONO, bold=False, maxw=500)
        if len(items) > 0: text(cr, items[0], 360, 290, 40, GREY, bold=False, maxw=500)
        if len(items) > 1: text(cr, items[1], 360, 360, 48, RED, maxw=500)
        return s
    text(cr, spec.get("title", ""), 60, 112, 56 if warn else 52, RED if warn else WHITE, maxw=780)
    n = max(1, len(items)); step = min(110, 380 // n)
    for i, lab in enumerate(items):
        y = 220 + i * step
        if style == "check":
            rrect(cr, 60, y - 50, 780, step - 20, 20); cr.set_source_rgb(*hexc("#0B1220")); cr.fill()
            check_mark(cr, 95, y - 5, GREEN); text(cr, lab, 170, y + 14, 46, WHITE, bold=False, maxw=650)
        elif style in ("numbered", "warn"):
            cr.arc(95, y, 30, 0, 2 * math.pi); cr.set_source_rgb(*(RED if warn else CYAN)); cr.fill()
            text(cr, str(i + 1), 95, y + 15, 40, DARK, anchor="center"); text(cr, lab, 150, y + 16, 46, WHITE, maxw=690)
        else:
            cr.arc(80, y, 9, 0, 2 * math.pi); cr.set_source_rgb(*CYAN); cr.fill()
            text(cr, lab, 110, y + 15, 44, WHITE, bold=False, maxw=730)
    if spec.get("note"):
        text(cr, spec["note"], 60, PH - 50, 32, GREY, bold=False, maxw=780)
    return s


def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3


# Untertitel bleiben in der Mitte, damit Instagram/TikTok-Symbole rechts und Profilbilder links nichts verdecken
SUB_MAX_W = 720


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene"); ap.add_argument("--stills", nargs="*", type=float); ap.add_argument("--timing", action="store_true")
    a = ap.parse_args()
    ensure_fonts()
    folder = os.path.dirname(os.path.abspath(a.scene))
    sc = json.load(open(a.scene))
    sents = sc["sentences"]
    src = os.path.join(folder, sc["audio"])

    # Ton vorbereiten (Stille am Anfang kuerzen)
    voice = os.path.join("/tmp", "stacky_voice.m4a")
    trim = sc.get("trim_start")
    segs, dur = silence_segments(src)
    if trim is None:
        trim = max(0.0, segs[0][0] - 0.25) if segs else 0.0
    end_t = min(dur, segs[-1][1] + 0.8) if segs else dur
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{trim}", "-to", f"{end_t}", "-i", src,
                    "-c:a", "aac", "-b:a", "192k", voice], check=True)
    segs = [[s - trim, e - trim] for s, e in segs if e > trim]
    DUR = end_t - trim

    units = units_from(sents)
    if sc.get("segments"):
        groups = [(s - trim, e - trim, idx) for s, e, idx in sc["segments"]]
    else:
        groups = align(segs, units)
    words = words_from_groups(groups, units)
    json.dump(words, open(os.path.join(folder, "words.json"), "w"), ensure_ascii=False)
    if a.timing:
        for s, e, idx in groups:
            print(f"{s:6.2f}-{e:6.2f}  " + " | ".join(" ".join(units[u][1]) for u in idx))
        return

    # Mund nach Lautstaerke
    wav = "/tmp/stacky_a48.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", voice, "-ac", "1", "-ar", "48000", wav], check=True)
    with wave.open(wav) as wf:
        smp = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32)
    hop, nfr = 48000 // FPS, int(DUR * FPS) + 1
    rms = np.array([np.sqrt(np.mean(smp[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(smp) - 1 else 0 for i in range(nfr)])
    thr = np.percentile(rms[rms > 0], 60) * 0.55
    mouth = rms > thr
    for i in range(2, nfr):
        if mouth[i] and mouth[i - 1] and mouth[i - 2]: mouth[i] = False

    poses = {}
    for s in sents:
        p = s.get("pose", "sprechen")
        for st in ("closed", "open"):
            if (p, st) not in poses:
                poses[(p, st)] = cairo.ImageSurface.create_from_png(os.path.join(HERE, "poses", f"{p}_{st}.png"))
    shot = make_shot(os.path.join(folder, sc["screenshot"]), sc.get("screenshot_crop")) if sc.get("screenshot") else None
    panels = {}
    shot_cache = {}
    for i, s in enumerate(sents):
        pn = s.get("panel")
        if pn == "shot": panels[i] = shot
        elif isinstance(pn, dict) and "shot" in pn:
            # weiterer Screenshot im Ordner, z. B. {"shot": "quelle2.png", "crop": [x0, y0, x1, y1]}
            key = (pn["shot"], tuple(pn.get("crop") or ()))
            if key not in shot_cache:
                shot_cache[key] = make_shot(os.path.join(folder, pn["shot"]), pn.get("crop"))
            panels[i] = shot_cache[key]
        elif isinstance(pn, dict): panels[i] = make_card(pn)

    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(bg)
    c.set_source_rgb(*hexc("#0B1220")); c.paint()
    c.set_source_rgb(*hexc("#14213A")); c.set_line_width(2)
    for x in range(0, W + 1, 90): c.move_to(x, 0); c.line_to(x, H)
    for y in range(0, H + 1, 90): c.move_to(0, y); c.line_to(W, y)
    c.stroke()
    text(c, "stack.briefing", 90, 158, 38, SKY, MONO, bold=False)
    cat = sc.get("category", "")
    if cat:
        c.select_font_face(MONO, 0, 0); c.set_font_size(28); pw = c.text_extents(cat)[4] + 44
        rrect(c, W - 90 - pw, 120, pw, 54, 27); c.set_source_rgb(*hexc(sc.get("category_color", "#22D3EE"))); c.fill()
        text(c, cat, W - 90 - pw + 22, 157, 28, DARK, MONO, bold=False)

    chunks = []
    for si in sorted(set(w["sent"] for w in words)):
        cur = []
        for w in [x for x in words if x["sent"] == si]:
            if cur and sum(len(x["w"]) for x in cur) + len(w["w"]) > 26:  # sehr lange Woerter allein zeigen
                chunks.append(cur); cur = []
            cur.append(w)
            if len(cur) == 3 or sum(len(x["w"]) for x in cur) > 14 or w["w"][-1] in ".,?!":
                chunks.append(cur); cur = []
        if cur: chunks.append(cur)

    def sentence_at(t):
        cur = 0
        for w in words:
            if w["s"] <= t + 0.05: cur = w["sent"]
        return cur

    def chunk_at(t):
        best = None
        for ch in chunks:
            if ch[0]["s"] - 0.04 <= t <= ch[-1]["e"] + 0.25: best = ch
        return best

    # Cover-Titel: steht gross oben, bis die erste Karte kommt (fuer Vorschaubild und Profilraster)
    cover = sc.get("cover_title", "").strip()
    # bis zur ersten Karte oder zum ersten Satz nach dem Einstieg, mindestens bis Ende des ersten Satzes und 2,5 s
    hook_end = next((i for i, s in enumerate(sents) if i > 0 and (i in panels or s.get("pose", "sprechen") != "staunen")), None)
    first_end = max((w["e"] for w in words if w["sent"] == 0), default=2.5)
    cover_end = min(8.0, max(2.5, first_end, min((w["s"] for w in words if w["sent"] == hook_end), default=6.0))) if cover else 0
    cover_srf = None
    if cover:
        cover_srf = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH); cc = cairo.Context(cover_srf)
        acc_c = hexc(sc.get("category_color", "#22D3EE"))
        size = 124
        while True:
            cc.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); cc.set_font_size(size)
            lines, cur = [], ""
            for wd in cover.split():
                tst = (cur + " " + wd).strip()
                if cc.text_extents(tst)[4] <= PW - 40 or not cur: cur = tst
                else: lines.append(cur); cur = wd
            lines.append(cur)
            if (len(lines) <= 3 and all(cc.text_extents(l)[4] <= PW - 40 for l in lines)) or size <= 60: break
            size -= 6
        lh = size * 1.12; top = (PH - lh * len(lines)) / 2 + size * 0.85
        for i, l in enumerate(lines):
            cc.move_to(20, top + i * lh); cc.text_path(l)
            cc.set_source_rgb(*DARK); cc.set_line_width(18); cc.set_line_join(cairo.LINE_JOIN_ROUND); cc.stroke_preserve()
            cc.set_source_rgb(*WHITE); cc.fill()
        ux = 20; uy = top + (len(lines) - 1) * lh + size * 0.32
        rrect(cc, ux, uy, min(PW - 40, 260), 16, 8); cc.set_source_rgb(*acc_c); cc.fill()

    # Vollbild-Cover: "cover_image" (mit Titel, steht zuerst) und "cover_image_bg" (gleiches Motiv, unten frei fuer Untertitel)
    cov_full, cov_bg = None, None
    if sc.get("cover_image"):
        cov_full = cairo.ImageSurface.create_from_png(os.path.join(folder, sc["cover_image"]))
        cov_bg = cairo.ImageSurface.create_from_png(os.path.join(folder, sc["cover_image_bg"])) if sc.get("cover_image_bg") else cov_full
        cover_srf = None
        cover_end = min(8.0, max(2.5, first_end + 0.1))
    COVER_HOLD = 1.2  # so lange steht das ganze Cover, dann kommen die Untertitel

    LA, LB = (240, 600, 600), (320, 860, 440)
    stills = set(int(round(x * FPS)) for x in (a.stills or []))
    out = os.path.join(folder, sc.get("output", "reel.mp4"))
    ff = None if stills else subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", voice, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    frame = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    since, prev, lt = 0, None, 0.0
    for f in range(nfr):
        t = f / FPS; si = sentence_at(t); pk = si if si in panels else None
        if pk != prev: since, prev = f, pk
        cover_on = cover_srf is not None and t < cover_end
        if f == 0 and cover_on: lt = 1.0
        lt += ((1.0 if (pk is not None or cover_on) else 0.0) - lt) * 0.25
        if stills and f not in stills: continue
        cr = cairo.Context(frame); cr.set_source_surface(bg); cr.paint()
        if cover_srf is not None and t < cover_end + 0.3 and pk is None:
            k = 1.0 - ease((t - cover_end) / 0.3) if t > cover_end else 1.0
            cr.save(); cr.translate(90, 230); cr.set_source_surface(cover_srf); cr.paint_with_alpha(k); cr.restore()
        if pk is not None:
            k = ease((f - since) / 8); s = 0.9 + 0.1 * k
            cr.save(); cr.translate(90 + PW / 2, 230 + PH / 2); cr.scale(s, s); cr.translate(-PW / 2, -PH / 2)
            cr.set_source_surface(panels[pk]); cr.paint_with_alpha(k); cr.restore()
        x = LA[0] + (LB[0] - LA[0]) * lt; y = LA[1] + (LB[1] - LA[1]) * lt + math.sin(t * 2 * math.pi * 0.7) * 6
        wd = LA[2] + (LB[2] - LA[2]) * lt
        pose = poses[(sents[si].get("pose", "sprechen"), "open" if mouth[f] else "closed")]
        s = wd / pose.get_width()
        cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_source_surface(pose); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()
        on_full = cov_full is not None and t < cover_end
        if cov_full is not None and t < cover_end + 0.2:
            z = 1.0 + 0.05 * min(1.0, t / cover_end)
            fade = 1.0 if t <= cover_end else 1.0 - (t - cover_end) / 0.2
            swap = max(0.0, min(1.0, (t - COVER_HOLD) / 0.15))
            cr.save(); cr.translate(W / 2, H / 2 - 100); cr.scale(z, z); cr.translate(-W / 2, -H / 2 + 100)
            cr.set_source_surface(cov_bg if swap >= 1 else cov_full); cr.paint_with_alpha(fade)
            if 0 < swap < 1: cr.set_source_surface(cov_bg); cr.paint_with_alpha(swap)
            cr.restore()
        ch = chunk_at(t)
        if on_full and t < COVER_HOLD: ch = None
        if ch:
            cr.select_font_face(FONT, 0, cairo.FONT_WEIGHT_BOLD); size = 88; cr.set_font_size(size)
            full = " ".join(w["w"].upper().rstrip(".,") for w in ch)
            while cr.text_extents(full)[4] > SUB_MAX_W and size > 52:  # Rand frei fuer Like-Leiste und Profilbild
                size -= 4; cr.set_font_size(size)
            cx = (W - cr.text_extents(full)[4]) / 2; sp = cr.text_extents(" ")[4]
            acc = hexc("#FFD21F") if on_full else RED if sents[si].get("warn") else CYAN
            for w in ch:
                word = w["w"].upper().rstrip(".,"); adv = cr.text_extents(word)[4]
                cr.move_to(cx, 1530); cr.text_path(word)
                cr.set_source_rgb(*DARK); cr.set_line_width(16); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
                cr.set_source_rgb(*(acc if w["s"] <= t < w["e"] + 0.05 else WHITE)); cr.fill()
                cx += adv + sp
        if stills:
            p = os.path.join(folder, f"still_{f / FPS:.1f}s.png"); frame.write_to_png(p); print(p); continue
        frame.flush(); ff.stdin.write(bytes(frame.get_data()))
    if ff:
        ff.stdin.close(); ff.wait()
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from lautheit import angleichen
        vor, nach = angleichen(out)
        print(out, f"{DUR:.1f}s", f"Ton {vor:.1f} -> {nach:.1f} LUFS")


if __name__ == "__main__":
    main()
