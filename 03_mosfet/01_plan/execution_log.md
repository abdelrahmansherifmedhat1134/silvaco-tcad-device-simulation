# Execution log

## Decisions (2026-12-24)
- Scope: we run all ATLAS simulations and report their results. Hand analysis belongs to the other teammates.
- Headline standouts: S4, rescue the 0.10 um transistor, and S3, reverse-engineer our own device.
- Kept as a small core run: S1, constant mobility, because it supports brief section 3(d).
- Optional, only after Gate 4: S2 MOS capacitor, S5 barrier landscape, S6 roll-off curve, S7 hot device.
- Not prepared: S8, second simulator.
- Silicon permittivity set to 11.7 to match the brief (ATLAS default is 11.8).
- Fine mesh check uses space.mult = 0.7, not 0.5, to keep the node count near 20,000.

- Execution mode: decks are run by the user in DeckBuild. Command-line runs only when explicitly asked (A0 was one).
- Gate 1 cadence: A0 first; if it passes, run all A1 decks, then pause for review.
- Contact spacing: source and drain metal ends 50 nm from the gate edge in every device; the n+ regions stay 0.2 um long and aligned with the gate. This avoids metal at the channel edge (extra gate capacitance, pinned carrier density). Cost is about 20 ohm per side: under 1% of on-resistance at L = 1 um, 5 to 10% at 0.10 um, so note it beside short-channel on-currents. Negligible for Vth, SS and DIBL.
- ni rule: within 2% of 1.45e10 keep analyze.py as is; otherwise find the cause and update NI and the hand estimates together. A0 printed 1.45e10, so no change.
- Plots: Python for the main curves, plus one TonyPlot view each of the structure, a depth cutline, a channel cutline and an ID-VG overlay.

## Gate 1: foundation
- [x] A0 runs to the end. The first drain step needed smaller steps; fixed in the decks (step log, step 2)
- [x] A0 run-time output lists CVT, SRH and Fermi statistics, 300 K, permittivity 11.7
- [x] Is field-dependent mobility (velocity saturation) on? Yes
- [ ] Send to the hand-analysis team (parameter sheet written): ni 1.45e10, Eg 1.08 eV, Nc 2.8e19, Nv 1.04e19, affinity 4.17 eV, permittivity 11.7
- [x] Figure 01 shows the correct structure
- [x] analyze.py passes A0
- [x] Gate 1 batch done, mesh check passes at L = 1.00 and 0.10 um

## Gate 2: long channel (B1_B2, C1_L100, C2, D1)
- [x] Batch done, L100 mesh check passes, Vth, SS and Cgg pass
- [x] D1_cgg.dat exists

## Gate 3: short channel (E1, then E2)
- [x] E1 done, L010 mesh check passes
- [x] No "already above 1e-7" warning; the -0.5 V start is low enough
- [x] Barrier gate voltage: VG = -0.05 V. 0.3 V is above threshold at L = 0.10 um (Vth 0.224 V at VD = 0.05 V, 0.049 V at VD = 1 V)
- [x] E2 done

**All required work is complete here. Do not start Gate 4 before this line.**

## Gate 4: core standouts (S4, S3, S1)
- [x] Batch done, including S4_R4, with no convergence problems

## Gate 5: optional
- [x] RUN_3_optional.bat (S4_R5, S2, S5, S6, S7), 9 of 9 finished

## Problems and fixes
| Date | Run | Problem | Fix |
| --- | --- | --- | --- |
| 2026-12-28 | S2_LF | Gate and substrate capacitance differ above 0.45 V | Kept, drawn as open points, used for the trend only |
