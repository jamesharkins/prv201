"""Fit Differential's engine for the Mark X power section (same steps as ``make fit``).

1. Hazard map from the training draws (eval/hv_audit.py's audit, unchanged).
2. Generative model (per-hypothesis GMMs) on the training draws.
3. Ambiguity groups from confusion on the validation draws.
4. "No single fault fits" threshold for sessions without a complaint: the largest
   offset that flags at most 5 % of single-fault validation units, among those that
   flag the most unmodeled_val units (eval/recalibrate_unmodeled.py's rule; grid of
   eval/train.py's offsets).
No complaint model is fitted: the Mark X model has no signal path, so the engine runs
from a uniform prior (the project's "engine_gen" system).

Usage: python -m experiments.mark_x.fit
"""

from __future__ import annotations

import json
import time

import numpy as np

# isort: off
# The experiment registers its circuit on import: it must come before Differential.
from experiments.mark_x import ext
from experiments.mark_x.ext import HV_MAP_PATH, MODELS_DIR, MX

from differential.circuits.library import get_circuit
from differential.config import n_workers
from differential.engine.ambiguity import build_groups
from differential.engine.bundle import EngineBundle
from differential.engine.data import build_engine_data
from differential.engine.generative import GenerativeModel
from differential.engine.session import DiagnosisSession
from differential.instruments.simulated import noise_seed
from differential.sim.faults import parse_fault_id
from differential.sim.measurement import simulate_lift, simulate_reading
from differential.sim.montecarlo import load_dataset
# isort: on

OFFSETS = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0]
FPR_BUDGET = 0.05
N_NEG = 400


def run_unit(bundle: EngineBundle, row, case_id: str) -> int:  # type: ignore[no-untyped-def]
    truth_refs = {parse_fault_id(f).ref for f in str(row["hypothesis"]).split("+")}

    def measure(o):  # type: ignore[no-untyped-def]
        rng = np.random.default_rng(noise_seed(case_id, o.key))
        if o.is_lift:
            return float(simulate_lift(o.ref in truth_refs, rng))
        return simulate_reading(o.kind, float(row[o.key]), rng, float(row["fundamental"]))

    s = DiagnosisSession(bundle, seed=noise_seed(case_id, "policy") % (2**31))
    return s.run(measure).top_group


def main() -> None:
    import eval.hv_audit as hv_audit

    t0 = time.time()
    HV_MAP_PATH.parent.mkdir(parents=True, exist_ok=True)
    hv = hv_audit.audit(MX)
    HV_MAP_PATH.write_text(json.dumps(hv, indent=2, sort_keys=True))

    circ = get_circuit(MX)
    tr_df, va_df = load_dataset(MX, "train"), load_dataset(MX, "val")
    unmod = load_dataset(MX, "unmodeled_val")
    tr, va = build_engine_data(MX, tr_df), build_engine_data(MX, va_df)
    gen = GenerativeModel.fit(tr, workers=n_workers())
    groups = build_groups(gen, va, per_hyp=40)
    bundle = EngineBundle(circ, gen, groups)

    neg = va_df[(va_df.hypothesis != "healthy") & va_df.ok].sample(N_NEG, random_state=1)
    pos = unmod[unmod.ok]
    grid = []
    for off in OFFSETS:
        gen.unmod_offset = off
        gen.unmod_offset_nocomplaint = off
        fp = sum(run_unit(bundle, r, f"mxval-{i}") == -1 for i, (_, r) in enumerate(neg.iterrows()))
        tp = sum(run_unit(bundle, r, f"mxunmod-{i}") == -1 for i, (_, r) in enumerate(pos.iterrows()))
        grid.append({"offset": off, "fpr": fp / len(neg), "tpr": tp / len(pos)})
        print(grid[-1], flush=True)
    def evaluate(off: float) -> dict[str, float]:
        gen.unmod_offset = gen.unmod_offset_nocomplaint = off
        fp = sum(run_unit(bundle, r, f"mxval-{i}") == -1 for i, (_, r) in enumerate(neg.iterrows()))
        tp = sum(run_unit(bundle, r, f"mxunmod-{i}") == -1 for i, (_, r) in enumerate(pos.iterrows()))
        out = {"offset": round(off, 2), "fpr": fp / len(neg), "tpr": tp / len(pos)}
        print(out, flush=True)
        return out

    # Both rates rise with the offset: bisect between the largest feasible grid point and
    # the next one to 0.1 (eval/recalibrate_unmodeled.py's search).
    feas = [g for g in grid if g["fpr"] <= FPR_BUDGET]
    if feas:
        lo = max(g["offset"] for g in feas)
        above = [g["offset"] for g in grid if g["offset"] > lo]
        hi = min(above) if above else lo
        while hi - lo > 0.1 + 1e-9:
            mid = round((lo + hi) / 2, 2)
            g = evaluate(mid)
            grid.append(g)
            if g["fpr"] <= FPR_BUDGET:
                lo = mid
            else:
                hi = mid
    ok = [g for g in grid if g["fpr"] <= FPR_BUDGET]
    best = max(ok, key=lambda g: (g["tpr"], g["offset"])) if ok else min(grid, key=lambda g: g["fpr"])
    gen.unmod_offset = gen.unmod_offset_nocomplaint = float(best["offset"])

    bundle.meta = {
        "circuit": MX,
        "train_rows": len(tr.X),
        "val_rows": len(va.X),
        "hypotheses": len(gen.hypotheses),
        "groups": int(groups.n_groups),
        "nontrivial_groups": groups.nontrivial(),
        "unmodeled_calibration": {"chosen": best, "grid": grid, "negatives": N_NEG,
                                  "positives": len(pos), "fpr_budget": FPR_BUDGET},
        "experiment_signature": ext.source_signature(),
        "seconds": round(time.time() - t0, 1),
    }
    d = bundle.save(MODELS_DIR)
    print(json.dumps({k: v for k, v in bundle.meta.items() if k != "unmodeled_calibration"},
                     indent=1, default=str))
    print("chosen offset", best, "->", d)


if __name__ == "__main__":
    main()
