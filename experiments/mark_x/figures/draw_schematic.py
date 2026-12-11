# ruff: noqa  -- a drawing script: terse one-line drawing calls are kept on purpose
"""Draw the Gregory Mark X power-section schematic (SVG) in the deck's schematic style.

Usage: python draw_schematic.py <record json>   (writes mark_x_psu.svg, mark_x_slide.svg, coords.json)
"""
import json, sys

W, H = 960, 640
INK, SOFT, TEAL, HVRED, BLUE, RED = "#1b1b1b", "#555", "#1F7A6E", "#D23F31", "#2A5C8C", "#C2402A"
FONT = "Inter, Arial, sans-serif"
out = []

def line(*pts, w=1.4, c=INK, dash=None):
    d = " ".join(f"{'M' if i == 0 else 'L'} {x} {y}" for i, (x, y) in enumerate(pts))
    out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

def text(x, y, s, size=13, anchor="start", c=INK, weight=400, ls=None):
    out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}"' + (f' letter-spacing="{ls}"' if ls else "") + f">{s}</text>")

def dot(x, y):
    out.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{INK}"/>')

def ground(x, y):
    line((x, y - 14), (x, y))
    for i, half in enumerate((12, 8, 4)):
        line((x - half, y + i * 5), (x + half, y + i * 5))

def resistor_v(x, y0, y1, label=None, val=None):
    n, amp = 6, 8
    seg = (y1 - y0 - 16) / n
    pts = [(x, y0), (x, y0 + 8)]
    for i in range(n):
        pts.append((x + (amp if i % 2 == 0 else -amp), y0 + 8 + seg * (i + 0.5)))
    pts += [(x, y1 - 8), (x, y1)]
    line(*pts)
    if label:
        text(x + 18, (y0 + y1) / 2 - 3, label)
        text(x + 18, (y0 + y1) / 2 + 14, val)

def ecap_v(x, ytop, label, val):  # electrolytic, plates at ytop and ytop+10
    line((x - 16, ytop), (x + 16, ytop), w=2)
    out.append(f'<path d="M {x-16} {ytop+14} Q {x} {ytop+4} {x+16} {ytop+14}" fill="none" stroke="{INK}" stroke-width="2"/>')
    text(x - 24, ytop - 4, "+", size=14, anchor="middle")
    text(x + 24, ytop - 2, label)
    text(x + 24, ytop + 16, val)

def diode_h(x0, x1, y):  # anode left
    cx = (x0 + x1) / 2
    line((x0, y), (cx - 10, y)); line((cx + 10, y), (x1, y))
    out.append(f'<path d="M {cx-10} {y-10} L {cx-10} {y+10} L {cx+10} {y} Z" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    line((cx + 10, y - 10), (cx + 10, y + 10), w=1.6)

def coil_v(x, y0, y1, n=7, right=True):
    step = (y1 - y0) / n
    s = 1 if right else 0
    d = f"M {x} {y0} " + " ".join(f"A {step/2} {step/2} 0 0 {s} {x} {y0 + step*(i+1)}" for i in range(n))
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.4"/>')

def coil_h(x0, x1, y, n=8):
    step = (x1 - x0) / n
    d = f"M {x0} {y} " + " ".join(f"A {step/2} {step/2} 0 0 1 {x0 + step*(i+1)} {y}" for i in range(n))
    out.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.4"/>')

def pentode(x, y, r=34):
    out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    line((x - 13, y - 17), (x + 13, y - 17), w=2)            # plate
    line((x, y - 17), (x, y - r))                            # plate lead
    line((x - 16, y - 3), (x + 16, y - 3), dash="3 3")       # screen grid
    line((x - 16, y + 7), (x + 16, y + 7), dash="3 3")       # control grid
    out.append(f'<path d="M {x-13} {y+14} L {x-13} {y+18} L {x+13} {y+18}" fill="none" stroke="{INK}" stroke-width="1.6"/>')  # cathode
    line((x + 13, y + 18), (x + 13, y + 28))

def tp(x, y, name, hv, label_dy=-14):
    c = HVRED if hv else TEAL
    out.append(f'<circle cx="{x}" cy="{y}" r="7.5" fill="#fff" stroke="{c}" stroke-width="1.8"/><circle cx="{x}" cy="{y}" r="3" fill="{c}"/>')
    text(x, y + label_dy, name, size=13, anchor="middle", c=c, weight=600)

# ---- layout -------------------------------------------------------------
B1, B2 = 200, 330
text(40, 50, "Gregory Mark X – power section", size=22, weight=600)
tp(52, 86, "", False, 0); text(68, 91, "test point", size=12, c=SOFT)
tp(170, 86, "", True, 0); text(186, 91, "high-voltage test point (above 50 V DC)", size=12, c=SOFT)
text(40, 140, "RECTIFIER, FILTER CAN AND OUTPUT PAIR", size=13, c=SOFT, weight=600, ls="0.4")

# transformer secondary, CT to ground
coil_v(96, 232, 368, n=7, right=False)
line((96, 232), (96, B1), (150, B1))
line((96, 368), (96, 400), (150, 400))
line((96, 300), (56, 300), (56, 446)); ground(56, 460)
text(84, 262, "400–0–400 V", size=12, c=SOFT, anchor="end")
# EZ81: two diodes in one envelope
diode_h(150, 214, B1); diode_h(150, 214, 400)
out.append(f'<rect x="134" y="170" width="96" height="262" rx="40" fill="none" stroke="{INK}" stroke-width="1.2" stroke-dasharray="5 4"/>')
text(182, 160, "V5 · EZ81", anchor="middle", weight=600)
line((214, B1), (262, B1)); line((214, 400), (262, 400), (262, B1)); dot(262, B1)
# B+1 rail
line((262, B1), (700, B1))
tp(300, B1, "TP1", True)
dot(350, B1); line((350, B1), (350, 270)); ecap_v(350, 270, "C1", "50µ"); line((350, 284), (350, 446)); ground(350, 460)
text(560, B1 - 12, "B+1 ≈392 V", size=14, weight=600, anchor="middle")
# R1 down to B+2
dot(440, B1); resistor_v(440, B1 + 30, B2 - 30, "R1", "4.7k 5 W"); line((440, B1), (440, B1 + 30)); line((440, B2 - 30), (440, B2))
dot(440, B2)
line((440, B2), (870, B2))
tp(470, B2, "TP2", True)
dot(536, B2); line((536, B2), (536, 390)); ecap_v(536, 390, "C2", "30µ"); line((536, 404), (536, 446)); ground(536, 460)
text(600, B2 - 12, "B+2 ≈342 V", size=14, weight=600, anchor="middle")
# preamp lumped load
out.append(f'<rect x="870" y="{B2-34}" width="78" height="68" rx="2" fill="none" stroke="{SOFT}" stroke-width="1.2" stroke-dasharray="5 4"/>')
text(909, B2 - 14, "PREAMP", size=10, c=SOFT, weight=600, anchor="middle", ls="0.4")
text(909, B2 + 2, "V1, V2", size=12, c=SOFT, anchor="middle")
text(909, B2 + 18, "B+3 to B+6", size=11, c=SOFT, anchor="middle")
# output transformer primary, CT from B+1
V3X, V4X, VY = 650, 790, 450
dot(700, B1)
line((700, B1), (700, 236))
coil_h(V3X, V4X, 236, n=8)
line((V3X, 236), (V3X, VY - 34)); line((V4X, 236), (V4X, VY - 34))
text(720, 266, "output transformer", size=11, c=SOFT, anchor="middle")
# EL84s
pentode(V3X, VY); pentode(V4X, VY)
text(612, VY + 26, "V3", anchor="end", weight=600); text(612, VY + 42, "EL84", anchor="end")
text(828, VY + 26, "V4", weight=600); text(828, VY + 42, "EL84")
# screens to B+2
line((V3X - 16, VY - 3), (600, VY - 3), (600, B2)); dot(600, B2)
line((V4X + 16, VY - 3), (842, VY - 3), (842, B2)); dot(842, B2)
# cathodes to R2
CK = 520
line((V3X + 13, VY + 28), (V3X + 13, CK)); line((V4X + 13, VY + 28), (V4X + 13, CK))
line((V3X + 13, CK), (V4X + 13, CK)); dot(733, CK)
resistor_v(733, CK + 14, CK + 74, "R2", "160 Ω 5 W"); line((733, CK), (733, CK + 14))
line((733, CK + 74), (733, CK + 86)); ground(733, CK + 100)
tp(696, CK, "TP3", False, label_dy=22)
text(746, CK - 8, "≈11.9 V", size=13, weight=600)
# footnote
text(40, 618, "Transcribed from the Gregory Mark X schematic (Paul Marossy, 2005). Signal path not drawn. The model is not yet checked", size=11.5, c=SOFT)
text(40, 634, "against a real amplifier, so Differential treats every point in it as high voltage.", size=11.5, c=SOFT)

TPS = {"TP1": (300, B1), "TP2": (470, B2), "TP3": (696, CK), "C1": (350, 277)}

def svg(extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<title>Gregory Mark X power section - schematic</title><rect width="{W}" height="{H}" fill="#fff"/>'
            + "".join(out) + extra + "</svg>")

if __name__ == "__main__":
    plain = svg()
    open("mark_x_psu.svg", "w").write(plain)
    # slide version: culprit ring and numbered probes from the recorded run
    rec = json.load(open(sys.argv[1]))
    extra = []
    cx, cy = TPS["C1"]
    extra.append(f'<ellipse cx="{cx+14}" cy="{cy}" rx="54" ry="38" fill="{RED}" fill-opacity="0.12" stroke="{RED}" stroke-width="2.6"/>')
    seen = {}
    for i, s in enumerate(rec["steps"], 1):
        where = s["tp"] or s["ref"]
        x, y = TPS[where]
        k = seen.get(where, 0); seen[where] = k + 1
        if where == "C1":
            x, y = cx - 40, cy - 34
        elif k:  # a second reading at the same point sits beside the first, on the wire
            x = x + 26
        extra.append(f'<circle cx="{x}" cy="{y}" r="11.5" fill="{BLUE}" stroke="#fff" stroke-width="2.4"/>'
                     f'<text x="{x}" y="{y+4.6}" text-anchor="middle" font-family="{FONT}" font-weight="700" font-size="13" fill="#fff">{i}</text>')
    open("mark_x_slide.svg", "w").write(svg("".join(extra)))
    json.dump({"W": W, "H": H, "tps": {k: {"x": v[0], "y": v[1]} for k, v in TPS.items()}}, open("coords.json", "w"))
