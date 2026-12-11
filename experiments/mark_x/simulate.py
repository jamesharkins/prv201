"""Monte Carlo simulation of the Mark X power section (same protocol as ``make sim``).

Splits (seed streams distinct by construction: circuit index 6, the project's split
indices):
  train          400 draws per catalog hypothesis (every second draw an aged unit)
  val            100 draws per hypothesis
  test           held-out as-new units: 40 per single fault, 200 for each leaky filter
                 section (C1:leaky, C2:leaky); scored once, after the model is final
  test_aged      the same counts from the aged-unit stream (every part drifted the way
                 parts age before the fault, as in the project's test_aged): a 1960s amp
  test_small     100 held-out aged units whose reservoir (C1) leaks less than the
                 catalogued fault (about 4 to 20 mA, out of catalog), from the test_aged
                 stream under their own hypothesis index
  unmodeled_val  80 units outside the single-fault catalog (70 % double faults on two
                 parts, 30 % a passive part of the wrong value) for the "no single fault
                 fits" threshold

Usage: python -m experiments.mark_x.simulate [--splits train,val,test,unmodeled_val]
"""

from __future__ import annotations

import argparse
import json
import logging
import time

import numpy as np

# isort: off
# The experiment registers its circuit on import: it must come before Differential.
from experiments.mark_x import ext
from experiments.mark_x.ext import MX, SIM_DIR

from differential.circuits.library import get_circuit
from differential.sim.faults import fault_catalog, parse_fault_id
from differential.sim.montecarlo import (
    BASE_SEED,
    CASE_INDEX_BASE,
    SPLIT_INDEX,
    Job,
    catalog_jobs,
    run_jobs,
    save_dataset,
    summarise,
)
from differential.sim.runner import ngspice_version
# isort: on

N_TRAIN, N_VAL, N_TEST, N_TEST_LEAKY, N_UNMOD = 400, 100, 40, 200, 80
LEAKY = ("C1:leaky", "C2:leaky")


def test_jobs(split: str = "test") -> list[Job]:
    cat = fault_catalog(get_circuit(MX))
    jobs = []
    for i, f in enumerate(cat):
        if f.is_healthy:
            continue
        n = N_TEST_LEAKY if f.id in LEAKY else N_TEST
        for start in range(0, n, 50):
            jobs.append(Job(MX, split, f.id, i, tuple(range(start, min(n, start + 50))), False))
    return jobs


def small_leak_jobs() -> list[Job]:
    return [Job(MX, "test_aged", "C1:leaky_small", CASE_INDEX_BASE + 50_000,
                tuple(range(s, s + 50)), False) for s in (0, 50)]


def unmodeled_hypotheses() -> list[str]:
    """Double faults on two different parts (neither the dead-rectifier fault, which hides
    any second fault) and passive parts of the wrong value, from their own seed."""
    c = get_circuit(MX)
    singles = [f.id for f in fault_catalog(c) if not f.is_healthy and f.id != "V5:heater_open"]
    passive = [p.ref for p in c.components if p.kind in ("resistor", "electrolytic")]
    out = []
    for i in range(N_UNMOD):
        rng = np.random.default_rng([BASE_SEED, 77, SPLIT_INDEX["unmodeled_val"], 6, i])
        if rng.uniform() < 0.7:
            while True:
                a, b = rng.choice(len(singles), size=2, replace=False)
                fa, fb = parse_fault_id(singles[a]), parse_fault_id(singles[b])
                if fa.ref != fb.ref:
                    out.append(f"{fa.id}+{fb.id}")
                    break
        else:
            ref = passive[int(rng.integers(len(passive)))]
            factor = [4.0, 0.25, 5.0, 0.2][int(rng.integers(4))]
            out.append(f"{ref}:value_x{factor:g}")
    return out


def unmodeled_jobs() -> list[Job]:
    return [Job(MX, "unmodeled_val", h, CASE_INDEX_BASE + i, (i,), False)
            for i, h in enumerate(unmodeled_hypotheses())]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="train,val,test,unmodeled_val")
    args = ap.parse_args()
    manifest_path = SIM_DIR / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"datasets": {}}
    for split in args.splits.split(","):
        t0 = time.time()
        if split == "train":
            jobs = [Job(j.circuit_id, j.split, j.hypothesis, j.hyp_index, j.draws, False)
                    for j in catalog_jobs(MX, "train", N_TRAIN)]
        elif split == "val":
            jobs = [Job(j.circuit_id, j.split, j.hypothesis, j.hyp_index, j.draws, False)
                    for j in catalog_jobs(MX, "val", N_VAL)]
        elif split in ("test", "test_aged"):
            jobs = test_jobs(split)
        elif split == "unmodeled_val":
            jobs = unmodeled_jobs()
        elif split == "test_small":
            jobs = small_leak_jobs()
            df, fails = run_jobs(jobs, tag=f"{MX}__{split}")
            path = save_dataset(df, MX, split)
            manifest["datasets"][f"{MX}__{split}"] = {**summarise(df), "failures": len(fails)}
            print(split, manifest["datasets"][f"{MX}__{split}"], path, flush=True)
            continue
        else:
            raise SystemExit(f"unknown split {split}")
        df, fails = run_jobs(jobs, tag=f"{MX}__{split}")
        path = save_dataset(df, MX, split)
        manifest["datasets"][f"{MX}__{split}"] = {**summarise(df), "failures": len(fails),
                                                  "seconds": round(time.time() - t0, 1)}
        print(split, manifest["datasets"][f"{MX}__{split}"], path, flush=True)
    manifest.update({"ngspice_version": ngspice_version(), "base_seed": BASE_SEED,
                     "circuit_index": 6, "experiment_signature": ext.source_signature()})
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
