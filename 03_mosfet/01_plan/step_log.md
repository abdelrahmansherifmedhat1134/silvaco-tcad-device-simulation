# Step log

What was done, why, what came out, and how to check it. Newest step last.

## Step 1. Smoke test, run A0 (27 Dec 2026)

**What:** ran the 1 µm transistor once with a coarse gate sweep, VG = 0 to 1.5 V in 0.1 V steps, at VD = 0.05 V.

**Why:** one two-minute run proves the structure, models and syntax before 25 more decks depend on them.

**How:** `C:\sedatools\exe\deckbuild.exe -run A0.in -outfile A0.out`, ATLAS 5.26.1.R. DeckBuild reads the deck and passes it to ATLAS, which solves for potential, electrons and holes at every mesh point.

**Result:** finished in 2.0 minutes and passed.

| Check | Expected | ATLAS | Meaning |
| --- | --- | --- | --- |
| Vth, constant current | 0.3 to 0.5 V | 0.462 V | Turns on where it should. Rough, because of the 0.1 V steps |
| ID at VG = 1.5 V | 0.2 to 1.6 × 10⁻⁵ A/µm | 1.15 × 10⁻⁵ | Current level is realistic |
| Surface potential at VG = 0 | 0.452 V by hand | 0.457 V | Electrostatics agree with the MOS equations |
| Built-in potential, n⁺ to body | 1.026 V by hand | 1.024 V | Fermi statistics are active: the simple formula gives 0.96 V |
| ni | 1.45 × 10¹⁰ cm⁻³ | 1.45 × 10¹⁰ | No change needed in `analyze.py` |

**Confirmed in the ATLAS printout:** CVT mobility with velocity saturation on, SRH on, Fermi statistics on, bandgap narrowing off, permittivity 11.7, Eg 1.08 eV, affinity 4.17 eV, Nc 2.8 × 10¹⁹, Nv 1.04 × 10¹⁹ cm⁻³.

**See it yourself:** open `A0.out` and search for `REGIONAL MODEL FLAGS`, then open `04_figures/01_structure_mesh_doping.png`.

## Step 2. Fixed a slow first step in the decks

**Problem:** the first drain step, 0 to 0.05 V, did not converge. ATLAS halved it until 0.006 V worked, then recovered. The A0 result is valid, but every deck would have wasted time there.

**Why it happens:** the solver starts each bias point from the previous solution. At equilibrium the currents are zero, so a large first step gives it a poor starting guess.

**Fix:** the drain now rises in 0.005 V steps up to 0.05 V. Only the path to the bias point changes, not the device or the final answer.

## Step 3. Added double-click runners

**What:** `02_sim/RUN_1_required.bat` runs gates 1 to 3 in order, and `RUN_2_barrier_and_standouts.bat` runs the rest. They call DeckBuild from the tools folder and skip finished runs, so they can be stopped and restarted.

**Why two files:** the barrier plot needs a gate voltage that is only known once the short-channel curves are done.

## Step 4. Ran gates 1 to 3 (27 Dec 2026, 22:54 to 00:12)

**What:** 10 decks: four mesh checks, bands and fields, ID-VG, ID-VD, C-V, and the two short devices. All finished. `C2` halved a few drain steps and recovered; its curves are smooth.

**How to check:** run `python analyze.py`. Every line should say PASS.

## Step 5. Mesh check: can the numbers be trusted?

**Idea:** ATLAS solves the equations only at mesh points. If a finer mesh changes the answer, the mesh was too coarse.

| Change with a finer mesh | L = 1.00 µm | L = 0.10 µm | Limit |
| --- | --- | --- | --- |
| Vth | 0.09 mV | 1.7 mV | 2 mV |
| SS | 0.003 mV/dec | 0.29 mV/dec | 1 mV/dec |
| DIBL | 0.005 mV/V | 2.4 mV/V | 2% |

The short device is close to the Vth limit, so quote its threshold to about ±2 mV.

## Step 6. Bands, carriers and fields (figures 02 to 05)

**Idea:** the gate voltage bends the bands at the silicon surface, and the bending decides which carriers gather there.

| VG | Band bending | Surface carriers (cm⁻³) | Regime |
| --- | --- | --- | --- |
| −1.5 V | −0.16 V | Holes, 2 × 10¹⁹ | Accumulation |
| 0 V | 0.46 V | Neither: both far below 10¹⁷ | Depletion, at the edge of weak inversion |
| 0.3 V | 0.71 V | Electrons, 2 × 10¹⁵ | Weak inversion |
| 1.2 V | 0.97 V | Electrons, 3 × 10¹⁹ | Strong inversion |

Strong inversion starts at a bending of 2φF = 0.81 V. Beyond it the bending almost stops, because new gate charge is matched by electrons and not by a deeper depletion layer.

**Along the channel:** with VD = 1 V the conduction band falls towards the drain. Most of the drop is squeezed in next to it, where the field peaks at about 400 kV/cm.

## Step 7. Current-voltage curves, L = 1 µm (figures 06 to 09)

| Quantity | ATLAS | Hand estimate |
| --- | --- | --- |
| Vth, constant current | 0.457 V | 0.42 V |
| Vth, linear extrapolation | 0.487 V | 0.42 V |
| SS | 71.1 mV/dec | 68 to 69 mV/dec |
| On-current, VG = 1.5 V, VD = 1 V | 107 µA/µm | |

- **Why two thresholds:** one asks when a small fixed current flows, the other extends the straight part of the curve back to zero. They answer different questions, so they differ by 30 mV.
- **Why SS is above the ideal:** the hand value uses the depletion width at strong inversion. In the subthreshold range the layer is thinner, so its capacitance is larger and the swing rises to about 70.
- **Equation against ATLAS:** ATLAS gives 12 to 30% more current than the equation with µ = 300. The gap shrinks as VG rises, because a stronger vertical field pulls electrons against the oxide and lowers their mobility. Run S1 will test this explanation.
- **Knee voltage:** 0.45, 0.52 and 0.62 V against VG − Vth of 0.31, 0.51 and 0.71 V. Both rise with VG, but the match is not one to one. The knee definition is soft, and velocity saturation makes the current flatten early at high VG.

## Step 8. Capacitance (figure 10)

**Result:** 6.44 fF/µm in accumulation, 93% of CoxWL = 6.91. It falls to 1.24 and recovers to 6.55 in inversion.

- **Why it falls short of 100%:** the hole layer has a small thickness, which acts like slightly thicker oxide.
- **Why it recovers at 1 MHz:** the source and drain supply electrons instantly. An isolated capacitor has to wait for slow thermal generation.

## Step 9. Short-channel effects (figure 11)

| L (µm) | Vth, VD = 0.05 V | Vth, VD = 1 V | DIBL (mV/V) | SS (mV/dec) | IOFF (A/µm) |
| --- | --- | --- | --- | --- | --- |
| 1.00 | 0.457 | 0.448 | 10 | 71.1 | 6.5 × 10⁻¹⁴ |
| 0.25 | 0.380 | 0.354 | 27 | 72.9 | 1.4 × 10⁻¹² |
| 0.10 | 0.224 | 0.049 | 184 | 94.9 | 3.8 × 10⁻⁸ |

- **Meaning:** at 0.10 µm the drain is close enough to pull down the barrier the gate should control. Off-current rises almost 600,000 times.
- **DIBL is not zero at 1 µm:** about half of the 9 mV shift comes from the definition. At VD = 0.05 V the subthreshold current has not fully saturated, which moves the constant-current threshold by about 5 mV.
- **The estimates were too pessimistic:** they gave 440 and 45 mV/V. The simple model overstates the effect by about 2 times, but the trend was right.
- **Fixed current criterion:** using 10⁻⁷ A/µm for every length makes short devices look slightly worse, since they carry more current for the same barrier. It is the definition the brief asks for.

## Step 10. Prepared the next batch

**Barrier plot voltage:** the brief suggests VG = 0.3 V, but that is above threshold at 0.10 µm. `E2` now uses −0.05 V, 0.1 V below the lowest threshold, as the brief allows.

**Runners split:** `RUN_2_barrier_and_core.bat` runs the barrier plot and the core standouts. `RUN_3_optional.bat` holds the optional studies.
