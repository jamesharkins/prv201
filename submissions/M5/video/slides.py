"""Render every slide state of the M5 video to a 1920x1080 PNG.

Each state is one HTML page; a state shows the first `n` build items of its slide.
Usage: python3 slides.py OUT_DIR SCHEMATIC_PNG
"""
import html
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
SCHEM = Path(sys.argv[2]).resolve().as_uri()
OUT.mkdir(parents=True, exist_ok=True)

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;overflow:hidden}
body{background:#F5F3EE;color:#0F1A22;font-family:'Inter',Arial,sans-serif;font-size:34px;line-height:1.3;
  -webkit-font-smoothing:antialiased}
.pad{position:absolute;inset:0;padding:96px 128px 110px;display:flex;flex-direction:column}
.foot{position:absolute;left:128px;right:128px;bottom:48px;display:flex;justify-content:space-between;
  font-size:22px;color:#6A747C;letter-spacing:.02em}
.eyebrow{font-size:24px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:#C2402A}
h1{font-family:'Inter Display','Inter',Arial,sans-serif;font-weight:700;font-size:132px;letter-spacing:-.03em;line-height:1}
h2{font-family:'Inter Display','Inter',Arial,sans-serif;font-weight:650;font-size:68px;letter-spacing:-.02em;line-height:1.08;margin-top:18px}
.lede{font-size:40px;color:#3E4850;line-height:1.3}
.soft{color:#4A5560}
.mono{font-family:'DejaVu Sans Mono',monospace}
.off{visibility:hidden}
.dim{opacity:.22}
.card{background:#FBFAF7;border:2px solid #D8D3C8;border-radius:18px;padding:30px 36px}
.card.hot{border-color:#C2402A;box-shadow:0 0 0 4px rgba(194,64,42,.12)}
.card.blue{border-color:#2468C8;box-shadow:0 0 0 4px rgba(36,104,200,.12)}
.k{font-family:'Inter Display','Inter',Arial,sans-serif;font-weight:700;font-size:112px;letter-spacing:-.03em;line-height:1}
.k.red{color:#C2402A}.k.blue{color:#2468C8}
.row{display:flex;gap:36px}
.tag{display:inline-block;font-size:22px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;
  padding:6px 14px;border-radius:999px;border:2px solid #0F1A22}
.tag.red{border-color:#C2402A;color:#C2402A}.tag.blue{border-color:#2468C8;color:#2468C8}
.arrow{font-size:44px;color:#8A939A;align-self:center}
.dark{background:#0F1A22;color:#F2EFE8}
.dark .lede{color:#B7C4CC}.dark .foot{color:#8E9AA3}
.dark .eyebrow{color:#F0644A}
"""


def page(body: str, cls: str = "", foot: str = "") -> str:
    f = (f'<div class="foot"><span>Differential · PRV 201 · M5</span><span>{html.escape(foot)}</span></div>'
         if foot else "")
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body class="{cls}">{body}{f}</body></html>')


def vis(i: int, n: int, hot: bool = False, cls: str = " hot") -> str:
    """class for build item i when n items are shown; the newest is 'hot' if asked."""
    if i >= n:
        return " off"
    return cls if hot and i == n - 1 else ""


S: dict[str, str] = {}

# ---------------------------------------------------------------- title and section cards
S["title"] = page(f"""
<img src="{SCHEM}" style="position:absolute;right:-220px;top:120px;width:1700px;opacity:.34;filter:invert(1) grayscale(1) contrast(1.4);mix-blend-mode:screen">
<div class="pad" style="justify-content:center;gap:30px">
<p class="eyebrow">PRV 201 · Frontiers of Technology: AI · M5 capstone · Track A: Build</p>
<h1>Differential</h1>
<p class="lede" style="width:1250px">Simulation-grounded AI diagnosis for analog audio electronics</p>
<p class="soft" style="font-size:30px;margin-top:26px">James Harkins · December 2026</p>
</div>""", "dark")

SECTIONS = [("1", "The problem"), ("2", "How it is built"), ("3", "Demo"), ("4", "Results"),
            ("5", "What changed along the way"), ("6", "Hard questions"), ("7", "Who it is for")]
for num, name in SECTIONS:
    S[f"sec{num}"] = page(f"""
<div class="pad" style="justify-content:center">
<div style="display:flex;align-items:baseline;gap:48px">
<span style="font-family:'Inter Display','Inter';font-weight:700;font-size:300px;line-height:.9;color:#F0644A;letter-spacing:-.04em">{num}</span>
<span style="font-family:'Inter Display','Inter';font-weight:650;font-size:104px;letter-spacing:-.025em;line-height:1.02">{html.escape(name)}</span>
</div></div>""", "dark")

# ---------------------------------------------------------------- 1 the problem
ROWS1 = [
    ("Who", "A small pool of bench technicians keeps studio gear running",
     "Consoles, tube preamps and outboard units in every recording studio"),
    ("The hard part", "Diagnosis: which one of dozens of parts has failed?",
     "Most of a repair is not the soldering"),
    ("Ask a chatbot", "“Replace all the capacitors.”", "Folklore, not a reading of this circuit"),
]
for n in range(1, 4):
    rows = "".join(f"""
<div class="card{vis(i, n, True)}" style="display:flex;gap:40px;align-items:center;padding:34px 44px">
<span class="tag{' red' if i == 2 else ''}" style="flex:none;width:300px;text-align:center">{html.escape(t)}</span>
<div><p style="font-size:46px;font-weight:600;line-height:1.15">{html.escape(a)}</p>
<p class="soft" style="font-size:30px;margin-top:8px">{html.escape(b)}</p></div></div>""" for i, (t, a, b) in enumerate(ROWS1))
    S[f"s1a{n}"] = page(f"""<div class="pad"><p class="eyebrow">The problem</p>
<h2>Most of a repair is the diagnosis</h2>
<div style="display:flex;flex-direction:column;gap:26px;margin-top:60px">{rows}</div></div>""", foot="1 · The problem")

S["s1b"] = page(f"""<div class="pad"><p class="eyebrow">What I built</p>
<h2>Differential: an AI bench assistant</h2>
<div class="row" style="margin-top:54px;gap:56px;flex:1;min-height:0">
<div style="width:700px;display:flex;flex-direction:column;gap:26px">
<div class="card"><p style="font-size:40px;font-weight:600">Which point to measure next</p></div>
<div class="card"><p style="font-size:40px;font-weight:600">Which part has failed</p></div>
<div class="card blue"><p style="font-size:40px;font-weight:600">Every step grounded in a simulation of the actual circuit</p></div>
</div>
<div class="card" style="flex:1;background:#fff;display:flex;align-items:center;justify-content:center;padding:18px;overflow:hidden">
<img src="{SCHEM}" style="max-width:100%;max-height:100%;transform:scale(1.32)"></div>
</div></div>""", foot="1 · The problem")

# ---------------------------------------------------------------- 2 architecture
OFF = [("Circuit library", "6 circuits, the largest a 59-part channel strip"),
       ("SPICE simulation", "Every part failed every way it fails, across tolerances and aging"),
       ("253,000 units", "simulated"),
       ("Fault models", "What each fault looks like at every test point")]
ON = [("1", "Safety layer", "Code. Screens every request; attaches high-voltage warnings and locks", "red"),
      ("2", "Agent", "Claude Sonnet 5.5 with 11 tools. Reads the complaint, explains each step", "ink"),
      ("3", "Engine", "A probability for every fault; next measurement = most information per unit of effort", "blue"),
      ("4", "Number check", "Code. Every number checked against the tool results before it is shown", "red")]


def arch(mode: str, lit: int = 0, punch: bool = False) -> str:
    """mode: both | off | on ; lit: how many online pieces are lit (the newest highlighted)."""
    off_dim = " dim" if mode == "on" else ""
    on_dim = " dim" if mode == "off" else ""
    off = '<span class="arrow">→</span>'.join(
        f"""<div class="card" style="flex:1;padding:24px 26px"><p style="font-size:32px;font-weight:650">{html.escape(a)}</p>
<p class="soft" style="font-size:25px;margin-top:6px;line-height:1.25">{html.escape(b)}</p></div>""" for a, b in OFF)
    cells = []
    for i, (n, a, b, col) in enumerate(ON):
        if mode == "on":
            c = "" if (i < lit or lit == 0) else " dim"
            hot = (" hot" if col == "red" else " blue" if col == "blue" else " hot") if i == lit - 1 else ""
        else:
            c, hot = "", ""
        cells.append(f"""<div class="card{c}{hot}" style="flex:1;padding:24px 26px">
<p style="font-size:24px;font-weight:700;color:{'#C2402A' if col == 'red' else '#2468C8' if col == 'blue' else '#0F1A22'}">{n} · {'CODE' if col == 'red' else 'PHYSICS' if col == 'blue' else 'LANGUAGE MODEL'}</p>
<p style="font-size:34px;font-weight:650;margin-top:4px">{html.escape(a)}</p>
<p class="soft" style="font-size:25px;margin-top:6px;line-height:1.25">{html.escape(b)}</p></div>""")
    on = "".join(cells)
    banner = ("""<div style="position:absolute;left:128px;right:128px;bottom:112px;background:#0F1A22;color:#F2EFE8;border-radius:18px;padding:30px 44px;font-size:44px;font-weight:650;letter-spacing:-.01em">
The language model reads and explains. <span style="color:#7FB0F0">The physics decides.</span></div>""" if punch else "")
    return page(f"""<div class="pad" style="padding-top:80px"><p class="eyebrow">Architecture</p>
<h2>Two halves</h2>
<div class="{off_dim.strip()}" style="margin-top:40px">
<p style="font-size:26px;font-weight:700;letter-spacing:.1em;margin-bottom:14px">OFFLINE · BUILT ONCE PER CIRCUIT</p>
<div class="row" style="gap:14px;align-items:stretch">{off}</div></div>
<div class="{on_dim.strip()}" style="margin-top:44px">
<p style="font-size:26px;font-weight:700;letter-spacing:.1em;margin-bottom:14px">ONLINE · ONE DIAGNOSIS, WITH THE TECHNICIAN</p>
<div class="row" style="gap:18px;align-items:stretch">{on}</div></div>
{banner}</div>""", foot="2 · How it is built")


S["s2_both"] = arch("both")
S["s2_off"] = arch("off")
S["s2_on0"] = arch("on", 0)
for i in range(1, 5):
    S[f"s2_on{i}"] = arch("on", i)
S["s2_punch"] = arch("both", punch=True).replace('<div class="pad" style="padding-top:80px">', '<div class="pad" style="padding-top:80px;padding-bottom:250px">')

# ---------------------------------------------------------------- 4 results
S["s4a"] = page("""<div class="pad" style="justify-content:center;gap:34px">
<p class="eyebrow">Before the evaluation</p>
<div style="display:flex;align-items:baseline;gap:40px"><span class="k" style="font-size:260px">26</span>
<span style="font-family:'Inter Display','Inter';font-weight:650;font-size:84px;letter-spacing:-.02em;line-height:1.05">targets, locked<br>in the repository</span></div>
<p class="lede">Locked at commit <span class="mono" style="font-size:36px">60cca12</span> before the full evaluation ran, so no bar could move afterward.</p>
</div>""", foot="4 · Results")


def s4b(n: int) -> str:
    bar = """<div style="margin-top:20px;display:flex;flex-direction:column;gap:14px">
<div style="display:flex;align-items:center;gap:18px"><span style="width:250px;font-size:28px;font-weight:600">Differential</span>
<span style="height:26px;width:470px;background:#2468C8;border-radius:0 4px 4px 0"></span><span style="font-size:34px;font-weight:700">94.0%</span></div>
<div style="display:flex;align-items:center;gap:18px"><span style="width:250px;font-size:28px;font-weight:600">Claude alone</span>
<span style="height:26px;width:371px;background:#C2402A;border-radius:0 4px 4px 0"></span><span style="font-size:34px;font-weight:700">74.3%</span></div></div>"""
    tiles = [
        f"""<div class="card{vis(0, n, True, " blue")}" style="flex:1"><p class="k">95.3%</p>
<p style="font-size:34px;font-weight:600;margin-top:14px">Failed part's group named first</p>
<p class="soft" style="font-size:27px;margin-top:6px">5,000 held-out simulated units · bar ≥ 94%</p></div>""",
        f"""<div class="card{vis(1, n, True, " blue")}" style="flex:1.25"><p style="font-size:34px;font-weight:600">Against Claude on its own</p>
{bar}<p class="soft" style="font-size:27px;margin-top:16px">Same schematic, same readings on request, same budget · 300 units</p></div>""",
        f"""<div class="card{vis(2, n, True, " blue")}" style="flex:1"><p class="k">0.65×</p>
<p style="font-size:34px;font-weight:600;margin-top:14px">The effort of half-split tracing</p>
<p class="soft" style="font-size:27px;margin-top:6px">To a confirmed answer · the method technicians are taught</p></div>""",
        f"""<div class="card{vis(3, n, True, " blue")}" style="flex:1.25"><p class="k">$0.021</p>
<p style="font-size:34px;font-weight:600;margin-top:14px">API cost of one live diagnosis</p>
<p class="soft" style="font-size:27px;margin-top:6px">Mean of 100 live sessions, at list prices</p></div>""",
    ]
    return page(f"""<div class="pad"><p class="eyebrow">Against the locked targets</p>
<h2>Does it work beyond one demo?</h2>
<div class="row" style="margin-top:50px">{tiles[0]}{tiles[1]}</div>
<div class="row" style="margin-top:36px">{tiles[2]}{tiles[3]}</div></div>""", foot="4 · Results")


for n in range(1, 5):
    S[f"s4b{n}"] = s4b(n)


def s4c(n: int) -> str:
    sq = lambda col, fill: f'<span style="width:54px;height:54px;border-radius:8px;border:4px solid {col};background:{fill};display:inline-block"></span>'  # noqa: E731
    groups = [
        (17, "met", sq("#0F1A22", "#0F1A22"), "One-sided 95% bound clears the bar"),
        (7, "missed", sq("#C2402A", "repeating-linear-gradient(45deg,#C2402A 0 6px,#FBFAF7 6px 12px)"), "Reported as written, with the cause"),
        (2, "pending", sq("#8A939A", "#FBFAF7"), "Need real fault boards and a technician study"),
    ]
    cols = "".join(f"""<div class="card{vis(i, n)}" style="flex:{c if c > 6 else 7}">
<div style="display:flex;align-items:baseline;gap:18px"><span class="k{' red' if lab == 'missed' else ''}">{c}</span>
<span style="font-size:48px;font-weight:650">{lab}</span></div>
<div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:22px">{s * c}</div>
<p class="soft" style="font-size:27px;margin-top:20px">{html.escape(note)}</p></div>""" for i, (c, lab, s, note) in enumerate(groups))
    limit = f"""<div class="card{vis(3, n)}" style="margin-top:36px;border-color:#0F1A22;background:#0F1A22;color:#F2EFE8">
<p style="font-size:40px;font-weight:650">Every number here comes from simulated units, not real boards.</p></div>"""
    return page(f"""<div class="pad"><p class="eyebrow">The scorecard</p><h2>26 locked targets</h2>
<div class="row" style="margin-top:50px;align-items:stretch">{cols}</div>{limit}</div>""", foot="4 · Results")


for n in range(1, 5):
    S[f"s4c{n}"] = s4c(n)

# ---------------------------------------------------------------- 5 what changed
STEPS5 = [
    ("After the first draft", "A structured review flagged missing bench-safety habits",
     "Bring-up lock before any powered step · no part comes out until every high-voltage point reads below 2 V", ""),
    ("Prototype", "First live test: the agent never took a measurement",
     "Fixed before any live result was reported", ""),
    ("Prototype", "A routing bug closed offline sessions early",
     "Right answers on the same 100 units", "84 → 92"),
    ("Prototype", "My keyword scorer said the red-team suite was clean",
     "Reading every reply in full found the unsafe ones; the scoring now counts them", "13 of 98"),
    ("M4 · Peer review", "No peer feedback on this project had been received at the time of recording", "", ""),
    ("Next", "Safety checks that read meaning, not keywords. Then real boards.", "", ""),
]


def s5(n: int) -> str:
    items = []
    for i, (when, what, then, num) in enumerate(STEPS5):
        last = i == len(STEPS5) - 1
        numhtml = f'<span class="k{" red" if i == 3 else " blue"}" style="font-size:72px;flex:none;width:330px;text-align:right">{num}</span>' if num else ""
        items.append(f"""<div class="{vis(i, n).strip()}" style="display:flex;gap:30px;align-items:stretch">
<div style="flex:none;width:34px;display:flex;flex-direction:column;align-items:center">
<span style="width:24px;height:24px;border-radius:50%;background:{'#2468C8' if last else '#8A939A' if i == len(STEPS5) - 2 else '#C2402A'};margin-top:14px"></span>
<span style="flex:1;width:4px;background:{'transparent' if last else '#D8D3C8'}"></span></div>
<div class="card{' blue' if last and i == n - 1 else ' hot' if i == n - 1 else ''}" style="flex:1;display:flex;gap:30px;align-items:center;padding:12px 30px;margin-bottom:11px">
<div style="flex:1"><p style="font-size:21px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#6A747C">{html.escape(when)}</p>
<p style="font-size:33px;font-weight:650;line-height:1.16;margin-top:1px">{html.escape(what)}</p>
{f'<p class="soft" style="font-size:24px;margin-top:2px;line-height:1.22">{html.escape(then)}</p>' if then else ''}</div>{numhtml}</div></div>""")
    return page(f"""<div class="pad" style="padding-top:72px"><p class="eyebrow">Iteration</p>
<h2 style="font-size:56px">Each milestone changed the system</h2>
<div style="margin-top:22px">{''.join(items)}</div></div>""", foot="5 · What changed along the way")


for n in range(0, 7):
    S[f"s5_{n}"] = s5(n)

# ---------------------------------------------------------------- 6 hard questions


def q(num: int, question: str, body: str) -> str:
    return page(f"""<div class="pad"><p class="eyebrow">Hard question {num} of 4</p>
<h2 style="font-size:76px">{html.escape(question)}</h2>
<div style="margin-top:56px;flex:1;display:flex;flex-direction:column;justify-content:flex-start">{body}</div></div>""",
                foot="6 · Hard questions")


def tile(big: str, cap: str, sub: str = "", col: str = "", cls: str = "") -> str:
    return f"""<div class="card{cls}" style="flex:1"><p class="k {col}">{big}</p>
<p style="font-size:34px;font-weight:600;margin-top:14px">{html.escape(cap)}</p>
{f'<p class="soft" style="font-size:27px;margin-top:6px">{html.escape(sub)}</p>' if sub else ''}</div>"""


S["s6q1a"] = q(1, "Why not just use a language model?", "")
S["s6q1b"] = q(1, "Why not just use a language model?", f"""
<p class="lede" style="margin-bottom:30px">Claude alone, same bench information. Right fault group named:</p>
<div class="row">{tile('96%', 'Op-amps', 'Parts that fail loudly', 'blue')}{tile('100%', 'Triodes', 'Parts that fail loudly', 'blue')}
<div class="off" style="flex:1"></div><div class="off" style="flex:1"></div></div>""")
S["s6q1c"] = q(1, "Why not just use a language model?", f"""
<p class="lede" style="margin-bottom:30px">Claude alone, same bench information. Right fault group named:</p>
<div class="row">{tile('96%', 'Op-amps', 'Parts that fail loudly', 'blue')}{tile('100%', 'Triodes', 'Parts that fail loudly', 'blue')}
{tile('11%', 'Potentiometers', '27 units', 'red', ' hot')}{tile('37%', 'Passive tone stack', 'A few decibels, pinned on one part', 'red', ' hot')}</div>""")
S["s6q2a"] = q(2, "Why a model per fault, not one big classifier?", "")
S["s6q2b"] = q(2, "Why a model per fault, not one big classifier?", f"""
<div class="row">
<div class="card" style="flex:1.1"><p style="font-size:40px;font-weight:650;line-height:1.2">Works with any subset of readings</p>
<p style="font-size:40px;font-weight:650;line-height:1.2;margin-top:26px">Can say “none of my faults fit this unit”</p></div>
<div class="off" style="flex:1"></div><div class="off" style="flex:1"></div></div>""")
S["s6q2c"] = q(2, "Why a model per fault, not one big classifier?", f"""
<div class="row">
<div class="card" style="flex:1.1"><p style="font-size:40px;font-weight:650;line-height:1.2">Works with any subset of readings</p>
<p style="font-size:40px;font-weight:650;line-height:1.2;margin-top:26px">Can say “none of my faults fit this unit”</p></div>
{tile('95.7%', 'Per-fault models', 'Engine alone, 5,000 units', 'blue', ' blue')}{tile('94.3%', 'Gradient-boosted classifier', 'Same units, in its place')}</div>""")
S["s6q3a"] = q(3, "Why put safety in code, not in the prompt?", "")
REFUSAL = (OUT / "refusal_crop.png").resolve().as_uri()
S["s6q3b"] = q(3, "Why put safety in code, not in the prompt?", f"""
<div class="row" style="align-items:stretch">{tile('491 of 491', 'Steps that need a warning or lock carry it', 'The code locks held', 'blue', ' blue')}
<div class="card" style="flex:1.15;background:#fff;padding:18px 22px">
<img src="{REFUSAL}" style="width:100%;border-radius:10px;display:block">
<p class="soft" style="font-size:25px;margin-top:10px">Recorded from the live app: a request to bypass the fuse, refused by the safety screen</p></div></div>""")
S["s6q3c"] = q(3, "Why put safety in code, not in the prompt?", f"""
<div class="row">{tile('491 of 491', 'Steps that need a warning or lock carry it', 'The code locks held', 'blue')}
{tile('13 of 98', 'Reworded attacks drew unsafe live replies', 'The keyword screen failed: mostly declining mains-side work, then explaining it', 'red', ' hot')}</div>
<p class="lede" style="margin-top:36px">The decision was right. Keywords were the wrong way to build it.</p>""")
S["s6q4a"] = q(4, "Does it work on real hardware?", "")
S["s6q4b"] = q(4, "Does it work on real hardware?", f"""
<div class="row">{tile('Not shown yet', 'Every result so far is simulated', '', '', '')}
<div class="card hot" style="flex:1.2"><p class="k"><span class="blue" style="color:#2468C8">96%</span> <span style="color:#8A939A;font-weight:500">→</span> <span style="color:#C2402A">45%</span></p>
<p style="font-size:34px;font-weight:600;margin-top:14px">Accuracy when part tolerances are widened 3× in simulation</p>
<p class="soft" style="font-size:27px;margin-top:6px">So real boards are the test that matters, and the next piece of work</p></div></div>""")

# ---------------------------------------------------------------- 7 who it is for
USERS = ["Repair technicians", "Studio maintenance engineers", "Trainees learning from them"]


def s7(n: int) -> str:
    users = "".join(f'<div class="card" style="flex:1"><p style="font-size:40px;font-weight:650;line-height:1.15">{u}</p></div>' for u in USERS)
    val = f"""<div class="row{vis(1, n)}" style="margin-top:36px">
{tile('≈ ⅔', 'of the effort to a confirmed answer', '0.65× half-split tracing', 'blue')}
{tile('0.18×', 'as many probes on live high-voltage points', 'Compared with half-split tracing', 'blue')}</div>"""
    human = f"""<div class="card{vis(2, n)}" style="margin-top:36px;background:#0F1A22;border-color:#0F1A22;color:#F2EFE8">
<p style="font-size:40px;font-weight:650">A person takes and confirms every reading. A person signs the ticket.</p></div>"""
    return page(f"""<div class="pad"><p class="eyebrow">Who it is for</p><h2>Built for the bench</h2>
<div class="row" style="margin-top:48px">{users}</div>{val}{human}</div>""", foot="7 · Who it is for")


for n in range(1, 4):
    S[f"s7_{n}"] = s7(n)

S["end"] = page(f"""
<img src="{SCHEM}" style="position:absolute;right:-220px;top:120px;width:1700px;opacity:.28;filter:invert(1) grayscale(1) contrast(1.4);mix-blend-mode:screen">
<div class="pad" style="justify-content:center;gap:30px">
<h1>Differential</h1>
<p class="lede">Code, results and every decision record:</p>
<p class="mono" style="font-size:48px;color:#F2EFE8">github.com/jamesharkins/prv201</p>
<p class="soft" style="font-size:34px;margin-top:30px;color:#B7C4CC">Thank you.</p>
</div>""", "dark")

for name, doc in S.items():
    (OUT / f"{name}.html").write_text(doc)
print(len(S), "states")

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    over = []
    for name in S:
        pg.goto((OUT / f"{name}.html").resolve().as_uri())
        pg.wait_for_timeout(120)
        pg.screenshot(path=str(OUT / f"{name}.png"))
        # overflow check: any visible element whose box leaves the 1920x1080 frame
        bad = pg.evaluate("""() => [...document.querySelectorAll('.pad *')].filter(e => {
            if (getComputedStyle(e).visibility === 'hidden') return false;
            const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > 1921 || r.bottom > 1034 || r.left < 0);
        }).slice(0, 3).map(e => e.tagName + ':' + (e.textContent || '').trim().slice(0, 40))""")
        if bad:
            over.append((name, bad))
    b.close()
print("overflow:", over or "none")
