"""Stilcheck: keine Gedankenstriche, Doppelpunkte oder Semikolons im sichtbaren Text, höchstens 5 Hashtags.

Usage: python3 tools/stilcheck.py posts/<ordner>   -> Exit 1 bei Treffern
Code in <code>…</code>, term-Blöcke und prompt-Zeilen sind ausgenommen.
"""
import json, re, sys, pathlib

BAD = re.compile(r"[–—:;]")

def clean(s):
    s = re.sub(r"<code>.*?</code>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"&[a-z]+;", " ", s)

def texte(v):
    """Alle sichtbaren Texte aus verschachtelten Listen und Zeichnungen."""
    if isinstance(v, str): yield v
    elif isinstance(v, dict):
        if "text" in v: yield v["text"]
    elif isinstance(v, list):
        for x in v: yield from texte(x)

def main(folder):
    d = pathlib.Path(folder); hits = []
    spec = json.loads((d / "spec.json").read_text())
    for i, sl in enumerate(spec["slides"], 1):
        for k, v in sl.items():
            if k in ("term", "prompt", "type", "hero", "chip"):
                continue
            if k == "schritte": v = [x[0] for x in v]
            for x in texte(v):
                if BAD.search(clean(x)):
                    hits.append(f"Slide {i} {k}: {x}")
    for x in spec.get("sources", []):
        if BAD.search(x): hits.append(f"sources: {x}")
    cap = d / "caption.md"
    if cap.exists():
        for n, line in enumerate(cap.read_text().splitlines(), 1):
            if BAD.search(line): hits.append(f"caption.md Zeile {n}: {line}")
        tags = re.findall(r"(?<!\w)#\w+", cap.read_text())
        if len(tags) > 5: hits.append(f"caption.md hat {len(tags)} Hashtags, erlaubt sind höchstens 5")
    for h in hits: print(h)
    print("OK" if not hits else f"{len(hits)} Treffer")
    sys.exit(1 if hits else 0)

if __name__ == "__main__":
    main(sys.argv[1])
