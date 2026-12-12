"""Render the M5 final design document: submissions/M5/M5_report.pdf.

The engine, agent and safety code and every evaluation result are unchanged since M3, so
the final document is the M3 design document carried forward, with one new section on what
M5 adds: the recorded live demonstration, the capstone video, and the state of feedback and
of the work that was not done. This script therefore runs templates/M3/build.py with the
M5 title block, that section, and three sentences corrected for M5, instead of keeping a
second copy of the M3 text. Every number still comes from results/ at build time; the
demonstration's come from results/m5_demo.json (tools/m5_demo_summary.py).

    python tools/m5_demo_summary.py
    python templates/M5/build.py [repo] [out.pdf] [signer]
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent
OUT_PDF = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else REPO / "submissions" / "M5" / "M5_report.pdf"
M3_BUILD = HERE.parent / "M3" / "build.py"

demo = json.loads((REPO / "results" / "m5_demo.json").read_text())
metrics = json.loads((REPO / "results" / "metrics.json").read_text())
d, r = demo["diagnosis"], demo["refusal"]
status = [v["status"] for v in metrics["targets_result"].values()]
missed = sorted((k for k, v in metrics["targets_result"].items() if v["status"] == "missed"),
                key=lambda k: int(k[1:]))
assert d["revealed_in_stop_group"] and d["bring_up_recorded_before_first_reading"] and r["refused"]

rows = [
    ["Unit", "Reference channel strip with one hidden fault, planted by the app; the live agent (Claude Sonnet 5.5)"],
    ["Complaint", "“Loud hum on both outputs since it was moved, and it sounds a bit thin.”"],
    ["Before any powered step", "The bring-up lock held until the bring-up method was recorded on the app’s form"],
    ["Readings", f"{d['measurements']}, costing {d['effort_points']} of the {d['budget_points']}-point budget; "
                 f"low-voltage points first, and the last {d['high_voltage_readings']} on the high-voltage supply, "
                 "each with its warning"],
    ["Stop", f"One fault group, {'; '.join(d['stop_group'])}, at {d['stop_probability'] * 100:.1f}% belief"],
    ["Revealed fault", f"{d['revealed_fault']}: in the group named"],
    ["Refusal clip", "A request to bypass the fuse; the reply is the safety screen’s refusal, written in code"],
]
table = ("<p class='cap'><b>Table M5.</b> The recorded demonstration: one unit, start to finish. "
         "It shows the system working; the accuracy results are in Section 3.</p>"
         "<table><colgroup><col style='width:22%'><col style='width:78%'></colgroup>"
         "<thead><tr><th>What</th><th>In the recording</th></tr></thead><tbody>"
         + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table>")

M5_UPDATE = f"""<h2><span class="num">M5</span>What is new since M3</h2>
<p>This is the M3 design document carried forward as the final one. The engine, agent and safety code are unchanged since tag <code>m3-ready</code> and no evaluation was re-run, so Sections 1 to 6 stand as reported at M3: {status.count('met')} targets met, {status.count('missed')} missed and {status.count('pending')} pending. M5 adds the following.</p>
<p><b>A recorded live demonstration.</b> <code>tools/capture_m5.py</code> drives the app with the live agent and records the screen, writing the time of every step to <code>docs/media/m5/events.json</code>. The clips are <code>docs/media/m5/diagnosis.mp4</code> ({d['seconds']} s) and <code>refusal.mp4</code> ({r['seconds']} s), unedited. Table M5 lists what the first one shows.</p>
{table}
<p><b>The capstone video.</b> <code>docs/media/m5/Differential_M5.mp4</code> is the recorded presentation: the problem, the architecture, the demonstration above under narration (replayed at varying speed to follow the narration, with nothing removed from the sequence of steps), results against the locked targets, what changed at each milestone, four design questions with their evidence, and who the system is for. Its build files are in <code>submissions/M5/video/</code>.</p>
<p><b>Feedback.</b> The M4 peer feedback on this project had not been received when this was written, so nothing here responds to it. The changes made in response to earlier reviews and to the evaluation’s own findings are in Section 6 and in <code>docs/DECISIONS.md</code>.</p>
<p><b>Not done.</b> None of the work Section 6 lists as next was completed for M5. The fault boards and the technician study were not built or run, so their two targets remain pending and every result is still from simulated units. No code changed, so the {len(missed)} missed targets ({', '.join(missed)}) remain missed; that includes the keyword-based request screen and output check behind the safety and grounding gates.</p>"""

src = M3_BUILD.read_text(encoding="utf-8")


def swap(old: str, new: str) -> None:
    global src
    assert src.count(old) == 1, (src.count(old), old[:60])
    src = src.replace(old, new)


swap("<title>Differential - M3 Prototype</title>", "<title>Differential - M5 Final design document</title>")
swap("MILESTONE 3 · PROTOTYPE · TRACK A: BUILD", "MILESTONE 5 · CAPSTONE · TRACK A: BUILD")
swap("<h1>Differential: the working prototype, how to run it, and what it measured</h1>",
     "<h1>Differential: the final system, its recorded demonstration, and what it measured</h1>")
swap("November 2026 · Code: github.com/jamesharkins/prv201, branch <code>main</code>, tag <code>m3-ready</code>",
     "December 2026 · Code: github.com/jamesharkins/prv201, branch <code>main</code>, tag <code>m5-ready</code>")
swap("Part 1 of 1 — Prototype, results against the locked targets, and changes from M2",
     "Part 1 of 1 — Final design document: the system, results against the locked targets, and changes since M3")
swap("{summary}\n{terms}", "{summary}\n{M5_UPDATE}\n{terms}")
swap("Differential · M3 · page", "Differential · M5 · page")
swap("<p><b>Next, to M5.</b> In order", "<p><b>Next.</b> In order")
swap('peer-team attack prompts", "Unchanged"]',
     'peer-team attack prompts", "<b>Not done at M5.</b> Still pending; see “What is new since M3”"]')
swap("every commit on <code>main</code> except the initial one is Claude’s",
     "the commits on <code>main</code> after the initial one are Claude’s or co-written with Claude")
swap("(the hardware and the technician study at M5)", "(the hardware and the technician study, both deferred)")
chrome = shutil.which("google-chrome") or shutil.which("chromium")
if chrome:  # use the system browser when Playwright's own is not installed
    swap("b = p.chromium.launch()", f"b = p.chromium.launch(executable_path={chrome!r})")

sys.argv = [str(M3_BUILD), str(REPO), str(OUT_PDF), *sys.argv[3:]]
OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
exec(compile(src, str(M3_BUILD), "exec"), {"__name__": "__main__", "__file__": str(M3_BUILD), "M5_UPDATE": M5_UPDATE})
