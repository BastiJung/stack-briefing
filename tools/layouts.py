"""Zusätzliche Karussell-Layouts für TikTok (1080x1920).

Rendern läuft wie gewohnt über render.py, das bei "layout" in spec.json hierher verweist.
  python3 tools/render.py posts/<ordner>/spec.json posts/<ordner>/ story
Nächstes Layout der Rotation ausgeben
  python3 tools/layouts.py --naechstes
Aufbau der spec.json steht in vorlagen/README.md. Exit 1, wenn eine Folie zu voll ist.
"""
import base64, html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HANDLE = "@stack.briefing"
LAYOUTS = ("kassenbon", "linienplan", "handbuch")
INK = {"kassenbon": "#1d1d1b", "linienplan": "#14213d", "handbuch": "#26324a"}


def b64(p):
    return base64.b64encode((ROOT / p).read_bytes()).decode()


def zacken():
    n = 40
    oben = [f"{k*100/n:.2f}% {'0' if k % 2 else '22px'}" for k in range(n + 1)]
    unten = [f"{k*100/n:.2f}% {'100%' if k % 2 else 'calc(100% - 22px)'}" for k in range(n, -1, -1)]
    return ",".join(oben + unten)


def css(layout):
    base = "".join(
        f"@font-face{{font-family:JB;font-weight:{w};src:url(data:font/ttf;base64,{b64(f'tools/stacky/fonts/jetbrains-mono-latin-{w}-normal.ttf')})}}"
        for w in (500, 700)) + """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Inter;font-size:42px;line-height:1.38}
h1,h2{font-family:'Inter Display','Inter';font-weight:800;letter-spacing:-2px;line-height:1.03;text-wrap:balance}
h1{font-size:112px} h2{font-size:80px}
.flow{position:absolute;left:84px;width:826px;top:400px}
.flow>*+*{margin-top:28px}
.foot{position:absolute;left:84px;width:826px;top:1500px;display:flex;justify-content:space-between;font-family:JB;font-size:27px;font-weight:700}
.term{font-family:JB;font-size:34px;line-height:1.5;white-space:pre;width:100%}
.term .c{opacity:.62}
code{font-family:JB;font-size:.88em}
ul{list-style:none} li{padding-left:44px;position:relative} li+li{margin-top:18px}
li::before{content:'';position:absolute;left:0;top:.48em;width:18px;height:18px;background:currentColor}
.end{position:absolute;left:84px;width:826px;top:1180px;display:flex;gap:36px;align-items:center}
.end img{width:240px;flex:none} .src{font-size:27px;line-height:1.4}
.note{font-size:36px}
svg{display:block}
"""
    if layout == "kassenbon":
        base += """
body{background:#ff6b4a;color:#1d1d1b}
.bon{position:absolute;left:84px;width:826px;top:350px;height:1120px;background:#fffdf7;clip-path:polygon(%s)}
.flow{left:144px;width:706px;top:424px;font-family:JB;font-size:36px;line-height:1.5}
h1{font-size:98px} h2{font-size:74px} .flow>*+*{margin-top:0}
.w{display:flex;justify-content:space-between;gap:24px} .w span:last-child{white-space:nowrap}
.l{border-top:4px dashed #1d1d1b;margin:32px 0!important}
.t{font-weight:700;font-size:54px} .note{font-size:29px;color:#5d5a52;margin-top:26px!important}
.term{font-size:30px} .src{color:#5d5a52}
.end{left:144px;width:706px;top:1150px} .end img{width:215px}
""" % zacken()
    elif layout == "linienplan":
        base += """
body{background:#ffd23f;color:#14213d}
.line{position:absolute;left:0;top:0}
.chip{font-family:JB;font-size:38px;background:#14213d;color:#fff;display:inline-block;padding:14px 24px;max-width:100%}
.unten{position:absolute;left:84px;width:826px;top:1300px}
.lab{position:absolute;font-weight:700;font-size:48px}
.halt{position:absolute;left:200px;width:710px} .halt b{display:block} .halt .term{font-size:32px}
"""
    else:
        base += """
body{background:#efe6d0;color:#26324a;font-family:'Liberation Serif';font-size:46px;line-height:1.32}
h1{font-size:118px}
.kopf{position:absolute;left:84px;width:826px;top:395px;display:flex;justify-content:space-between;border-bottom:4px solid;padding-bottom:12px;font-size:32px}
.flow{top:490px}
.fig{position:absolute;left:84px;top:1000px} .fig text{font-family:'Liberation Serif';font-size:34px;fill:#26324a;text-anchor:middle}
.cap{position:absolute;left:84px;width:826px;top:1424px;font-style:italic;font-size:36px}
"""
    return base


def common(s):
    """Text, Punkte und Code, in allen Layouts gleich."""
    out = ""
    if s.get("text"): out += f"<p>{s['text']}</p>"
    if s.get("points"): out += "<ul>" + "".join(f"<li>{p}</li>" for p in s["points"]) + "</ul>"
    if s.get("term"): out += f"<div class=term>{s['term']}</div>"
    return out


def title(s):
    t = "h1" if s["type"] in ("cover", "outro") else "h2"
    return f"<{t}>{s['title']}</{t}>"


def stacky(post, s):
    src = "<br>".join(html.escape(x) for x in post.get("sources", []))
    pose = s.get("pose", "zeigen")
    return (f"<div class=end><img src='data:image/png;base64,{b64(f'tools/stacky/poses/{pose}_open.png')}'>"
            f"<div class=src>{'Quellen<br>' + src if src else ''}</div></div>")


def kassenbon(post, s, i, n):
    row = lambda r, k="": f"<div class='w {k}'><span>{r[0]}</span><span>{r[1]}</span></div>"
    b = title(s) + "<div class=l></div>"
    if s.get("rows"): b += "".join(row(r) for r in s["rows"])
    if s.get("total"): b += "<div class=l></div>" + row(s["total"], "t")
    rest = common(s)
    if rest: b += ("<div class=l></div>" if s.get("rows") or s.get("total") else "") + rest
    if s.get("note"): b += f"<div class=note>{s['note']}</div>"
    outro = s["type"] == "outro"
    return "<div class=bon></div>" + f"<div class=flow data-max={1130 if outro else 1430}>{b}</div>" + (stacky(post, s) if outro else "")


def linienplan(post, s, i, n):
    ink = INK["linienplan"]
    lvl = lambda k: 1170 if k % 2 else 1090
    dot = lambda x, y: f"<circle cx={x} cy={y} r=46 fill='#fff' stroke='{ink}' stroke-width=16 />"
    path = lambda d: f"<path d='{d}' fill=none stroke='{ink}' stroke-width=44 stroke-linejoin=round />"
    svg = lambda x: f"<svg class=line width=1080 height=1920>{x}</svg>"
    flow = lambda m: f"<div class=flow data-max={m}>{title(s)}{common(s)}" + (f"<div class=chip>{s['chip']}</div>" if s.get("chip") else "") + "</div>"
    if s["type"] == "cover":
        y = lvl(1)
        return svg(path(f"M130 1360V{y+130}L260 {y}H1080") + dot(130, 1360)) + flow(1070) + f"<div class=lab style='left:205px;top:1328px'>{s.get('start', 'Start')}</div>"
    if s["type"] == "outro":
        st = s.get("schritte", [])[:3]
        ys = [720 + 160 * k for k in range(len(st))]
        g = (path(f"M130 {ys[0]}V{ys[-1]}") if len(st) > 1 else "") + "".join(dot(130, y) for y in ys)
        h = "".join(f"<div class=halt style='top:{y-50}px'><b>{a}</b><div class=term>{b}</div></div>" for y, (a, b) in zip(ys, st))
        return svg(g) + flow(655 if st else 1150) + h + stacky(post, s)
    a, e = lvl(i - 1), lvl(i)
    ende = s.get("ende", i == n - 1)
    x = 700 if ende else (330 if i % 2 == 0 else 540)
    d = f"M0 {a}H{x}" if ende else f"M0 {a}H{x+320}L{x+320+abs(e-a)} {e}H1080"
    return svg(path(d) + dot(x, a)) + flow(1020) + (f"<div class='unten note' data-max=1480>{s['note']}</div>" if s.get("note") else "")


def figur(teile):
    """Zeichnung aus Bausteinen. Fläche 826 breit, 400 hoch."""
    g = t = ""
    for f in teile:
        x, y, w, h = (f.get(k, 0) for k in "xywh")
        dash = " stroke-dasharray='14 12'" if f.get("gestrichelt") else ""
        form = f["form"]
        if form == "kiste":
            d = f.get("tiefe", 50); v = round(d * .6)
            g += f"<path d='M{x} {y}h{w}v{h}h{-w}zM{x} {y}l{d} {-v}h{w}l{-d} {v}M{x+w+d} {y-v}v{h}l{-d} {v}'{dash}/>"
        elif form == "zylinder":
            g += f"<path d='M{x} {y}v{h}a{w/2} 26 0 0 0 {w} 0v{-h}'{dash}/><ellipse cx={x+w/2} cy={y} rx={w/2} ry=26 />"
        elif form == "ordner":
            g += f"<path d='M{x} {y}h{w*.35}l30 35h{w*.65-30}v{h-35}h{-w}z'{dash}/>"
        elif form == "blatt":
            g += f"<path d='M{x} {y}h{w}v{h}h{-w}z' fill='#efe6d0'{dash}/>"
        elif form == "kreuz":
            g += f"<path d='M{x} {y}l{w} {h}M{x+w} {y}l{-w} {h}'/>"
        elif form == "pfeil":
            g += f"<path d='M{x} {y}H{x+w}M{x+w-24} {y-20}L{x+w} {y}L{x+w-24} {y+20}'/>"
        elif form != "text":
            raise SystemExit(f"Unbekannte Form {form}")
        if f.get("text"):
            t += f"<text x={x+w/2} y={f.get('text_y', y+h/2+12)}>{html.escape(f['text'])}</text>"
    return f"<svg class=fig width=826 height=400><g fill=none stroke='#26324a' stroke-width=5>{g}</g>{t}</svg>"


def handbuch(post, s, i, n):
    outro, fig = s["type"] == "outro", s.get("figur")
    b = f"<div class=kopf><span>{s.get('kapitel', '')}</span><span>Seite {post.get('seite', 37) + i - 1}</span></div>"
    b += f"<div class=flow data-max={1150 if outro else 985 if fig else 1470}>{title(s)}{common(s)}</div>"
    if fig: b += figur(fig)
    if s.get("bildtext"): b += f"<div class=cap data-max=1490>{s['bildtext']}</div>"
    return b + (stacky(post, s) if outro else "")


FIT = """async () => {
  await document.fonts.ready;
  const err = [];
  for (const f of document.querySelectorAll('[data-max]')) {
    let z = 1; const max = +f.dataset.max;
    const w = f.offsetWidth;
    while (f.getBoundingClientRect().bottom > max && z > 0.8) {
      z -= 0.02; f.style.transformOrigin = '0 0'; f.style.transform = `scale(${z})`; f.style.width = w / z + 'px';
    }
    if (f.getBoundingClientRect().bottom > max + 1) err.push('Text zu lang');
  }
  for (const t of document.querySelectorAll('.term, .chip')) {
    let s = parseFloat(getComputedStyle(t).fontSize);
    while (t.scrollWidth > t.clientWidth + 1 && s > 25) t.style.fontSize = --s + 'px';
    if (t.scrollWidth > t.clientWidth + 1) err.push('Codezeile zu breit');
  }
  for (const h of document.querySelectorAll('h1,h2,p,li,.w')) if (h.scrollWidth > h.clientWidth + 1) err.push('Wort oder Zeile zu breit');
  const e = document.querySelector('.end');
  if (e && e.getBoundingClientRect().bottom > 1490) err.push('Quellen zu lang');
  return err;
}"""


def render(post, out):
    from playwright.sync_api import sync_playwright
    layout = post["layout"]
    bau = {"kassenbon": kassenbon, "linienplan": linienplan, "handbuch": handbuch}[layout]
    style, slides, fehler = css(layout), post["slides"], 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for i, s in enumerate(slides, 1):
            foot = f"<div class=foot><span>{HANDLE}</span><span>{i}/{len(slides)}</span></div>"
            pg.set_content(f"<!DOCTYPE html><html lang=de><meta charset=utf-8><style>{style}</style><body>{bau(post, s, i, len(slides))}{foot}</body></html>")
            for e in pg.evaluate(FIT):
                print(f"FEHLER Folie {i}: {e}"); fehler += 1
            pg.wait_for_timeout(120)
            pg.screenshot(path=str(out / f"{post['slug']}_story_{i:02d}.png"))
        b.close()
    print(f"{len(slides)} slides -> {out}" if not fehler else f"{fehler} Fehler, Text kürzen")
    if fehler: sys.exit(1)


def naechstes(posts=ROOT / "posts"):
    """Kassenbon, Linienplan, Handbuch, Kassenbon, Linienplan, dunkel und von vorn."""
    folge = [l for f in sorted(posts.glob("*/spec.json")) if (l := json.loads(f.read_text()).get("layout"))]
    if not folge or folge[-1] in ("handbuch", "dunkel"): return "kassenbon"
    if folge[-1] == "kassenbon": return "linienplan"
    dritte = [l for l in folge if l in ("handbuch", "dunkel")]
    return "dunkel" if dritte and dritte[-1] == "handbuch" else "handbuch"


if __name__ == "__main__":
    if sys.argv[1:] == ["--naechstes"]: print(naechstes())
    else: print(__doc__)
