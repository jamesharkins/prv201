# Experiment: the Gregory Mark X power section

A seventh circuit for Differential, built as a separate experiment so the locked work
stays exactly as it is. The question: can the unchanged engine diagnose a leaky filter
can in a real vintage amplifier, the Gregory Mark X, from a model transcribed off its
schematic?

Nothing under `differential/`, `circuits/`, `eval/` or `results/` is edited. The locked
targets, the six circuits, their simulations, their models and every reported number
are untouched. `ext.py` registers the circuit in-process only (see its docstring), and
all data lives under `data/experiments/mark_x/`.

## The circuit

Source: the Gregory Mark X schematic and as-built chassis layout drawn by Paul Marossy
(5/22/05). Its voltage chart: B+1 392 V, B+2 to B+6 342 V, EL84 cathodes 11.9 V.

| Part | What it is | Catalogued faults |
|---|---|---|
| V5 | EZ81/6CA4 full-wave rectifier, 400-0-400 V secondary | low emission, heater open |
| C1 | 50 uF section of the filter can (B+1, reservoir) | open, short, -50 %, -90 %, high ESR, **leaky** |
| R1 | 4.7k 5 W dropping resistor | open, short, x0.5, x2, x10 |
| C2 | 30 uF section of the filter can (B+2 to B+6) | open, short, -50 %, -90 %, high ESR, **leaky** |
| R2 | 160 Ohm 5 W cathode resistor shared by both EL84s | open, short, x0.5, x2, x10 |
| V3, V4 | EL84/6BQ5 push-pull pair | low emission, excess current (grid running positive) |

That is 28 single faults plus "healthy". Test points: TP1 B+1 and TP2 B+2 (DC, and
120 Hz ripple on a scope), and TP3 the EL84 cathodes (DC). Every part can also be lifted
and tested out of circuit; for a can that means a leakage test at working voltage.

### Model boundary and assumptions

* **Rectifier.** Quasi-static capacitor-input model: the conduction angle solves the
  charging-current equation, B+1 = Vpk cos(theta) - I/(240 C1), with the resistive-load
  average as the floor when the reservoir is gone. The source resistance (EZ81 plus
  winding) lumps into one value. Ripple: a 120 Hz current of 2 x Idc injected at B+1,
  as in `circuits/psu`. With C1 open, that injection overstates the ripple, which in
  reality is capped near 0.42 x Vpk; that fault is unmistakable either way.
* **EL84 pair.** Behavioural pentodes, Ik = K (Vg2k/19 + Vg - Vk)^1.5 per tube, 11 % of
  the cathode current to the screen above a 50 V knee. Grids sit at 0 V DC (the
  tremolo is AC-coupled into the grid returns).
* **Preamp and tremolo (V1, V2).** One lumped DC load on B+2 (about 2.5 mA).
* **Output transformer.** 75 Ohm from the centre tap to the plates (assumed).
* **Out of scope.** Mains wiring, the power transformer, the fuse (a dead-shorted
  filter section would blow it in reality), the signal path and the coupling caps.
* **Calibration, not validation.** The rectifier source resistance (722 Ohm), the EL84
  constant and the preamp load are set so the healthy nominal unit reads the
  schematic's chart exactly (392.0 V, 342.0 V, 11.9 V). Three numbers fitted to three
  numbers prove nothing on their own, so the model counts as **unvalidated**. The
  safety layer therefore treats every test point as high voltage (ADR-034), and every
  DC reading costs 3 effort points, not 1. Readings from the real amplifier would be
  the first independent check.

### Tolerances (healthy units) and ageing

These follow the project's conventions (`differential/sim/draws.py`, ADR-006, ADR-039):

* Capacitors and resistors use truncated normals at their tolerances (cans +-20 %, the
  wirewound 5 W resistors +-10 %), with electrolytic ESR at 0.4 to 1.0 x the tan-delta
  limit.
* The EL84 constant varies log-uniformly from 0.8 to 1.25 x, and mu by +-10 %.
* The rectifier source resistance varies from 0.85 to 1.18 x.
* Mains varies +-5 %, the preamp load +-20 % and the transformer resistance +-20 %.

Every second training and validation unit is aged: cans lose 5 to 30 % with 1.2 to
3 x ESR, resistors drift up 0 to 10 %, EL84 emission falls to 0.70 to 1.00 x, and the
rectifier's source resistance rises 1.0 to 1.3 x.

### What "leaky" means, and what the first attempt showed

A leaky section is a resistor across the can. The first definition, 10k to 100k Ohm
(about 4 to 39 mA at B+1), put C1:leaky in the same ambiguity group as "healthy" on
the validation split.

On validation units, a reservoir leak under about 20 mA hides inside the normal spread
of the in-circuit readings. The main reason is that the EL84 current, read through a
+-10 % cathode resistor, is only known to about +-8 mA.

A heater-winding reading, added to take out the mains spread, did not change that.
It was dropped again, because the engine has no AC-volts reading type. So the
catalogued fault is now **10k to 20k Ohm, about 20 to 39 mA at B+1**: a can
dissipating 8 to 15 W, hot and failing. Smaller leaks are tested separately, as
out-of-catalog units (`test_small`), to show what the engine says about a leak it
cannot see. C2 leaks are always visible, because the leak current flows through the
4.7k dropper.

## Protocol

All development used the training and validation splits only:

1. `python -m experiments.mark_x.simulate --splits train,val,unmodeled_val`
2. `python -m experiments.mark_x.fit`
3. `python -m experiments.mark_x.evaluate --split val --limit 30`

The test splits were simulated after the model was final. They were each scored once,
with no change afterwards:

```
python -m experiments.mark_x.simulate --splits test,test_aged,test_small
python -m experiments.mark_x.evaluate --split test
python -m experiments.mark_x.evaluate --split test_aged
python -m experiments.mark_x.evaluate --split test_small --systems engine_gen
python -m experiments.mark_x.record
```

The engine runs on its own from a uniform prior (the project's `engine_gen`). The Mark X
model has no signal path, so there is no complaint model.

**Pre-registered choice of the pitch run (written before any test unit was simulated):**
Emmett's slide shows the **first aged unit with a leaky reservoir**: C1:leaky in
`test_aged`, at the lowest draw index. It is shown with whatever the engine concludes.
The `test_aged` stream is used because a 1960s amplifier is an aged unit. If the real
amplifier's leaky section turns out to be the 30 uF one, the same rule picks the first
C2:leaky unit of `test_aged` (`record.py --fault C2:leaky`). Every leaky unit is scored
and reported below, and none is hand-picked.

## Results

(Filled in from `data/experiments/mark_x/results/*.json` after the single test run.)
