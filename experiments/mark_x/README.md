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

## Results (test splits, scored once)

From `data/experiments/mark_x/results/{test,test_aged,test_small}.json`. The brackets are
95 % Wilson intervals. Effort is in the project's points: every reading here costs 3
(DC) or 5 (ripple), and a lift costs 10 or 12, because the unvalidated model makes
every point high voltage.

| Units | System | Correct | Mean effort |
|---|---|---|---|
| `test`: 1,440 as-new | Differential (engine only) | 95.0 % [93.7, 96.0] | 15.3 |
| | half-split procedure | 92.4 % [90.9, 93.7] | 18.8 |
| | fixed troubleshooting chart | 92.4 % [90.9, 93.7] | 19.6 |
| `test_aged`: 1,440 aged | Differential (engine only) | 91.3 % [89.8, 92.7] | 16.2 |
| | half-split procedure | 90.5 % [88.9, 91.9] | 19.2 |
| | fixed troubleshooting chart | 90.6 % [88.9, 92.0] | 19.9 |

On both splits, the engine's effort is 0.81x and 0.84x that of the half-split
procedure. That is a smaller gain than on the six locked circuits, because a
supply with three test points, all at the same cost, leaves little to optimise.

**Leaky cans**, with 200 units each:

| Fault | As-new: correct | Aged: correct | Aged: right part | Aged: mean effort |
|---|---|---|---|---|
| C1:leaky (50 uF reservoir) | 94.0 % [89.8, 96.5] | 92.0 % [87.4, 95.0] | 96.5 % | 22.5 |
| C2:leaky (30 uF filter) | 98.0 % [95.0, 99.2] | 92.0 % [87.4, 95.0] | 92.0 % | 18.9 |

A reservoir leak needs a lift-and-leakage test in about half the aged units. A filter
leak is mostly found from the three DC readings, because its current flows through
the 4.7k dropper.

**Small reservoir leaks** (`test_small`, 100 aged units leaking about 4 to 20 mA, out
of catalog):
* 71 were named "C1 leaky" anyway, after lifting the can;
* 16 were called healthy;
* 10 went to an EL84 fault or C1 losing capacitance;
* 1 was flagged as fitting no single fault.

**Weak spots, reported plainly:**
* Dead-short filter sections are often flagged "no single fault fits" instead of being
  named. C1:short is named in 50 % of as-new and 22.5 % of aged units, C2:short in
  65 % and 65 %. With the supply collapsed, the readings sit near 0 V and spread over
  two decades. In a real amplifier the fuse would also blow, and the fuse is outside
  the model.
* A weak EL84 cannot be told apart from a healthy amplifier by supply readings. Its
  group includes "no fault", so it is never named ("named" 0 %); a tube tester finds it.
* A gassy EL84 is named in about 80 % of units, but which of the two tubes it is often
  stays open.

## The pitch run

The pre-registered unit is `mx-test_aged-C1:leaky-0000`: an aged unit whose reservoir
leaks through 16.4k (about 22 mA at B+1), with the mains 4.6 % high.

| Step | Reading | Effort points | Leader after the step |
|---|---|---|---|
| 1 | B+2 DC: 319.5 V | 3 | V3/V4 excess current, 23 % |
| 2 | B+1 DC: 362.2 V | 3 | C1 leaky, 23 % |
| 3 | B+1 ripple: 5.46 V | 5 | C1 leaky, 70 % |
| 4 | B+2 ripple: 71.1 mV | 5 | C1 leaky, 60 % |
| 5 | EL84 cathodes: 9.73 V | 3 | C1 leaky, 73 % |
| 6 | Lift C1: out of tolerance | 12 | **C1 leaky, 96.4 %** |

That is 31 effort points in total, and the run stops "confident". The sequence is the
scored run's, and the offline agent, driven as in `eval/agent_eval.py`, took the same
six steps. Its transcript, with the bring-up, discharge and owner-approval gates, and
its repair ticket are in `data/experiments/mark_x/record/`.

The C2 alternative (`record.py --fault C2:leaky`) took three DC readings, 9 effort
points, and reached "C2 leaky" at 94.7 %.

## A fix found on the way

For an unvalidated model, the agent's high-voltage warning used to call a point that
sits at B+ "normally low". That was harmless for the six locked circuits, which are
all validated, but wrong here. `differential/agent/tools.py` now states the model's
normal voltage when it is high, and otherwise says that every point is treated as high
voltage because the model is unchecked. `tests/test_safety.py` and `tests/test_agent.py`
pass.

## Real readings

The model was calibrated, not validated. The first independent check would be readings
from the real amplifier: B+1, B+2 and the EL84 cathodes at the schematic's points,
taken hands-off with a meter rated for 600 V.
