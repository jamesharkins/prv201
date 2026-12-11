# Repair ticket: Gregory Mark X - power section (EZ81, filter can, EL84 pair)

_2026-12-11 01:39 UTC_

> Prepared with Differential, an AI diagnostic assistant. It recommends; the technician who signs this ticket makes the diagnosis.

**Diagnosis: C2 leaky (DC leakage current through the can).**

## Belief at close

| Candidate | Probability |
|---|---|
| C2 leaky (DC leakage current through the can) | 95% |
| a fault outside the single-fault model | 5% |
| R1 value drifted to 2x | 0% |

Probability that no single-fault model fits: 5%.

## Evidence

| Step | Measurement | Reading | Source |
|---|---|---|---|
| 1 | dc:TP2 (DC voltage) | 262.8 V | simulated |
| 2 | dc:TP1 (DC voltage) | 380.9 V | simulated |
| 3 | dc:TP3 (DC voltage) | 8.68 V | simulated |

Effort: 9 units.

## Recommended action

- Replace or repair C2 (30u electrolytic): C2 leaky (DC leakage current through the can).
- After the repair, repeat the measurements above and confirm they return to their healthy values.

## Safety

- This unit carries high voltage. Before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor and confirm below 2 V at TP1, TP2, TP3 with a meter proved on a live source before and after; re-check after any power cycle.
- Before the unit goes back to its owner: replace any safety-marked part only with the type the manual specifies, and do the manual's leakage or ground-continuity check.

Bring-up recorded by the technician at 2026-12-10 20:39:40: the unit brought up slowly on a variac (variable autotransformer).
_Signing confirms that the technician took the readings listed and accepts the recommended next steps; it does not certify that the tool's diagnosis is correct. The record belongs to this job, not to a person's performance._

---
Differential 0.1.0 · likelihood generative · policy eig_per_cost · symptom extractor rules. Probabilities come from simulation of this circuit's design under component tolerances; the technician confirmed every reading.