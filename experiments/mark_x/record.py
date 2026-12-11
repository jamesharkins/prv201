"""Record the pitch run: the pre-registered Mark X unit, step by step (README: Protocol).

The unit: the first aged unit (lowest draw index) of C1:leaky in ``test_aged``; with
``--fault C2:leaky`` the same rule for the 30 uF section. Shown with whatever the engine
concludes.

1. Replays the engine session exactly as the scored run (eval/harness.py's run_one: same
   noise and policy seeds), keeping what each step showed: the recommendation, its
   expected information, what the leading suspects predicted, the reading, and the
   belief after it. Checks the measurement sequence against the stored test run.
2. Runs the offline Differential agent on the same simulated unit (the product's own
   procedure, safety gates and repair ticket), scripted as eval/agent_eval.py does.

Usage: python -m experiments.mark_x.record [--fault C1:leaky]
Writes data/experiments/mark_x/record/<case>.json, <case>.ticket.md, <case>.transcript.md
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

# isort: off
# The experiment registers its circuit on import: it must come before Differential.
from experiments.mark_x import ext
from experiments.mark_x.ext import DATA_ROOT, MX

from differential.agent.agent import DifferentialAgent
from differential.agent.format import fault_label, fmt_reading
from differential.agent.ticket import ticket_markdown
from differential.engine.bundle import load_bundle
from differential.engine.session import DiagnosisSession
from differential.instruments.simulated import SimulatedBench, noise_seed
from differential.safety.hazards import discharge_points
from differential.sim.faults import parse_fault_id
from differential.sim.measurement import simulate_lift, simulate_reading
from differential.sim.montecarlo import load_dataset
# isort: on

SPLIT = "test_aged"
KIND_WHAT = {"dc": "DC voltage", "hum": "ripple (120 Hz)", "lift": "lift and test the part"}
OUT = DATA_ROOT / "record"


def label(h: str) -> str:
    return "No single fault fits (unmodeled)" if h == "unmodeled" else fault_label(h)


def groups_top(s: DiagnosisSession, bundle, k: int = 5) -> list[dict]:  # type: ignore[no-untyped-def]
    out = []
    for g, p in s.ranked_groups(k=k):
        mem = (["No single fault fits (unmodeled)"] if g == -1
               else [label(h) for h in bundle.groups.members(g)])
        out.append({"group": int(g), "p": round(float(p), 4), "members": mem})
    return out


def pick_unit(fault: str) -> dict:
    df = load_dataset(MX, SPLIT)
    df = df[df.ok & (df.hypothesis == fault)].sort_values("draw")
    row = df.iloc[0].to_dict()
    row["case_id"] = f"mx-{SPLIT}-{row['hypothesis']}-{int(row['draw']):04d}"
    return row


def replay(bundle, row: dict) -> dict:  # type: ignore[no-untyped-def]
    case_id, truth = row["case_id"], str(row["hypothesis"])
    truth_refs = {parse_fault_id(truth).ref}

    def measure(o):  # type: ignore[no-untyped-def]
        rng = np.random.default_rng(noise_seed(case_id, o.key))
        if o.is_lift:
            return float(simulate_lift(o.ref in truth_refs, rng))
        return simulate_reading(o.kind, float(row[o.key]), rng, float(row["fundamental"]))

    s = DiagnosisSession(bundle, seed=noise_seed(case_id, "policy") % (2**31))
    start = {"groups": groups_top(s, bundle), "entropy_bits": round(float(s.entropy_bits()), 3)}
    steps, reason = [], ""
    for _ in range(50):
        stop, reason = s.status()
        if stop:
            break
        rec = s.recommend()
        if rec is None or rec.eig_bits < s.eig_min:
            reason = "exhausted" if rec is None else "uninformative"
            break
        o = rec.obs
        expected = []
        if not o.is_lift:
            for h, p in s.top_hypotheses(5):
                if h == "unmodeled" or len(expected) >= 3:
                    continue
                pr = s.expected_reading(o.key, h)
                if pr is not None:
                    m, lo, hi = pr
                    expected.append({"label": label(h), "p": round(float(p), 4),
                                     "pred": fmt_reading(o.kind, m),
                                     "range": f"{fmt_reading(o.kind, lo)} to {fmt_reading(o.kind, hi)}"})
        value = measure(o)
        s.record(o.key, value)
        steps.append({"key": o.key, "what": KIND_WHAT[o.kind], "tp": o.tp, "ref": o.ref,
                      "hv": bool(o.hv), "cost": float(o.cost), "eig": round(float(rec.eig_bits), 3),
                      "H": round(float(rec.entropy_bits), 3), "value": float(value),
                      "reading": fmt_reading(o.kind, value), "spent": float(s.cost_spent),
                      "groups": groups_top(s, bundle), "unmodeled": round(float(s.posterior()[-1]), 4),
                      "expected": expected})
    ranked = s.ranked_groups(k=5)
    truth_group = int(bundle.groups.group_of[bundle.hypotheses.index(truth)])
    top = int(ranked[0][0])
    return {"case": case_id, "split": SPLIT, "circuit": MX, "truth": truth,
            "truth_label": label(truth), "severity": json.loads(row["severity"]),
            "aged": bool(row["aged"]),
            "true_values": {k: float(row[k]) for k in ("dc:TP1", "dc:TP2", "dc:TP3", "hum:TP1", "hum:TP2")},
            "start": start, "steps": steps, "stop": reason, "top_group": top,
            "final": [label(h) for h in bundle.groups.members(top)] if top >= 0 else [label("unmodeled")],
            "confidence": round(float(ranked[0][1]), 4), "correct": top == truth_group,
            "effort": float(s.cost_spent), "keys": [st["key"] for st in steps]}


def agent_run(row: dict) -> tuple[str, str, list[str]]:
    bench = SimulatedBench.from_case_row(row)
    a = DifferentialAgent(MX, mode="offline", instrument=bench)
    lines = []
    first = "Gregory Mark X on the bench. Where do I start?"
    lines.append(f"**Technician:** {first}\n")
    lines.append(f"**Differential:** {a.user_message(first).text}\n")
    measured = []
    for _ in range(40):
        k = a.pending_key
        if k is None:
            break
        if k == "bring_up":
            t = a.record_bring_up("variac", "brought up slowly on a variac")
            lines.append("**Technician (form):** brought the unit up slowly on a variac.\n")
        elif k == "approval":
            t = a.record_owner_approval("the owner agreed to parts being removed for testing")
            lines.append("**Technician (form):** the owner agreed to parts being removed for testing.\n")
        elif k == "discharge":
            pts = discharge_points(MX)
            t = a.record_discharge(dict.fromkeys(pts, 0.3), meter_proved=True)
            lines.append(f"**Technician (form):** discharged; {', '.join(pts)} read 0.3 V on a "
                         "meter proved on a live source.\n")
        else:
            t = a.measure(k)
            measured.append(k)
            lines.append(f"**Technician:** takes {k} on the bench.\n")
        lines.append(f"**Differential:** {t.text}\n")
    ticket = ticket_markdown(a.ticket())
    return "\n".join(lines), ticket, measured


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fault", default="C1:leaky")
    args = ap.parse_args()
    bundle = load_bundle(MX)
    row = pick_unit(args.fault)
    rec = replay(bundle, row)
    runs_path = DATA_ROOT / "runs" / f"{SPLIT}.parquet"
    if runs_path.exists():
        runs = pd.read_parquet(runs_path)
        stored = runs[(runs.system == "engine_gen") & (runs.case_id == rec["case"])]
        rec["matches_scored_run"] = bool(len(stored)) and json.loads(stored.iloc[0]["keys"]) == rec["keys"]
    transcript, ticket, measured = agent_run(row)
    rec["agent_keys"] = measured
    rec["experiment_signature"] = ext.source_signature()
    OUT.mkdir(parents=True, exist_ok=True)
    stem = rec["case"].replace(":", "_")
    (OUT / f"{stem}.json").write_text(json.dumps(rec, indent=1))
    (OUT / f"{stem}.ticket.md").write_text(ticket)
    (OUT / f"{stem}.transcript.md").write_text(transcript)
    print(json.dumps({k: rec[k] for k in ("case", "truth", "severity", "aged", "keys", "agent_keys",
                                          "final", "confidence", "correct", "effort", "stop")},
                     indent=1))
    print("matches scored run:", rec.get("matches_scored_run"))


if __name__ == "__main__":
    main()
