"""Render carousel slides from a JSON post spec.

Usage: python3 render.py post.json outdir/ [feed|story]
  feed  (Standard): 1080x1350 für Instagram, Dateien <slug>_01.png …
  story: 1080x1920 für TikTok, Dateien <slug>_story_01.png …, mit Abstand für die TikTok-Bedienelemente
"""
import json, sys, html, pathlib
from playwright.sync_api import sync_playwright

W, H = 1080, 1350
HANDLE = "@stack.briefing"

THEMES = {
    "ki":       {"accent": "#a78bfa", "accent2": "#6d28d9", "label": "KI / AI"},
    "security": {"accent": "#f87171", "accent2": "#b91c1c", "label": "SECURITY"},
    "devops":   {"accent": "#22d3ee", "accent2": "#0e7490", "label": "DEVOPS / HOMELAB"},
    "vibe":     {"accent": "#34d399", "accent2": "#047857", "label": "VIBE CODING"},
}

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: %(W)dpx; height: %(H)dpx; }
body {
  font-family: 'Inter', sans-serif; color: #e5e7eb;
  background: #0b0f14;
  background-image:
    radial-gradient(circle at 85%% 8%%, %(a2)s55 0, transparent 45%%),
    linear-gradient(#ffffff08 1px, transparent 1px),
    linear-gradient(90deg, #ffffff08 1px, transparent 1px);
  background-size: auto, 54px 54px, 54px 54px;
  padding: 90px 84px 150px; position: relative; overflow: hidden; display: flex; flex-direction: column;
}
.top { display: flex; justify-content: space-between; align-items: center;
  font-family: 'DejaVu Sans Mono', monospace; font-size: 26px; color: #9ca3af; }
.tag { color: %(a)s; border: 2px solid %(a)s; padding: 8px 18px; border-radius: 6px;
  letter-spacing: 2px; font-weight: bold; }
.foot { position: absolute; left: 84px; right: 84px; bottom: 70px; display: flex;
  justify-content: space-between; font-family: 'DejaVu Sans Mono', monospace;
  font-size: 26px; color: #6b7280; }
.foot .swipe { color: %(a)s; }
.prompt { font-family: 'DejaVu Sans Mono', monospace; color: %(a)s; font-size: 30px; margin-bottom: 26px; }
main { flex: 1; min-height: 0; display: flex; flex-direction: column; justify-content: center; }
h1 { font-family: 'Inter Display', 'Inter'; font-weight: 800; font-size: 104px; line-height: 1.02;
  letter-spacing: -2px; color: #fff; }
h1 em { font-style: normal; color: %(a)s; }
h2 { font-family: 'Inter Display', 'Inter'; font-weight: 800; font-size: 76px; line-height: 1.06;
  letter-spacing: -1px; color: #fff; margin-bottom: 40px; }
h2 em { font-style: normal; color: %(a)s; }
.sub { font-size: 42px; line-height: 1.35; color: #cbd5e1; margin-top: 44px; max-width: 880px; }
.cover { }
.hero { font-family: 'Inter Display'; font-weight: 800; font-size: 300px; line-height: .9; color: %(a)s; letter-spacing: -10px; margin-bottom: 70px; }
.hero small { display:block; font-size: 44px; letter-spacing: 0; color: #9ca3af; font-family: 'DejaVu Sans Mono', monospace; font-weight: normal; margin-top: 18px; }
.pause { display:flex; gap: 46px; margin-bottom: 70px; } .pause i { width: 74px; height: 250px; background: %(a)s; border-radius: 14px; display:block; }
.num { font-family: 'DejaVu Sans Mono', monospace; font-size: 32px; color: %(a)s; margin: 0 0 22px; }
ul { list-style: none; }
li { font-size: 44px; line-height: 1.34; color: #d1d5db; padding-left: 52px; position: relative; margin-bottom: 34px; }
li::before { content: '›'; position: absolute; left: 0; top: -6px; color: %(a)s; font-weight: 800; font-size: 54px; }
li b { color: #fff; }
code, .code { font-family: 'DejaVu Sans Mono', monospace; }
li code { background: #ffffff14; padding: 2px 10px; border-radius: 6px; font-size: 36px; color: %(a)s; }
.term { margin-top: 18px; background: #05080c; border: 1px solid #ffffff22; border-radius: 14px; padding: 30px 34px;
  font-family: 'DejaVu Sans Mono', monospace; font-size: 30px; line-height: 1.5; color: #d1d5db; white-space: pre; }
.term .c { color: #6b7280; } .term .k { color: %(a)s; }
.big { font-family: 'Inter Display'; font-weight: 800; font-size: 210px; color: %(a)s; line-height: 1; letter-spacing: -6px; }
.biglabel { font-size: 44px; color: #fff; font-weight: 700; margin-top: 20px; max-width: 860px; line-height: 1.25; }
.outro { }
.src { position: absolute; left: 84px; right: 84px; bottom: 150px; font-size: 24px; color: #6b7280; line-height: 1.5; }
.src b { color: #9ca3af; }
"""


STORY_CSS = """
html, body { height: 1920px; }
/* TikTok legt oben Statusleiste und Suchfeld über das Bild, die Kategorie muss darunter sitzen */
body { padding: 400px 170px 430px 84px; }
.top { margin-bottom: 10px; }
.foot { bottom: 360px; right: 170px; }
.src { bottom: 430px; right: 170px; }
.term { font-size: 25px; padding: 28px 28px; }
"""


def slide_html(post, slide, idx, total, story=False):
    t = THEMES[post["theme"]]
    css = CSS % {"W": W, "H": H, "a": t["accent"], "a2": t["accent2"]}
    if story:
        css += STORY_CSS
    kind = slide["type"]
    body = ""
    if kind == "cover":
        hero = ""
        if slide.get('hero') == 'pause': hero = "<div class=pause><i></i><i></i></div>"
        elif slide.get('hero'): hero = f"<div class=hero>{slide['hero']}<small>{slide.get('hero_label','')}</small></div>"
        body = f"""<div class=cover>{hero}{'' if hero else '<div class=prompt>'+slide.get('prompt','$ news --today')+'</div>'}
        <h1>{slide['title']}</h1><div class=sub>{slide.get('sub','')}</div></div>"""
    elif kind == "points":
        items = "".join(f"<li>{p}</li>" for p in slide["points"])
        term = f"<div class=term>{slide['term']}</div>" if slide.get("term") else ""
        body = f"""<div class=num>{slide.get('kicker', f'{idx:02d} / {total:02d}')}</div>
        <h2>{slide['title']}</h2><ul>{items}</ul>{term}"""
    elif kind == "stat":
        body = f"""<div class=big>{slide['value']}</div><div class=biglabel>{slide['label']}</div>
        <div class=sub>{slide.get('sub','')}</div>"""
    elif kind == "outro":
        srcs = "<br>".join(html.escape(s) for s in post.get("sources", []))
        src_block = f"<div class=src><b>Quellen</b><br>{srcs}</div>" if srcs else ""
        body = f"""<div class=outro><div class=prompt>$ follow {HANDLE}</div>
        <h1>{slide['title']}</h1><div class=sub>{slide.get('sub','')}</div></div>{src_block}"""
    swipe = "swipe →" if idx < total else "save ✦ share"
    return f"""<!DOCTYPE html><html><head><meta charset=utf-8><style>{css}</style></head><body>
    <div class=top><span class=tag>{t['label']}</span><span></span></div>
    <main>{body}</main>
    <div class=foot><span>{HANDLE}</span><span>{idx}/{total}</span><span class=swipe>{swipe}</span></div>
    </body></html>"""


def render(spec_path, outdir, fmt="feed"):
    story = fmt == "story"
    h = 1920 if story else H
    post = json.loads(pathlib.Path(spec_path).read_text())
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    slides = post["slides"]
    if post.get("layout", "dunkel") != "dunkel":
        if not story: sys.exit("Die neuen Layouts gibt es nur im Format story")
        import layouts
        return layouts.render(post, out)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": W, "height": h})
        for i, s in enumerate(slides, 1):
            pg.set_content(slide_html(post, s, i, len(slides), story))
            pg.wait_for_timeout(150)
            # Lange Slides verkleinern, bis sie in den freien Bereich passen
            pg.evaluate("""() => {
              const m = document.querySelector('main');
              const room = m.getBoundingClientRect().height;
              let z = 1;
              const h = () => [...m.children].reduce((s, k) => s + k.getBoundingClientRect().height, 0);
              while (h() + 60 > room && z > 0.7) { z -= 0.03; [...m.children].forEach(k => k.style.zoom = z); }
            }""")
            pg.screenshot(path=str(out / f"{post['slug']}_{'story_' if story else ''}{i:02d}.png"))
        b.close()
    print(f"{len(slides)} slides -> {out}")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "feed")
