"""Score Differential on held-out Mark X units (eval/harness.py's run_one, unchanged).

Systems: the engine alone from a uniform prior ("engine_gen": expected information per
effort point, generative likelihood) and two scripted baselines from the project, the
half-split procedure and the fixed troubleshooting chart. Instrument noise is seeded per
(unit, measurement), so every system sees the same reading for the same measurement.

Scoring, as in the project: "correct" means the group named at the stop holds the true
fault. Because the Mark X groups put the EL84 faults together with "healthy" (supply
readings barely see one weak or gassy EL84 on a shared cathode resistor), the summary
also reports "named": correct and the named group does not contain "healthy", and, over
faulty units, "right part": the named group holds a fault on the faulty part and not
"healthy" (the part a technician would replace, whatever its failure mode).

Usage: python -m experiments.mark_x.evaluate --split val|test|test_aged|test_small
       [--limit N]   (val is the development split; the test splits are scored once)
Writes data/experiments/mark_x/runs/<system>__<split>.parquet and results/<split>.json.
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

# isort: off
# The experiment registers its circuit on import: it must come before Differential.
from experiments.mark_x import ext
from experiments.mark_x.ext import DATA_ROOT, MX

from differential.config import n_workers
from differential.engine.bundle import load_bundle
from differential.sim.montecarlo import load_dataset
from eval.harness import SYSTEMS, run_one
# isort: on

SYSTEM_NAMES = ("engine_gen", "half_split", "fixed_order")
RUNS = DATA_ROOT / "runs"
RESULTS = DATA_ROOT / "results"


def case_rows(split: str, limit: int | None) -> list[dict]:
    df = load_dataset(MX, split)
    df = df[df.ok].reset_index(drop=True)
    if limit is not None:
        df = df.groupby("hypothesis", sort=False).head(limit).reset_index(drop=True)
    rows = df.to_dict("records")
    for r in rows:
        r["case_id"] = f"mx-{split}-{r['hypothesis']}-{int(r['draw']):04d}"
    return rows


def _job(args):  # type: ignore[no-untyped-def]
    return run_one(args)


def summarize(runs: pd.DataFrame, bundle) -> dict:  # type: ignore[no-untyped-def]
    healthy_group = int(bundle.groups.group_of[bundle.hypotheses.index("healthy")])
    refs_of = {g: {h.split(":")[0] for h in bundle.groups.members(g) if ":" in h}
               for g in range(bundle.groups.n_groups)}

    def right_part(r) -> bool:  # type: ignore[no-untyped-def]
        return (r.top_group >= 0 and r.top_group != healthy_group
                and str(r.truth).split(":")[0] in refs_of[int(r.top_group)])

    out = {}
    for name, r in runs.groupby("system", sort=False):
        single = r[r.single_fault]
        faulty = single[single.truth != "healthy"]
        named = single.correct & (single.top_group != healthy_group)
        per = {}
        for t, g in single.groupby("truth", sort=False):
            gn = g.correct & (g.top_group != healthy_group)
            per[t] = {"n": len(g), "correct": round(float(g.correct.mean()), 4),
                      "named": round(float(gn.mean()), 4),
                      "right_part": round(float(g.apply(right_part, axis=1).mean()), 4),
                      "effort": round(float(g.cost.mean()), 2),
                      "verdicts": g.top_hypothesis.value_counts().head(4).to_dict()}
        out[name] = {
            "n": len(r),
            "correct": round(float(single.correct.mean()), 4) if len(single) else None,
            "named": round(float(named.mean()), 4) if len(single) else None,
            "right_part": (round(float(faulty.apply(right_part, axis=1).mean()), 4)
                           if len(faulty) else None),
            "unmodeled_flag": round(float((r.top_group == -1).mean()), 4),
            "mean_effort": round(float(r.cost.mean()), 2),
            "mean_steps": round(float(r.steps.mean()), 2),
            "per_fault": per,
            "verdicts": r.top_hypothesis.value_counts().head(8).to_dict() if not len(single) else {},
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--systems", default=",".join(SYSTEM_NAMES))
    args = ap.parse_args()
    bundle = load_bundle(MX)
    rows = case_rows(args.split, args.limit)
    jobs = [(SYSTEMS[s], MX, row, {}) for s in args.systems.split(",") for row in rows]
    with ProcessPoolExecutor(max_workers=n_workers()) as pool:
        res = list(pool.map(_job, jobs, chunksize=8))
    runs = pd.DataFrame(res)
    RUNS.mkdir(parents=True, exist_ok=True)
    tag = args.split + ("" if args.limit is None else f"__{args.limit}")
    runs.to_parquet(RUNS / f"{tag}.parquet", index=False)
    summary = {"split": args.split, "limit": args.limit, "units": len(rows),
               "experiment_signature": ext.source_signature(),
               "unmodeled_offset": float(bundle.gen.unmod_offset_nocomplaint),
               "systems": summarize(runs, bundle)}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"{tag}.json").write_text(json.dumps(summary, indent=1, default=str))
    for name, s in summary["systems"].items():
        print(name, {k: v for k, v in s.items() if k not in ("per_fault",)})
    if "engine_gen" in summary["systems"]:
        for t, v in summary["systems"]["engine_gen"]["per_fault"].items():
            print(f"  {t:20s} {v}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
