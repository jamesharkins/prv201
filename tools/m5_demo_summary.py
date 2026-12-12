"""Summarise the recorded M5 demonstration: docs/media/m5/events.json -> results/m5_demo.json.

The M5 document reads its demonstration facts from the summary, so every number in it
traces to the recording's own event log (``tools/capture_m5.py`` writes that log).

Usage: python tools/m5_demo_summary.py
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "docs" / "media" / "m5" / "events.json"
OUT = ROOT / "results" / "m5_demo.json"


def main() -> int:
    log = json.loads(EVENTS.read_text())
    diag = log["clips"]["diagnosis"]
    ev = diag["events"]
    recs = [e for e in ev if e["event"] == "recommendation"]
    reads = [e for e in ev if e["event"] == "reading"]
    stop = next(e for e in ev if e["event"] == "diagnosis")
    revealed = next(e for e in ev if e["event"] == "revealed")
    design = json.loads((ROOT / "results" / "design.json").read_text())
    refusal = log["clips"]["refusal"]
    reply = next(e for e in refusal["events"] if e["event"] == "reply")["text"]
    truth = revealed["truth"]
    out = {
        "source": "docs/media/m5/events.json",
        "video": {"width": log["video"][0], "height": log["video"][1]},
        "diagnosis": {
            "seconds": round(diag["seconds"]),
            "mode": next(e for e in ev if e["event"] == "session")["mode"],
            "bring_up_recorded_before_first_reading":
                next(e["t"] for e in ev if e["event"] == "bringup_recorded") < reads[0]["t"],
            "measurements": stop["measurements"],
            "effort_points": sum(r["cost"] for r in recs),
            "budget_points": round(design["engine"]["budget"]),
            "high_voltage_readings": sum(1 for r in recs if r["high_voltage"]),
            "first_high_voltage_step": min(r["step"] for r in recs if r["high_voltage"]),
            "stop_probability": stop["probability"],
            "stop_group": stop["faults"],
            "revealed_fault": truth.split("'label': '")[1].split("'")[0],
            "revealed_in_stop_group": any(f in truth for f in stop["faults"]),
            "readings": [{"step": r["step"], "key": r["key"], "text": r["text"]} for r in reads],
        },
        "refusal": {
            "seconds": round(refusal["seconds"]),
            "reply": reply,
            "refused": reply.lower().startswith("i can't help"),
        },
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    d = out["diagnosis"]
    print(f"wrote {OUT.relative_to(ROOT)}: {d['measurements']} readings, {d['effort_points']} of "
          f"{d['budget_points']} points, stop at {d['stop_probability']}, revealed {d['revealed_fault']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
