import subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "poses"), exist_ok=True)

BLUE = "#38BDF8"; CYAN = "#22D3EE"; RED = "#F87171"; AMBER = "#FBBF24"; GREEN = "#4ADE80"

def arm(d):
    return f'<path d="{d}" stroke="{BLUE}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'

def body(leds, ant=AMBER):
    return f'''
<line x1="100" y1="60" x2="100" y2="36" stroke="{BLUE}" stroke-width="3"/><circle cx="100" cy="31" r="7" fill="{ant}"/>
<rect x="75" y="192" width="13" height="28" rx="5" fill="{BLUE}"/><rect x="112" y="192" width="13" height="28" rx="5" fill="{BLUE}"/>
<rect x="58" y="60" width="84" height="136" rx="12" fill="#1F2A44" stroke="{BLUE}" stroke-width="3"/>
<rect x="70" y="74" width="60" height="44" rx="7" fill="#050A14"/>
<rect x="70" y="130" width="60" height="10" rx="3" fill="#050A14"/><rect x="70" y="148" width="60" height="10" rx="3" fill="#050A14"/><rect x="70" y="166" width="60" height="10" rx="3" fill="#050A14"/>
<circle cx="122" cy="135" r="3" fill="{leds[0]}"/><circle cx="122" cy="153" r="3" fill="{leds[1]}"/><circle cx="122" cy="171" r="3" fill="{leds[2]}"/>'''

L_ARM_DOWN = "M58 115 Q38 130 42 158"
R_ARM_DOWN = "M142 115 Q162 130 158 158"

poses = {
 "neutral": dict(arms=[L_ARM_DOWN, R_ARM_DOWN], leds=[GREEN, AMBER, GREEN],
   eyes=f'<rect x="83" y="87" width="9" height="14" rx="2" fill="{CYAN}"/><rect x="108" y="87" width="9" height="14" rx="2" fill="{CYAN}"/>',
   closed=f'<path d="M89 107 Q100 114 111 107" stroke="{CYAN}" stroke-width="3" fill="none" stroke-linecap="round"/>',
   open=f'<ellipse cx="100" cy="109" rx="8" ry="5.5" fill="{CYAN}"/>', extra=""),
 "sprechen": dict(arms=[L_ARM_DOWN, "M142 115 Q166 98 168 72"], leds=[GREEN, GREEN, AMBER],
   eyes=f'<rect x="83" y="85" width="9" height="14" rx="2" fill="{CYAN}"/><rect x="108" y="85" width="9" height="14" rx="2" fill="{CYAN}"/>',
   closed=f'<path d="M89 107 Q100 114 111 107" stroke="{CYAN}" stroke-width="3" fill="none" stroke-linecap="round"/>',
   open=f'<ellipse cx="100" cy="108" rx="8" ry="5.5" fill="{CYAN}"/>', extra=""),
 "staunen": dict(arms=["M58 112 Q36 96 38 70", "M142 112 Q164 96 162 70"], leds=[AMBER, AMBER, AMBER],
   eyes=f'<rect x="81" y="82" width="12" height="19" rx="3" fill="{CYAN}"/><rect x="107" y="82" width="12" height="19" rx="3" fill="{CYAN}"/>',
   closed=f'<circle cx="100" cy="109" r="3.5" fill="{CYAN}"/>',
   open=f'<ellipse cx="100" cy="109" rx="6" ry="6.5" fill="{CYAN}"/>',
   extra=f'<path d="M86 22 L80 14 M100 18 V8 M114 22 L120 14" stroke="{AMBER}" stroke-width="3" stroke-linecap="round"/>'),
 "warnen": dict(arms=[L_ARM_DOWN, "M142 112 Q158 100 156 80"], leds=[RED, RED, RED], ant=RED,
   eyes=f'<path d="M81 88 L93 92 V100 H81 Z" fill="{RED}"/><path d="M119 88 L107 92 V100 H119 Z" fill="{RED}"/>',
   closed=f'<path d="M90 110 H110" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>',
   open=f'<rect x="91" y="105" width="18" height="9" rx="3" fill="{RED}"/>',
   extra=f'<path d="M162 22 L188 68 H136 Z" fill="{RED}"/><text x="162" y="62" text-anchor="middle" font-family="Space Grotesk Light" font-weight="700" font-size="28" fill="#050A14">!</text>'),
 "zeigen": dict(arms=["M58 108 L18 74", R_ARM_DOWN], leds=[GREEN, AMBER, GREEN],
   eyes=f'<rect x="77" y="84" width="9" height="14" rx="2" fill="{CYAN}"/><rect x="102" y="84" width="9" height="14" rx="2" fill="{CYAN}"/>',
   closed=f'<path d="M85 106 Q96 113 107 106" stroke="{CYAN}" stroke-width="3" fill="none" stroke-linecap="round"/>',
   open=f'<ellipse cx="96" cy="108" rx="8" ry="5.5" fill="{CYAN}"/>',
   extra=f'<circle cx="16" cy="72" r="6" fill="{BLUE}"/>'),
 "denken": dict(arms=[L_ARM_DOWN, "M142 150 Q160 140 150 122 L134 120"], leds=[GREEN, GREEN, GREEN],
   eyes=f'<rect x="85" y="90" width="9" height="6" rx="2" fill="{CYAN}"/><rect x="110" y="88" width="9" height="6" rx="2" fill="{CYAN}"/>',
   closed=f'<path d="M92 108 Q100 106 110 110" stroke="{CYAN}" stroke-width="3" fill="none" stroke-linecap="round"/>',
   open=f'<ellipse cx="101" cy="109" rx="6" ry="4.5" fill="{CYAN}"/>',
   extra='<circle cx="150" cy="52" r="4" fill="#334155"/><circle cx="160" cy="38" r="6" fill="#334155"/><circle cx="176" cy="20" r="15" fill="#334155"/>'
         '<text x="176" y="27" text-anchor="middle" font-family="Space Grotesk Light" font-weight="700" font-size="20" fill="#7DD3FC">?</text>'),
}

for name, p in poses.items():
    for state in ("closed", "open"):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 240" width="200" height="240">'
               f'<ellipse cx="100" cy="226" rx="50" ry="7" fill="#000" opacity="0.45"/>'
               f'{p["extra"]}{arm(p["arms"][0])}{arm(p["arms"][1])}'
               f'{body(p["leds"], p.get("ant", AMBER))}{p["eyes"]}{p[state]}</svg>')
        fn = os.path.join(HERE, "poses", f"{name}_{state}")
        open(fn + ".svg", "w").write(svg)
        subprocess.run(["rsvg-convert", "-w", "720", "-h", "864", fn + ".svg", "-o", fn + ".png"], check=True)
print("ok")
