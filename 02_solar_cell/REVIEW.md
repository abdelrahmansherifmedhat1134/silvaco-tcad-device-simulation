# A second look at the solar cell

The first version was finished and its numbers agreed with theory. Before publishing it, everything was reread from the raw files up: decks, logs and structure files, not just the report. Five things did not hold. They are listed here with what changed, because a result is only worth sharing if it survives being checked.

The original version is still in the commit history, and each fix below is a separate commit.

## 1. One deck had been overwritten for every sweep

**Found:** `sweep.in` was edited by hand for each run, so the saved copy could only reproduce the last case, a 1.0 µm emitter.

**Fixed:** a script now writes one deck per run. For that last case, the generated deck matches the archived one.

## 2. Cairo's summer sun was too weak

**Found:** the report quotes the formula 0.7^(AM^0.678), scaled to AM1.5. Working it through again for summer noon gives 1.12 suns. The simulation had used 1.07.

**Fixed:** the deck now uses 1.12 suns. The old summer result has been withdrawn until it is rerun. The winter value, 0.96, was correct.

## 3. The 13.09% cell had no surface reflection

**Found:** the report describes a bare silicon surface, but the baseline deck never turns reflection on. The quantum efficiency deck does. Comparing the two exposed it: integrating the simulated external QE gives 19.3 mA/cm², not the 29.5 in the baseline.

**What it means:** 13.09% describes a cell with a perfect anti-reflection coating. Bare silicon gives about 8.4%. The baseline and sweeps are still valid, but only for a reflection-free surface.

**Fixed:** every result now states its surface condition, and `run3_with_reflection.in` is ready to confirm the bare-silicon value directly.

## 4. J<sub>sc</sub> had never really been tested

**Found:** the theory column took its J<sub>sc</sub> from the simulation, so that agreement was guaranteed. V<sub>oc</sub> and efficiency inherited the same number.

**Fixed:** `scripts/theory.py` now calculates J<sub>sc</sub> from the solar spectrum, silicon's optical data and the device design alone. It gives 29.50 mA/cm² against 29.52 from ATLAS. The simulation passes a test it had not faced before.
