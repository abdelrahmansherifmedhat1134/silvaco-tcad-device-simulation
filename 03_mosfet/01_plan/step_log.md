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

## Step 11. Ran the barrier plot and core standouts (28 Dec 2026, 01:43 to 02:26)

All seven decks finished with no convergence problems, the double gate included.

## Step 12. Barrier plot, run E2 (figure 12)

**Idea:** an "off" transistor is a hill that electrons cannot climb. DIBL means the drain pulls that hill down.

| Depth | Hilltop, VD = 0.05 V | Hilltop, VD = 1 V | Drop |
| --- | --- | --- | --- |
| 2 nm, at the surface | 0.42 eV | 0.34 eV | 83 meV |
| 20 nm | 0.48 eV | 0.33 eV | 146 meV |

**Finding:** at VD = 1 V the easiest path is about 14 nm below the surface, not at it. The gate controls the surface best, so the drain wins further down.

**Link to DIBL:** the threshold moved 175 mV. The barrier drop is smaller because the gate only passes on part of its voltage: at 0.10 µm it takes 1.6 to 2.4 mV of gate voltage to move the barrier by 1 meV.

## Step 13. Rescuing the 0.10 µm transistor, run S4 (figures 13 and 14)

| Design | DIBL (mV/V) | SS (mV/dec) | Vth (V) | IOFF (A/µm) | ION at equal leakage (µA/µm) |
| --- | --- | --- | --- | --- | --- |
| Original | 184 | 95 | 0.224 | 3.8 × 10⁻⁸ | 128 |
| 2 nm oxide | 95 | 78 | 0.166 | 1.5 × 10⁻⁸ | 408 |
| Body 5 × 10¹⁷ | 96 | 88 | 0.591 | 2.0 × 10⁻¹³ | 187 |
| Both | 41 | 71 | 0.342 | 5.7 × 10⁻¹² | 485 |
| Double gate | 28 | 64 | 0.082 | 1.4 × 10⁻⁸ | 531 (265 per gate) |

**Why "equal leakage":** a low threshold makes any device look fast, because it is partly on already. Changing the gate metal slides a curve sideways without changing its shape. So each curve is slid until it leaks 10⁻¹⁰ A/µm at VD = 1 V, then read after a 1 V gate swing.

- **Thin oxide** puts the gate closer to the channel. DIBL halves, but the threshold drops too, so it still leaks.
- **Heavier doping** stops the drain's field from reaching far. It leaks least, but the high threshold and lower mobility cost current.
- **Both together** fix DIBL and swing, and keep a useful threshold.
- **Double gate** has the best control, with a swing close to the 60 mV/dec limit. Its threshold is too low because the thin film holds little doping charge. That is a gate-metal problem, not a shape problem.

**What the plan got wrong:** it said neither single change would be enough. Thin oxide alone does pass the DIBL and SS targets. It fails on leakage, which those targets did not cover. The DIBL estimates were again too high for the planar devices, and too low for the double gate (15 to 20 against 28).

**Limits:** 2 nm oxide leaks through the gate in reality, which is not modelled. The mesh was checked on the original device, not on these variants.

## Step 14. Prediction to test, run S4_R5

If the double gate only needs a different metal, changing the work function from 4.50 to 4.75 eV should slide its curve by 0.25 V and nothing else. **Predicted before running:** Vth 0.332 V, IOFF 1.9 × 10⁻¹² A/µm, ION about 940 µA/µm, DIBL still 28 mV/V.

## Step 15. Reverse-engineering the device, run S3 (figure 15)

**Idea:** pretend the 1 µm transistor is an unknown chip and use only its terminals.

| Quantity | From | Recovered | True |
| --- | --- | --- | --- |
| Oxide thickness | Capacitance in accumulation | 5.36 nm | 5 nm |
| Body doping | How Vth moves with body bias | 1.03 × 10¹⁷ | 1.0 × 10¹⁷ cm⁻³ |

- **Why the oxide looks 7% thick:** the hole layer sits slightly below the surface and adds its own thickness.
- **The doping match is partly luck:** with the true oxide thickness the same data gives 1.18 × 10¹⁷. Two errors offset each other, so claim about 20% accuracy, not 3%.
- **Body effect:** VB = −1 V raises Vth by 129 mV, against 117 mV by hand.

## Step 16. Why ATLAS and the equation differ, run S1 (figure 09)

**Idea:** give ATLAS the equation's own mobility, 300. If the two then agree, mobility explains the gap.

**Result:** from 0.8 to 1.5 V they agree within 6%, against 12 to 30% before. So mobility is the main cause. The planned target was 5%, narrowly missed at high VG.

- **The last 6%:** the equation assumes the full oxide capacitance. The C-V curve gives 95% of it in inversion, which matches.
- **Real channel mobility:** comparing the two runs gives 458 cm²/V·s at VG = 0.8 V, falling to 381 at 1.5 V as the gate pulls electrons harder against the oxide.

# Run 3: optional studies

All nine runs finished, and every check passes. The word "cannot" in the output files is one harmless warning per device, about guessing the first drain step.

## Step 17. The prediction from step 14, run S4_R5

| Quantity | Predicted | ATLAS |
| --- | --- | --- |
| Vth at VD = 0.05 V | 0.332 V | 0.332 V |
| IOFF | 1.9 × 10⁻¹² A/µm | 1.85 × 10⁻¹² A/µm |
| ION | about 940 µA/µm | 939 µA/µm |
| DIBL | 28 mV/V | 28.1 mV/V |

**What it means:** changing the gate metal slides the curve and leaves its shape alone. This supports the equal-leakage comparison in step 13, which slides curves in the same way. The double gate with this metal is the best finished design here: DIBL 28, SS 64 and leakage 20,000 times below the original.

## Step 18. Why the transistor's C-V recovers and a capacitor's does not, runs S2 (figure 10)

**Idea:** remove the source and drain, and measure the same gate stack at 1 MHz and at 0.01 Hz.

- **At 1 MHz the capacitor stays low,** at 0.96 fF/µm. Electrons can only be created slowly by generation, so they cannot follow. Theory (oxide in series with the maximum depletion layer) gives 0.88.
- **The transistor recovers to 6.55 fF/µm at the same 1 MHz,** because the source and drain supply electrons at once. This answers the question in brief section 4.
- **At 0.01 Hz the capacitor recovers too,** because generation now has time.

**Limit:** above 0.45 V the 0.01 Hz points are noisy. In a two-terminal device the gate and substrate capacitances must be equal and opposite. They agree up to 0.4 V, but at 1.5 V they are 5.91 and 3.27. So the points show that the capacitance returns, not its exact value. They are drawn as open circles for that reason.

## Step 19. Barrier landscape, run S5 (figure 16)

The conduction band as a surface, at VG = −0.05 V. All four panels share one height scale.

| Drop when VD goes from 0.05 to 1 V | L = 1.00 µm | L = 0.10 µm |
| --- | --- | --- |
| 2 nm deep | under 0.001 meV | 83 meV |
| 20 nm deep | under 0.001 meV | 146 meV |

At 1 µm the drain cannot reach the hill at all. At 0.10 µm it pulls it down.

## Step 20. How short can this design go? Runs S6 (figure 17)

| L (µm) | Vth (V) | Vth, scaled criterion (V) | DIBL (mV/V) | SS (mV/dec) | IOFF (A/µm) | ION at equal leakage (µA/µm) |
| --- | --- | --- | --- | --- | --- | --- |
| 1.00 | 0.457 | 0.457 | 10 | 71 | 6.5 × 10⁻¹⁴ | 62 |
| 0.50 | 0.425 | 0.449 | 11 | 71 | 1.8 × 10⁻¹³ | 112 |
| 0.25 | 0.380 | 0.428 | 27 | 73 | 1.4 × 10⁻¹² | 180 |
| 0.18 | 0.343 | 0.405 | 51 | 76 | 1.3 × 10⁻¹¹ | 205 |
| 0.13 | 0.288 | 0.367 | 97 | 82 | 5.6 × 10⁻¹⁰ | 206 |
| 0.10 | 0.224 | 0.322 | 184 | 95 | 3.8 × 10⁻⁸ | 128 |

- **Shrinking stops paying between 0.13 and 0.18 µm.** At equal leakage the drive current peaks there, then falls 38% at 0.10 µm.
- **The hand rule was close.** Brews' formula gives 0.19 µm as the shortest well-behaved channel (the plan rounded it to 0.18), and that is close to where the benefit flattens and DIBL starts to climb.
- **Be careful with "Vth fell by 233 mV".** The brief fixes the threshold current at 10⁻⁷ A/µm for every length, but a shorter device carries more current at the same gate voltage. With the current scaled by W/L the fall is 135 mV. So about 98 mV comes from the definition, not from short-channel physics. Use the brief's rule in section 5 and mention this beside it.

## Step 21. Hot device, runs S7 (figure 18)

| T (K) | Vth (V) | SS (mV/dec) | IOFF (A/µm) | ION (µA/µm) |
| --- | --- | --- | --- | --- |
| 300 | 0.457 | 71.1 | 6.5 × 10⁻¹⁴ | 107 |
| 330 | 0.432 | 78.9 | 5.9 × 10⁻¹³ | 96 |
| 358 | 0.408 | 86.6 | 3.4 × 10⁻¹² | 86 |

- **Off, heat hurts:** from 300 to 358 K leakage rises 52 times, because Vth falls and the swing gets worse.
- **On, heat also hurts:** drive falls 20%, because carriers scatter more.
- **The two effects cancel at VG = 0.72 V** with VD = 1 V. A circuit biased there barely notices temperature.
- **The plan's guess was low:** it said 75 and 81 mV/dec. It started from the ideal swing of 69 instead of the simulated 71, and the swing also grew slightly faster than temperature.

## Step 22. Report and print-size figures

**What:** wrote the report. Every result in it is computed by code from the raw ATLAS files. The hand-analysis section is left open for the team.

- **Figures redrawn at A4 size.** They were made for a screen, so their text would have shrunk to about 5 pt on paper.
- **Figure 09 now has two panels,** each comparing ATLAS with the equation at its own threshold. Before, one line was compared with two curves that have different thresholds.
- **Two corrections found while rechecking:** the easiest leakage path is 14 nm deep, not 10 (step 12), and Brews' rule gives 0.19 µm, not 0.18 (step 20).
