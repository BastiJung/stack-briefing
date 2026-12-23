"""Startbild (Vollbild-Cover) für ein Reel rendern und prüfen.

Usage: python3 tools/stacky/cover.py reels/<ordner>
Liest reels/<ordner>/cover.html (nur das Innere, ein <div class="c"> mit 1080x1920) und schreibt
  cover.png     ganzes Startbild, auch Vorschaubild in Buffer
  cover_bg.png  gleiches Motiv ohne Elemente mit data-low, dort laufen später die Untertitel
Exit 1, wenn Text über den Rand läuft, außerhalb der sicheren Zone liegt oder verbotene Zeichen enthält.
Benötigt: pip install --break-system-packages playwright (Chrome unter /usr/bin/google-chrome oder Playwright-Chromium).
"""
import pathlib, re, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
CSS = """
@font-face{font-family:Anton;src:url(%(f)s/anton-latin-400-normal.woff2)}
@font-face{font-family:'JetBrains Mono';font-weight:700;src:url(%(f)s/jetbrains-mono-latin-700-normal.ttf)}
*{box-sizing:border-box}body{margin:0}
.c{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Anton;text-transform:uppercase}
.c h1,.c .low{position:absolute;left:76px;margin:0;font-weight:400;line-height:1.1;white-space:nowrap}
.c h1{top:280px}.c .low{top:1430px}
.c>svg{position:absolute;left:0;overflow:visible}
.c .brand{position:absolute;left:80px;top:1700px;font:700 34px 'JetBrains Mono';text-transform:none}
.c .brand.r{left:auto;right:80px}
"""
# Textkästen: rechter Rand höchstens 1040, Zeilenkasten von 210 bis 1760 (Profilraster schneidet auf 3 zu 4 zu)
CHECK = """()=>[...document.querySelectorAll('.c h1,.c .low')].flatMap(e=>{const g=document.createRange();g.selectNodeContents(e);
const b=g.getBoundingClientRect(),t=e.innerText.replace(/\\n/g,' '),o=[];
if(b.right>1040)o.push(`"${t}" ist zu breit (${Math.round(b.right)} statt höchstens 1040), font-size verkleinern`);
if(b.top<210||b.bottom>1760)o.push(`"${t}" liegt außerhalb der sicheren Zone (${Math.round(b.top)} bis ${Math.round(b.bottom)})`);return o})"""


def main(folder):
    d = pathlib.Path(folder).resolve(); src = (d / "cover.html").read_text()
    exe = "/usr/bin/google-chrome"
    with sync_playwright() as p:
        b = p.chromium.launch(**({"executable_path": exe} if pathlib.Path(exe).exists() else {}))
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        tmp = d / ".cover_tmp.html"
        tmp.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS % {'f': (HERE / 'fonts').as_uri()}}</style>{src}")
        try:
            pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
            hits = pg.evaluate(CHECK)
            text = pg.evaluate("[...document.querySelectorAll('.c h1,.c .low')].map(e=>e.innerText).join(' ')")
            if re.search(r"[–—:;]", text): hits.append("Gedankenstrich, Doppelpunkt oder Semikolon im Text")
            if len(text.split()) > 6: hits.append(f"{len(text.split())} Wörter, erlaubt sind höchstens 6")
            pg.screenshot(path=str(d / "cover.png"))
            pg.evaluate("document.querySelectorAll('[data-low]').forEach(e=>e.style.visibility='hidden')")
            pg.screenshot(path=str(d / "cover_bg.png"))
        finally:
            tmp.unlink(); b.close()
    for h in hits: print(h)
    print("OK" if not hits else f"{len(hits)} Treffer"); sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main(sys.argv[1])
