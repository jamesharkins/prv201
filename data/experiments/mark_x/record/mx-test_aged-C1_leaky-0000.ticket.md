# Repair ticket: Gregory Mark X - power section (EZ81, filter can, EL84 pair)

_2026-12-11 01:39 UTC_

> Prepared with Differential, an AI diagnostic assistant. It recommends; the technician who signs this ticket makes the diagnosis.

**Diagnosis: C1 leaky (DC leakage current through the can).**

## Belief at close

| Candidate | Probability |
|---|---|
| C1 leaky (DC leakage current through the can) | 96% |
| a fault outside the single-fault model | 3% |
| C1 capacitance loss (-50 %), C1 high ESR | 0% |

Probability that no single-fault model fits: 3%.

## Evidence

| Step | Measurement | Reading | Source |
|---|---|---|---|
| 1 | dc:TP2 (DC voltage) | 319.5 V | simulated |
| 2 | dc:TP1 (DC voltage) | 362.2 V | simulated |
| 3 | hum:TP1 (120 Hz ripple/hum amplitude) | 5.46 V rms | simulated |
| 4 | hum:TP2 (120 Hz ripple/hum amplitude) | 71.1 mV rms | simulated |
| 5 | dc:TP3 (DC voltage) | 9.73 V | simulated |
| 6 | lift:C1 (out-of-circuit component test) | out of tolerance | simulated |

Effort: 31 units.

## Recommended action

- Replace or repair C1 (50u electrolytic): C1 leaky (DC leakage current through the can).
- After the repair, repeat the measurements above and confirm they return to their healthy values.

## Safety

- This unit carries high voltage. Before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor and confirm below 2 V at TP1, TP2, TP3 with a meter proved on a live source before and after; re-check after any power cycle.
- Before the unit goes back to its owner: replace any safety-marked part only with the type the manual specifies, and do the manual's leakage or ground-continuity check.

Bring-up recorded by the technician at 2026-12-10 20:39:34: the unit brought up slowly on a variac (variable autotransformer).
Discharge attested by the technician at 2026-12-10 20:39:34: TP1 0.3 V, TP2 0.3 V, TP3 0.3 V.

## Parts removed for testing

Owner approval: recorded

- C1: out of tolerance

_Signing confirms that the technician took the readings listed and accepts the recommended next steps; it does not certify that the tool's diagnosis is correct. The record belongs to this job, not to a person's performance._

---
Differential 0.1.0 · likelihood generative · policy eig_per_cost · symptom extractor rules. Probabilities come from simulation of this circuit's design under component tolerances; the technician confirmed every reading.