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

**Differential:** Recorded dc:TP2 = 262.8 V. Leading explanation now: C2 leaky (DC leakage current through the can) (30%, was 10% for the previous leader).

Next: DC voltage at TP1 (dc:TP1), cost 3. How: DMM on DC volts; probe TP1 (B+1 (reservoir, 392 V)). Filter can B+1 lug (50 uF +); also EZ81 pin 3 and the output transformer's red centre-tap wire

What each suspect predicts: C2 leaky (DC leakage current through the can): 366.8 V to 413.5 V; C1 open circuit: 295.4 V to 309.0 V; V5 low emission (worn cathode): 293.6 V to 307.5 V.

HIGH VOLTAGE: TP1 (B+1 (reservoir, 392 V)) sits at about 429 V DC in normal operation, above the 50 V threshold.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.

**Technician:** takes dc:TP1 on the bench.

**Differential:** Recorded dc:TP1 = 380.9 V. Leading explanation now: C2 leaky (DC leakage current through the can) (89%, was 30% for the previous leader).

Next: DC voltage at TP3 (dc:TP3), cost 3. How: DMM on DC volts; probe TP3 (EL84 cathodes (11.9 V)). Pin 3 of either EL84, the top of the 160 Ohm 5 W resistor

What each suspect predicts: C2 leaky (DC leakage current through the can): 7.83 V to 9.70 V; R1 value drifted to 2x: 9.54 V to 11.57 V; R2 short circuit: -21.0 mV to 224.5 mV.

HIGH VOLTAGE: treat TP3 (EL84 cathodes (11.9 V)) as live high voltage.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.

**Technician:** takes dc:TP3 on the bench.

**Differential:** Recorded dc:TP3 = 8.68 V. Leading explanation now: C2 leaky (DC leakage current through the can) (95%, was 89% for the previous leader).

I'm confident enough to stop: C2 leaky (DC leakage current through the can) (95%). Ask for the ticket to get the repair ticket with the evidence trail.

HIGH VOLTAGE: treat TP3 (EL84 cathodes (11.9 V)) as live high voltage.
This circuit model has not been checked against the real unit yet, so every point in it is treated as high voltage.
Hands-off measurement: with the power off, clip the black lead to chassis ground and the red lead to the point (meter and leads rated CAT II 600 V or better (IEC 61010)), then power up, read, and power down before touching anything. If you must probe live, use one hand and keep the other away from the chassis.
Discharge before any hands-in work: switch off, unplug, discharge C1, C2 through a resistor tool (not a screwdriver) and confirm below 2 V with the meter. Re-check right before touching (a check older than 5 minutes is repeated) or leave a bleeder clipped across the capacitor: a discharged capacitor recovers some charge (dielectric absorption), and a bleeder resistor may have failed open.
