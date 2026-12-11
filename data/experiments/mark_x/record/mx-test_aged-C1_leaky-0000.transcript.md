**Technician:** Gregory Mark X on the bench. Where do I start?

**Differential:** I couldn't match that description to a symptom I can simulate, so I will start from an even prior over all faults.

BRING-UP FIRST: before this unit is powered for measurement, bring it up through a variac or a series-lamp (dim-bulb) current limiter and watch the lamp or the current draw: a lamp that stays bright means a short, so switch off. Record how the unit was brought up (variac, series lamp, current-limited bench supply, or already running normally before the complaint); it goes on the ticket. A variac or series lamp limits the current; it does not isolate the unit from the mains.

**Technician (form):** brought the unit up slowly on a variac.

**Differential:** Recorded on the ticket: the unit brought up slowly on a variac (variable autotransformer). Powered measurements are unlocked.

Next: DC voltage at TP2 (dc:TP2), cost 3. How: DMM on DC volts; probe TP2 (B+2 (filter, 342 V)). Filter can B+2 lug (30 uF +); also pin 9 (screen) of either EL84

What each suspect predicts: no fault: 312.7 V to 368.8 V; C1 short circuit: 22.1 mV to 4.85 V; C1 open circuit: 257.3 V to 294.4 V.

HIGH VOLTAGE: TP2 (B+2 (filter, 342 V)) sits at about 379 V DC in normal operation, above the 50 V threshold.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.

**Technician:** takes dc:TP2 on the bench.

**Differential:** Recorded dc:TP2 = 319.5 V. Leading explanation now: V3 drawing excess current (grid running positive) or V4 drawing excess current (grid running positive) (23%, was 10% for the previous leader).

Next: DC voltage at TP1 (dc:TP1), cost 3. How: DMM on DC volts; probe TP1 (B+1 (reservoir, 392 V)). Filter can B+1 lug (50 uF +); also EZ81 pin 3 and the output transformer's red centre-tap wire

What each suspect predicts: V3 drawing excess current (grid running positive): 363.2 V to 380.9 V; V4 drawing excess current (grid running positive): 362.7 V to 381.3 V; C1 leaky (DC leakage current through the can): 356.8 V to 373.7 V.

HIGH VOLTAGE: TP1 (B+1 (reservoir, 392 V)) sits at about 429 V DC in normal operation, above the 50 V threshold.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.

**Technician:** takes dc:TP1 on the bench.

**Differential:** Recorded dc:TP1 = 362.2 V. Leading explanation now: C1 leaky (DC leakage current through the can) (23%, was 23% for the previous leader).

Next: 120 Hz ripple/hum amplitude at TP1 (hum:TP1), cost 5. How: oscilloscope, AC-coupled, no input signal; probe TP1 (B+1 (reservoir, 392 V)). Filter can B+1 lug (50 uF +); also EZ81 pin 3 and the output transformer's red centre-tap wire

What each suspect predicts: C1 leaky (DC leakage current through the can): 4.13 V rms to 7.26 V rms; C1 capacitance loss (-90 %): 29.39 V rms to 45.90 V rms; C1 capacitance loss (-50 %): 6.52 V rms to 11.12 V rms.

HIGH VOLTAGE: TP1 (B+1 (reservoir, 392 V)) sits at about 429 V DC in normal operation, above the 50 V threshold.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.
Clip the oscilloscope's ground lead only to chassis ground: on an earthed scope, clipping it to any other node shorts that node to earth. A chassis that could be tied to the mains needs an isolation transformer or a differential probe.

**Technician:** takes hum:TP1 on the bench.

**Differential:** Recorded hum:TP1 = 5.46 V rms. Leading explanation now: C1 leaky (DC leakage current through the can) (70%, was 23% for the previous leader).

Next: 120 Hz ripple/hum amplitude at TP2 (hum:TP2), cost 5. How: oscilloscope, AC-coupled, no input signal; probe TP2 (B+2 (filter, 342 V)). Filter can B+2 lug (30 uF +); also pin 9 (screen) of either EL84

What each suspect predicts: C1 leaky (DC leakage current through the can): 44.3 mV rms to 74.0 mV rms; V4 drawing excess current (grid running positive): 49.8 mV rms to 84.9 mV rms; C2 capacitance loss (-50 %): 95.8 mV rms to 161.4 mV rms.

HIGH VOLTAGE: TP2 (B+2 (filter, 342 V)) sits at about 379 V DC in normal operation, above the 50 V threshold.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.
Clip the oscilloscope's ground lead only to chassis ground: on an earthed scope, clipping it to any other node shorts that node to earth. A chassis that could be tied to the mains needs an isolation transformer or a differential probe.

**Technician:** takes hum:TP2 on the bench.

**Differential:** Recorded hum:TP2 = 71.1 mV rms. Leading explanation now: C1 leaky (DC leakage current through the can) (60%, was 70% for the previous leader).

Next: DC voltage at TP3 (dc:TP3), cost 3. How: DMM on DC volts; probe TP3 (EL84 cathodes (11.9 V)). Pin 3 of either EL84, the top of the 160 Ohm 5 W resistor

What each suspect predicts: C1 leaky (DC leakage current through the can): 9.60 V to 11.74 V; V4 drawing excess current (grid running positive): 10.59 V to 13.25 V; no fault: 9.81 V to 11.95 V.

HIGH VOLTAGE: treat TP3 (EL84 cathodes (11.9 V)) as live high voltage.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.

**Technician:** takes dc:TP3 on the bench.

**Differential:** Recorded dc:TP3 = 9.73 V. Leading explanation now: C1 leaky (DC leakage current through the can) (73%, was 60% for the previous leader).

Next I'd like to test C1 out of circuit (lift:C1, cost 12). Testing C1 means unsoldering it from the board, which can damage an old board. Record that the owner agrees to parts being removed for testing (approve_part_removal) to continue.

HIGH VOLTAGE: treat TP3 (EL84 cathodes (11.9 V)) as live high voltage.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.

**Technician (form):** the owner agreed to parts being removed for testing.

**Differential:** Recorded on the ticket: the owner agreed to parts being removed for testing.

Next I'd like to lift C1 (lift:C1, cost 12). First: Switch off, unplug and discharge through a resistor tool, then measure TP1, TP2, TP3 and record each reading (confirm_discharge). Every one must be below 2 V to unlock this part removal. Re-check right before touching, or leave a bleeder clipped across the main filter capacitor while you work (a check expires after 5 minutes without one).

Before lifting C1: switch off, unplug, discharge C1, C2 through a resistor tool and confirm below 2 V with the meter at TP1, TP2, TP3 (every point that can hold high voltage; a failed-open dropping resistor can leave a later capacitor charged). Re-check after any power cycle: capacitors can recover charge.

**Technician (form):** discharged; TP1, TP2, TP3 read 0.3 V on a meter proved on a live source.

**Differential:** Discharge recorded at TP1 0.3 V, TP2 0.3 V, TP3 0.3 V. Part removal is unlocked for 5 minutes or until the unit is powered again; after that, re-check. These readings are your attestation: the tool cannot check them.

Next: out-of-circuit component test at C1 (lift:C1), cost 12. How: desolder one lead and test with an LCR/ESR meter or transistor tester: C1 (50u electrolytic)

What each suspect predicts: C1 leaky (DC leakage current through the can): out of tolerance; V4 low emission (worn cathode): within tolerance; V3 low emission (worn cathode): within tolerance.

Before lifting C1: switch off, unplug, discharge C1, C2 through a resistor tool and confirm below 2 V with the meter at TP1, TP2, TP3 (every point that can hold high voltage; a failed-open dropping resistor can leave a later capacitor charged). Re-check after any power cycle: capacitors can recover charge.

**Technician:** takes lift:C1 on the bench.

**Differential:** Recorded lift:C1 = out of tolerance. Leading explanation now: C1 leaky (DC leakage current through the can) (96%, was 73% for the previous leader).

I'm confident enough to stop: C1 leaky (DC leakage current through the can) (96%). Ask for the ticket to get the repair ticket with the evidence trail.

Before lifting C1: switch off, unplug, discharge C1, C2 through a resistor tool and confirm below 2 V with the meter at TP1, TP2, TP3 (every point that can hold high voltage; a failed-open dropping resistor can leave a later capacitor charged). Re-check after any power cycle: capacitors can recover charge.
