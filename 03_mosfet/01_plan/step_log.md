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
