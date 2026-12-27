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
- [ ] Send to the hand-analysis team: ni 1.45e10, Eg 1.08 eV, Nc 2.8e19, Nv 1.04e19, affinity 4.17 eV, permittivity 11.7
- [x] Figure 01 shows the correct structure
- [x] analyze.py passes A0
- [ ] Gate 1 batch done. The mesh check is judged once C1_L100 and E1_L010 exist

## Gate 2: long channel (B1_B2, C1_L100, C2, D1)
- [ ] Batch done, L100 mesh check passes, Vth, SS and Cgg pass or are explained
- [ ] D1_cgg.dat exists (if not, export Cgg against VG from TonyPlot under that name)

## Gate 3: short channel (E1, then E2)
- [ ] _batch_gate3_curves done, L010 mesh check passes
- [ ] No "already above 1e-7" warning, or start voltage lowered and noted
- [ ] Barrier gate voltage chosen and written here:
- [ ] _batch_gate3_barrier done

**All required work is complete here. Do not start Gate 4 before this line.**

## Gate 4: core standouts (S4, S3, S1)
- [ ] Batch done. If S4_R4 fails to converge, run the others singly and return to it

## Gate 5: optional
- [ ] _batch_gate5_optional and _batch_gate5_barrier

## Problems and fixes
| Date | Run | Problem | Fix |
| --- | --- | --- | --- |
