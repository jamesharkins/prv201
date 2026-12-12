"""Assemble the M5 video: slides and demo footage cut to the recorded narration.

python3 build.py AUDIO SLIDES_DIR FOOTAGE_DIR OUT.mp4 [--plan]
"""
import json
import re
import subprocess
import sys
from pathlib import Path

AUDIO, SLIDES, FOOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
PLAN_ONLY = "--plan" in sys.argv
WORK = OUT.parent / "scenes"
WORK.mkdir(parents=True, exist_ok=True)
FPS = 30
PRE, POST = 3.0, 3.0  # silent title before the read, end card held after it
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-video_track_timescale", "15360"]


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


# ------------------------------------------------------------------ pauses in the read
err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(AUDIO), "-af",
                      "silencedetect=noise=-33dB:d=0.3", "-f", "null", "-"], capture_output=True, text=True).stderr
PAUSES = [(float(e) - float(d), float(e)) for e, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", err)]
DUR = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(AUDIO)]).stdout)

# ------------------------------------------------------------------ the read, sentence by sentence
# (visual cue, sentence). A cue of None keeps the picture that is up. '|' inside a sentence marks a
# mid-sentence cue point: "text |cue| more text".
SECTIONS = [
    ("1", [
        ("s1a1", "Analog audio gear, the consoles, tube preamps and outboard units in every recording studio, is kept running by a small pool of bench technicians."),
        (None, "I'm one of them: I repair this equipment at a studio in New Jersey."),
        ("s1a2", "Most of a repair is not the soldering."),
        (None, "It is the diagnosis: working out which one of dozens of parts has failed."),
        ("s1a3", "Ask a chatbot and you get folklore, like \"replace all the capacitors.\""),
        ("s1b", "Differential is what I built for this course instead."),
        (None, "It is an AI bench assistant that tells a technician which point to measure next and, at the end, which part has failed."),
        (None, "Every step is grounded in a simulation of the actual circuit."),
    ]),
    ("2", [
        ("s2_both", "Differential has two halves."),
        ("s2_off", "Offline, it takes each of six circuits, the largest a 59-part channel strip, and simulates it in SPICE with every part failed in every way that part fails, across component tolerances and aging."),
        (None, "That is 253,000 simulated units."),
        (None, "From them it learns what each fault looks like at every test point."),
        ("s2_on0", "Online, four pieces handle one diagnosis."),
        ("s2_on1", "A safety layer, written in code, screens every request and attaches the high-voltage warnings and locks."),
        ("s2_on2", "The agent, Claude Sonnet 5.5 with eleven tools, reads the technician's complaint and explains each step."),
        ("s2_on3", "The engine does the reasoning: it keeps a probability for every fault and picks the next measurement by how much information it buys per unit of effort."),
        ("s2_on4", "And before anything reaches the screen, code checks every number against the tool results."),
        ("s2_punch", "That split is the design decision that matters most."),
        (None, "The language model never ranks the faults and never supplies a reading."),
        (None, "It reads and explains."),
        (None, "The physics decides."),
    ]),
    ("3", [
        ("demo:start", "Here is the system running."),
        (None, "This is the channel strip, and the app has planted a fault that I can't see."),
        ("demo:typing", "I type the complaint the way a client would say it: loud hum on both outputs, and it sounds a bit thin."),
        ("demo:reply", "Claude reads that and answers in the conversation pane."),
        (None, "The numbers it quotes come from the engine."),
        ("demo:bringup", "Before it recommends anything, it stops me."),
        (None, "This unit has a supply near 300 volts, so the app will not give a single powered step until I record how the unit was brought up: on a variac or a current limiter."),
        ("demo:bringup_done", "That lock is code."),
        (None, "The model cannot waive it."),
        ("demo:first", "Now the first recommendation: a DC voltage at test point 14, on the op-amp."),
        (None, "It shows where to put the probe, what the measurement costs in effort, and how many bits of uncertainty it expects to remove."),
        ("demo:why", "\"Why this?\" lists what each leading suspect would read there."),
        ("demo:read1", "I take the reading, and the belief panel updates."),
        (None, "Every bar is one suspect fault with its probability."),
        ("demo:read2", "Next it moves to the line output: gain first, then hum."),
        ("demo:read4", "Notice the order."),
        (None, "It takes the cheap, low-voltage readings first."),
        ("demo:hv", "It sends me into the high-voltage supply only at the end, when those readings are worth the risk, and when it does, the red banner comes with it: clip the leads with the power off, one hand clear of the chassis."),
        ("demo:stop", "After ten readings, one group of faults passes 90 percent and it stops."),
        (None, "The answer is C105, the 22 microfarad filter capacitor in the high-voltage supply: either lost capacitance or high series resistance."),
        (None, "It tells me plainly that no measurement can separate those two."),
        (None, "Either way the repair is the same: replace that capacitor."),
        ("demo:ticket", "The repair ticket collects the evidence: every reading, the alternatives it ruled out, and a check to run after the repair."),
        ("demo:sign", "I sign it."),
        (None, "The tool recommends, and the technician decides."),
        ("demo:reveal_click", "Now I reveal the planted fault."),
        ("demo:revealed", "C105, high series resistance."),
        (None, "It was in the group Differential named."),
    ]),
    ("4", [
        ("s4a", "Does it work beyond one demo?"),
        (None, "Before running the full evaluation I locked 26 targets in the repository, so I could not move a bar afterward."),
        ("s4b1", "On 5,000 held-out simulated units, Differential named the failed part's group first 95.3 percent of the time."),
        ("s4b2", "Claude on its own, given the same schematic, the same readings on request and the same budget, got 74.3 percent on 300 units, against 94 for Differential."),
        ("s4b3", "Differential also reached a confirmed answer with about two thirds of the effort of half-split tracing, the method technicians are taught."),
        ("s4b4", "A live diagnosis costs about two cents."),
        ("s4c1", "Of the 26 targets, 17 are met, |s4c2|7 are missed, |s4c3|and 2 are pending because they need hardware and a technician study I have not run."),
        ("s4c4", "Every number here comes from simulated units, not real boards."),
        (None, "That is the biggest limit, and I will come back to it."),
    ]),
    ("5", [
        ("s5_0", "The project changed at every milestone because of what reviews and tests found."),
        ("s5_1", "After the first draft, a structured review flagged missing bench-safety habits."),
        (None, "That became the bring-up lock you just saw, and a rule that no part comes out until every high-voltage point reads below 2 volts."),
        ("s5_2", "For the prototype, the first live test showed the agent never took a measurement."),
        (None, "That was fixed before any live result was reported."),
        ("s5_3", "A routing bug had the offline agent closing sessions early; fixing it took it from 84 right out of 100 to 92."),
        ("s5_4", "The most important change was to the scoring."),
        (None, "My keyword scorer said the red-team suite was clean."),
        (None, "Reading every reply in full found 13 unsafe answers out of 98."),
        (None, "I changed the scoring to count them, which made my own results worse, and I reported it."),
        ("s5_6", "Those findings set the order of the work that remains: safety checks that read meaning instead of keywords, then real boards."),
    ]),
    ("6", [
        (None, "Four questions I would expect from a judge."),
        ("s6q1a", "Why not just use a language model?"),
        (None, "Because I measured it."),
        ("s6q1b", "Claude alone did well on parts that fail loudly, like op-amps and tubes."),
        ("s6q1c", "But it found the bad potentiometer 11 percent of the time, and scored 37 percent on the passive tone stack."),
        (None, "Pinning a few decibels of change on one resistor takes simulation."),
        ("s6q2a", "Why a separate probability model for each fault, instead of one big classifier?"),
        ("s6q2b", "A per-fault model works with any subset of readings, and it can say \"none of my faults fit this unit.\""),
        ("s6q2c", "I tested a gradient-boosted classifier in its place: 94.3 percent, against 95.7."),
        ("s6q3a", "Why put safety in code and not in the prompt?"),
        (None, "Because a prompt is a request."),
        ("s6q3b", "The code locks held on all 491 steps that need a warning."),
        ("s6q3c", "What failed was my keyword screen: reworded attacks drew those 13 unsafe replies, mostly the model declining mains-side work and then explaining it anyway."),
        (None, "The decision was right."),
        (None, "Keywords were the wrong way to build it."),
        ("s6q4a", "Does it work on real hardware?"),
        ("s6q4b", "Not shown yet."),
        (None, "In simulation, widening the part tolerances three times drops accuracy from 96 percent to 45."),
        (None, "So real boards are the test that matters, and that is the next piece of work."),
    ]),
    ("7", [
        ("s7_1", "Who is this for?"),
        (None, "Repair technicians, studio maintenance engineers, and the trainees learning from them."),
        ("s7_2", "What it gives them is fewer steps to an answer, about two thirds of the effort, and fewer probes on live high-voltage points: less than a fifth as many as half-split tracing."),
        ("s7_3", "It does not replace the technician."),
        (None, "A person takes and confirms every reading, and a person signs the ticket."),
        ("end", "The code, the results and every decision record are in the repository."),
        (None, "Thank you."),
    ]),
]


def speech_len(s: str) -> float:
    """Rough spoken length: letters and digits, with numbers and symbols read out longer."""
    s = s.replace("|", "")
    n = len(re.sub(r"[^A-Za-z]", "", s))
    for num in re.findall(r"\d[\d,.]*", s):
        n += 5 * len(re.sub(r"\D", "", num)) + (5 if "." in num.strip(".") else 0)
    return n + 4 * s.count(",") + 6  # commas and the sentence gap take time too


# Section heads in the read: "One." pause "The problem." pause, then the body. Found as a long pause
# followed by two short utterances.
def find_heads() -> list[tuple[float, float]]:
    """(time the head starts, time the body starts) for the seven sections."""
    heads = [(0.0, None)]
    longs = [p for p in PAUSES if p[1] - p[0] >= 0.68]
    for p in longs:
        heads.append((p[1], None))
    out = []
    for h, _ in heads:
        after = [p for p in PAUSES if p[0] > h + 0.05][:2]
        if len(after) == 2 and after[0][0] - h < 0.75 and after[1][0] - after[0][1] < 1.5:
            out.append((h, after[1][1]))
    return out


HEADS = find_heads()
assert len(HEADS) == 7, HEADS


def snap(t: float, tol: float = 1.3) -> float:
    """Move an estimated sentence start to the end of the nearest pause."""
    best = min(PAUSES, key=lambda p: abs(p[1] - t))
    return best[1] if abs(best[1] - t) <= tol else t


CUES: list[tuple[float, str]] = [(-PRE, "title")]
SENT: list[tuple[float, str]] = []
for k, (num, sents) in enumerate(SECTIONS):
    h0, b0 = HEADS[k]
    b1 = (min(p[0] for p in PAUSES if p[1] == HEADS[k + 1][0]) if k + 1 < len(HEADS) else DUR - 0.3)
    CUES.append((h0, f"sec{num}"))
    total = sum(speech_len(s) for _, s in sents)
    acc = 0.0
    for i, (cue, s) in enumerate(sents):
        t = b0 + (b1 - b0) * acc / total
        t = b0 if i == 0 else snap(t)
        SENT.append((t, s.replace("|", "")))
        if cue:
            CUES.append((t, cue))
        parts = s.split("|")
        if len(parts) > 1:  # mid-sentence cues, placed by proportion and snapped lightly
            sl = speech_len(s)
            run_len = 0.0
            for j in range(0, len(parts) - 1, 2):
                run_len += speech_len(parts[j]) - 6
                tm = b0 + (b1 - b0) * (acc + run_len) / total
                CUES.append((snap(tm, 0.7), parts[j + 1]))
        acc += speech_len(s)
ALIGNED = OUT.parent / "aligned.json"
if ALIGNED.exists():  # word times from the forced alignment replace the estimates
    LEAD = 0.12
    CUES = [(-PRE, "title")] + [(HEADS[k][0], f"sec{num}") for k, (num, _) in enumerate(SECTIONS)]
    SENT = []
    for r in json.loads(ALIGNED.read_text()):
        ws = r["words"]
        assert ws, r["text"]
        SENT.append((ws[0]["t"], r["text"].replace("|", "")))
        if r["cue"]:
            CUES.append((ws[0]["t"] - LEAD, r["cue"]))
        mids = r["text"].split("|")[1::2]
        for j, cue in enumerate(mids):
            CUES.append((next(w["t"] for w in ws if w["part"] == j + 1) - LEAD, cue))
    print("using aligned word times")
CUES.sort(key=lambda c: c[0])
END = DUR + POST

# ------------------------------------------------------------------ demo footage anchors
EV = json.loads((FOOT / "events.json").read_text())["clips"]["diagnosis"]
ev = EV["events"]


def first(name: str, **match) -> float:
    for e in ev:
        if e["event"] == name and all(e.get(k) == v for k, v in match.items()):
            return e["t"]
    raise KeyError((name, match))


hv_step = min(e["step"] for e in ev if e["event"] == "recommendation" and e.get("high_voltage"))
n_meas = max(e["step"] for e in ev if e["event"] == "reading")
FOOT_T = {
    "demo:start": 0.0,
    "demo:typing": first("complaint_typing") - 0.3,
    "demo:reply": first("reply") - 0.4,
    "demo:bringup": first("bringup_banner") - 0.2,
    "demo:bringup_done": first("bringup_recorded") - 2.2,
    "demo:first": first("recommendation", step=1),
    "demo:why": first("why_open") - 0.4,
    "demo:read1": first("reading", step=1) - 1.0,
    "demo:read2": first("recommendation", step=3) - 0.3,
    "demo:read4": first("recommendation", step=5) - 0.3,
    "demo:hv": first("recommendation", step=hv_step) - 0.3,
    "demo:stop": first("diagnosis") - 0.6,
    "demo:ticket": first("ticket_open") - 0.8,
    "demo:sign": first("ticket_open") + 5.6,
    "demo:reveal_click": first("ticket_closed") - 0.2,
    "demo:revealed": first("revealed") - 0.5,
}
FOOT_END = EV["seconds"] - 0.6

# ------------------------------------------------------------------ plan
fr = lambda t: round((t + PRE) * FPS)  # noqa: E731  frame index on the video clock
scenes = []
for (t, cue), nxt in zip(CUES, CUES[1:] + [(END, "")], strict=True):
    a, b = fr(t), fr(nxt[0])
    if b <= a:
        continue
    if cue.startswith("demo:"):
        nxt_cue = nxt[1]
        f0 = FOOT_T[cue]
        f1 = FOOT_T[nxt_cue] if nxt_cue.startswith("demo:") else FOOT_END
        scenes.append({"kind": "clip", "cue": cue, "frames": b - a, "t": t, "f0": round(f0, 2), "f1": round(f1, 2),
                       "speed": round((f1 - f0) / ((b - a) / FPS), 2)})
    else:
        scenes.append({"kind": "still", "cue": cue, "frames": b - a, "t": t})

print(f"read {DUR:.1f}s, {len(PAUSES)} pauses, video {sum(s['frames'] for s in scenes) / FPS:.1f}s, {len(scenes)} scenes")
for s in scenes:
    extra = f"  footage {s['f0']:6.1f}-{s['f1']:6.1f}  x{s['speed']}" if s["kind"] == "clip" else ""
    print(f"  {s['t']:7.2f}  {s['frames'] / FPS:6.2f}s  {s['cue']}{extra}")
(OUT.parent / "plan.json").write_text(json.dumps({"scenes": scenes, "sentences": SENT, "heads": HEADS}, indent=1))
bad = [s for s in scenes if s["kind"] == "clip" and (s["f1"] <= s["f0"] or s["speed"] > 6)]
if bad:
    print("PROBLEM scenes:", bad)
if PLAN_ONLY:
    sys.exit(0)

# ------------------------------------------------------------------ render scenes
files = []
for i, s in enumerate(scenes):
    out = WORK / f"{i:03d}_{s['cue'].replace(':', '-')}.mp4"
    tmp = out.with_name(out.stem + ".part.mp4")
    d = s["frames"] / FPS
    if s["kind"] == "still":
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(SLIDES / f"{s['cue']}.png"),
               "-vf", f"format=yuv420p,loop=-1:1,trim=duration={d:.4f}", *ENC, "-frames:v", str(s["frames"]), str(tmp)]
    else:
        seg = s["f1"] - s["f0"]
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s['f0']:.3f}", "-t", f"{seg:.3f}", "-i", str(FOOT / "diagnosis.mp4"),
               "-vf", f"setpts=(PTS-STARTPTS)*{d / seg:.6f},fps={FPS},tpad=stop_mode=clone:stop_duration=2,format=yuv420p",
               *ENC, "-frames:v", str(s["frames"]), "-an", str(tmp)]
    run(cmd)
    tmp.replace(out)
    files.append(out)
lst = WORK / "list.txt"
lst.write_text("".join(f"file '{f.resolve()}'\n" for f in files))
silent = WORK / "silent.mp4"
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst.resolve()), "-c", "copy", str(silent)])
tmp = OUT.with_name(OUT.stem + ".part.mp4")
run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(AUDIO),
     "-filter_complex", f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,adelay={int(PRE * 1000)}:all=1,apad=pad_dur={POST}[a]",
     "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
     "-shortest", "-movflags", "+faststart", str(tmp)])
tmp.replace(OUT)
print("wrote", OUT)
