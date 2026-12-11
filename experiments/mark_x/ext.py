"""Register the Gregory Mark X power section with Differential, in this process only.

This experiment runs the unchanged simulation, training and diagnosis code on one more
circuit. Nothing under ``differential/`` or ``circuits/`` is edited: the locked circuits,
their simulation signatures and their fitted models stay exactly as they were. Instead,
``install()`` (called on import, before any simulation or engine module is imported)
rebinds a few module attributes so that, in this process:

* the circuit library also knows ``mark_x_psu`` (its own seed stream, circuit index 6);
* the Mark X catalog adds ``leaky`` to the electrolytic modes (DC leakage through the
  can: a resistor across the section, 10k to 20k, about 20 to 39 mA at B+1) and two tube
  kinds, ``rectifier_tube`` (low emission, heater open) and ``pentode`` (low emission,
  excess current from a grid running positive);
* draws for the Mark X come from this module's tolerance and fault code (below);
* simulations, models and the hazard map live under ``data/experiments/mark_x/``;
* the simulation signature also covers this file and the circuit's netlist and sidecar,
  so a checkpoint made before a model change is discarded (standing rule 9).

Every other circuit falls through to the original functions unchanged.
"""

from __future__ import annotations

import hashlib
import json
import sys
from functools import cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CIRCUIT_YAML = HERE / "circuit" / "mark_x_psu.yaml"
MX = "mark_x_psu"
_GUARD = ("differential.sim.montecarlo", "differential.sim.builder", "differential.engine.data",
          "differential.engine.bundle")

# ---- tolerance and fault parameters (documented in README.md) ----------------
RS_NOM = 722.0  # rectifier source resistance (EZ81 + winding), calibrated
RS_SPREAD = (0.85, 1.18)  # healthy unit-to-unit spread (log-uniform)
K_NOM = 2.904e-3  # EL84 constant, calibrated (A / V^1.5)
K_SPREAD = (0.80, 1.25)  # healthy emission spread, as for the triodes (log-uniform)
MU_NOM = 19.0  # EL84 grid-screen amplification factor (datasheet)
RPRE_NOM, RPRE_TOL = 139e3, 0.20  # lumped preamp load, calibrated; +-20 %
ROT_NOM, ROT_SPREAD = 75.0, (0.8, 1.2)  # output transformer CT-to-plates, assumed
MAINS_TOL = 0.05
LEAK_OHMS = (10e3, 20e3)  # leaky electrolytic: resistance across the section (README: why)
LEAK_SMALL_OHMS = (20e3, 100e3)  # out-of-catalog small leak (test stress set only)
RECT_WEAK = (1.8, 3.5)  # low-emission rectifier: source resistance x this
TUBE_WEAK = (0.3, 0.6)  # low-emission EL84: K x this (as for the triodes)
GRID_POSITIVE_V = (1.5, 6.0)  # gassy EL84: grid pulled positive through its 1M
AGE_RECT = (1.0, 1.3)  # aged rectifier: source resistance x this
AGE_TUBE = (0.70, 1.00)  # aged EL84: emission x this (as for the triodes)

MX_MODE_LABELS = {
    "leaky": "leaky (DC leakage current through the can)",
    "leaky_small": "slightly leaky (out of catalog: under about 20 mA)",
    "excess_current": "drawing excess current (grid running positive)",
    "low_emission": "low emission (worn)",
    "heater_open": "heater open (no conduction)",
}

DATA_ROOT = Path(__file__).resolve().parents[2] / "data" / "experiments" / "mark_x"
SIM_DIR = DATA_ROOT / "sim"
MODELS_DIR = DATA_ROOT / "models"
HV_MAP_PATH = DATA_ROOT / "hv_map.json"

_installed = False


def source_signature() -> str:
    """Hash of everything this experiment adds to a simulated row (rule 9)."""
    h = hashlib.sha256()
    for p in (Path(__file__), CIRCUIT_YAML, CIRCUIT_YAML.with_suffix(".cir")):
        h.update(p.read_bytes())
    return h.hexdigest()


def install() -> None:
    global _installed
    if _installed:
        return
    already = [m for m in _GUARD if m in sys.modules]
    if already:
        raise RuntimeError(f"import experiments.mark_x.ext before {already}")

    from differential import config
    from differential.circuits import library
    from differential.circuits.model import load_circuit
    from differential.sim import draws, faults

    config.SIM_DIR = SIM_DIR
    config.MODELS_DIR = MODELS_DIR

    orig_get = library.get_circuit

    @cache
    def get_circuit(circuit_id: str):  # type: ignore[no-untyped-def]
        if circuit_id == MX:
            return load_circuit(CIRCUIT_YAML)
        return orig_get(circuit_id)

    library.get_circuit = get_circuit
    library.CIRCUIT_IDS = (*library.CIRCUIT_IDS, MX)

    modes = dict(faults.FAULT_MODES)
    mx_modes = {
        "resistor": modes["resistor"],
        "electrolytic": (*modes["electrolytic"], "leaky"),
        "rectifier_tube": ("low_emission", "heater_open"),
        "pentode": ("low_emission", "excess_current"),
    }
    orig_catalog = faults.fault_catalog

    def fault_catalog(circuit):  # type: ignore[no-untyped-def]
        if circuit.id != MX:
            return orig_catalog(circuit)
        out = [faults.HEALTHY_FAULT]
        for comp in circuit.components:
            out += [faults.Fault(comp.ref, m) for m in mx_modes[comp.kind]]
        return out

    faults.fault_catalog = fault_catalog
    for k, v in MX_MODE_LABELS.items():
        faults.MODE_LABELS.setdefault(k, v)
    faults.MODE_TYPE.setdefault("leaky", "leakage")
    faults.MODE_TYPE.setdefault("excess_current", "degradation")

    orig_healthy, orig_age, orig_apply = draws.healthy_draw, draws.age_draw, draws.apply_fault
    orig_edits = draws.structural_edits
    draws.healthy_draw = lambda c, rng, tol_scale=1.0: (
        mx_healthy(c, rng, tol_scale) if c.id == MX else orig_healthy(c, rng, tol_scale))
    draws.age_draw = lambda c, d, rng: mx_age(c, d, rng) if c.id == MX else orig_age(c, d, rng)
    draws.apply_fault = lambda c, d, f, rng: (
        mx_fault(c, d, f, rng) if c.id == MX else orig_apply(c, d, f, rng))
    draws.structural_edits = lambda c, f: (
        mx_edits(c, f) if c.id == MX else orig_edits(c, f))

    # Simulation signature: also hash this experiment's code and circuit files.
    from differential.sim import montecarlo

    orig_sig = montecarlo.simulation_signature
    montecarlo.simulation_signature = lambda ids: hashlib.sha256(
        (orig_sig(ids) + source_signature()).encode()).hexdigest()

    # Hazard map: the locked map plus this circuit's (eval/hv_audit.py logic, see fit.py).
    from differential.safety import hazards

    orig_map = hazards._map

    @cache
    def _map():  # type: ignore[no-untyped-def]
        m = dict(orig_map())
        if HV_MAP_PATH.exists():
            m[MX] = json.loads(HV_MAP_PATH.read_text())
        return m

    hazards._map = _map
    _installed = True


# ---------------------------------------------------------------------------
# Draws for the Mark X (the project's conventions: draws.py, ADR-006, ADR-032)
# ---------------------------------------------------------------------------


def _draws():  # type: ignore[no-untyped-def]
    from differential.sim import draws

    return draws


def mx_healthy(circuit, rng: np.random.Generator, tol_scale: float = 1.0):  # type: ignore[no-untyped-def]
    D = _draws()
    s = tol_scale
    d = D.Draw()
    net = circuit.netlist
    for comp in circuit.components:
        if comp.kind in ("resistor", "electrolytic"):
            tol = comp.tolerance * s
            val = comp.nominal * (1.0 + D._trunc_normal(rng, tol / 2, tol))
            d.alters[comp.main_element] = val
            d.lift[comp.ref] = val
            if comp.kind == "electrolytic":
                esr_el = comp.elements["esr"]
                d.alters[esr_el] = net.element(esr_el).numeric_value * float(rng.uniform(0.4, 1.0))
        elif comp.kind == "rectifier_tube":
            rs = RS_NOM * D._log_uniform(rng, *D._widen(*RS_SPREAD, s))
            d.alters[comp.params["rs"]] = rs
            d.alters[comp.params["run"]] = 1.0
            d.lift[comp.ref] = RS_NOM / rs  # relative emission on a tube tester
        elif comp.kind == "pentode":
            k = K_NOM * D._log_uniform(rng, *D._widen(*K_SPREAD, s))
            mu_lo, mu_hi = (0.9, 1.1) if s == 1.0 else (1 - 0.1 * s, 1 + 0.1 * s)
            d.alters[comp.params["k"]] = k
            d.alters[comp.params["mu"]] = MU_NOM * float(rng.uniform(mu_lo, mu_hi))
            d.alters[comp.params["g"]] = 0.0
            d.lift[comp.ref] = k / K_NOM
        else:
            raise ValueError(f"unknown kind {comp.kind}")
    tol = RPRE_TOL * s
    d.alters["RPRE"] = RPRE_NOM * (1.0 + D._trunc_normal(rng, tol / 2, tol))
    d.alters["ROT"] = ROT_NOM * float(rng.uniform(*ROT_SPREAD))
    mains = 1.0 + float(rng.uniform(-MAINS_TOL * s, MAINS_TOL * s))
    d.severity["mains_factor"] = mains
    for rect in circuit.hum.rectifiers:
        d.alters[rect.pk_source] = rect.pk_nominal * mains
    _sync(circuit, d)
    return d


def mx_age(circuit, d, rng: np.random.Generator):  # type: ignore[no-untyped-def]
    D = _draws()
    for comp in circuit.components:
        if comp.kind == "electrolytic":
            d.alters[comp.main_element] *= float(rng.uniform(*D.AGE_ELECTROLYTIC_C))
            d.lift[comp.ref] = d.alters[comp.main_element]
            esr_el = comp.elements["esr"]
            d.alters[esr_el] *= D._log_uniform(rng, *D.AGE_ELECTROLYTIC_ESR)
        elif comp.kind == "resistor":
            d.alters[comp.main_element] *= float(rng.uniform(*D.AGE_RESISTOR))
            d.lift[comp.ref] = d.alters[comp.main_element]
        elif comp.kind == "rectifier_tube":
            k = float(rng.uniform(*AGE_RECT))
            d.alters[comp.params["rs"]] *= k
            d.lift[comp.ref] /= k
        elif comp.kind == "pentode":
            k = float(rng.uniform(*AGE_TUBE))
            d.alters[comp.params["k"]] *= k
            d.lift[comp.ref] *= k
    d.severity["aged"] = 1.0
    _sync(circuit, d)
    return d


def mx_fault(circuit, d, fault, rng: np.random.Generator):  # type: ignore[no-untyped-def]
    D = _draws()
    if fault.is_healthy:
        _sync(circuit, d)
        return d
    comp = circuit.component(fault.ref)
    mode = fault.mode
    if comp.kind in ("resistor", "electrolytic") and mode not in ("leaky", "leaky_small"):
        _ORIG_APPLY(circuit, d, fault, rng)  # the project's own resistor/capacitor modes
    elif mode in ("leaky", "leaky_small"):
        r = D._log_uniform(rng, *(LEAK_OHMS if mode == "leaky" else LEAK_SMALL_OHMS))
        d.severity["leak_ohms"] = r
        d.alters[f"RFLT_{comp.ref}"] = r
        d.lift[comp.ref] = -2.0  # fails a leakage test at working voltage
    elif comp.kind == "rectifier_tube":
        if mode == "low_emission":
            k = float(rng.uniform(*RECT_WEAK))
            d.severity["rs_factor"] = k
            d.alters[comp.params["rs"]] *= k
            d.lift[comp.ref] /= k
        elif mode == "heater_open":
            d.alters[comp.params["run"]] = 0.0
            d.lift[comp.ref] = 0.0
    elif comp.kind == "pentode":
        if mode == "low_emission":
            k = float(rng.uniform(*TUBE_WEAK))
            d.severity["emission"] = k
            d.alters[comp.params["k"]] *= k
            d.lift[comp.ref] *= k
        elif mode == "excess_current":
            v = float(rng.uniform(*GRID_POSITIVE_V))
            d.severity["grid_v"] = v
            d.alters[comp.params["g"]] = v
            d.lift[comp.ref] = -2.0  # gassy on a tube tester
    else:
        raise ValueError(f"unsupported fault {fault.id}")
    _sync(circuit, d)
    return d


def mx_edits(circuit, fault):  # type: ignore[no-untyped-def]
    D = _draws()
    if fault.is_healthy:
        return []
    comp = circuit.component(fault.ref)
    if comp.kind == "electrolytic" and fault.mode in ("short", "leaky", "leaky_small"):
        net = circuit.netlist
        a = net.element(comp.main_element).nodes[0]
        b = net.element(comp.elements["esr"]).nodes[1]
        return [D.StructuralEdit(f"RFLT_{comp.ref}", a, b, 1.0 if fault.mode == "short" else 1e5)]
    return []


def _sync(circuit, d) -> None:  # type: ignore[no-untyped-def]
    for rect in circuit.hum.rectifiers:
        d.alters[rect.cres_source] = d.alters[circuit.component(rect.reservoir).main_element]


def _original_apply():  # type: ignore[no-untyped-def]
    from differential.sim import draws

    return draws.apply_fault


_ORIG_APPLY = _original_apply()  # captured before install() rebinds it
install()
