# 2. Silicon solar cell

An n⁺/p silicon cell under the AM1.5G spectrum, kept simple enough to solve by hand and compare line by line.

**Simulation by Abdelrahman Sherif.**

| Setting | Value |
| --- | --- |
| Emitter | n⁺, 10¹⁹ cm⁻³, 0.3 µm |
| Base | p, 10¹⁶ cm⁻³, 200 µm |
| Lifetimes | 0.1 µs emitter, 1 µs base |
| Contacts | Full-area ohmic, front and back |
| Models | Constant mobility, SRH recombination, 300 K |

## Results

| Metric | Analytical model | ATLAS | Difference |
| --- | --- | --- | --- |
| J<sub>sc</sub> (mA/cm²) | 29.50 | 29.52 | 0.1% |
| V<sub>oc</sub> (V) | 0.5466 | 0.5462 | 0.1% |
| Fill factor (%) | 81.5 | 81.2 | 0.5% |
| Efficiency (%) | 13.15 | 13.09 | 0.5% |

> **What this efficiency means.** The baseline and sweep decks have surface reflection switched off, so 13.09% describes a cell with a perfect anti-reflection coating. With bare-silicon reflection ATLAS gives **8.33%**, against 8.37% from the analytical model, with J<sub>sc</sub> = 19.23 mA/cm² against 19.22.

![J–V and P–V](figures/jv_pv.png)

## What the simulations show

**The quasi-Fermi split sets the voltage.** It reaches 0.546 eV at open circuit, equal to V<sub>oc</sub>.
![Band diagrams](figures/band_diagrams.png)

**Light and dark curves differ only by a shift.** The dark curve's ideality factor of 1.124 comes from recombination in the depletion region.
![Superposition and dark curve](figures/superposition_dark.png)

**Heat costs voltage.** V<sub>oc</sub> falls 2.30 mV/K, against 2.34 mV/K in theory.
![Intensity and temperature](figures/intensity_temperature.png)

**A shallower emitter and better material help most.** Beyond 200 µm, extra thickness adds almost nothing.
![Design sweeps](figures/design_sweeps.png)

**The mesh is fine enough.** Refining it changes efficiency by 0.01%.

## Checked again after submission

The numbers on this page are the corrected ones. [REVIEW.md](REVIEW.md) lists what was wrong in the first version, how it was found and what changed.

## Cairo, summer against winter

| | Light (suns) | Cell temperature | V<sub>oc</sub> (V) | Maximum power (mW/cm²) |
| --- | --- | --- | --- | --- |
| Winter | 0.96 | 300 K | 0.545 | **12.54** |
| Summer | 1.12 | 330 K | 0.481 | **12.36** |

Summer gives 17% more light but 1.4% less power, because heat lowers the voltage. Both runs have reflection off.

## Files

- `decks/`: `main_baseline.in`, `run4_5_qe.in` and `runs/` with one deck per sweep case. Run each deck from its own folder so it finds the optical files.
- `scripts/theory.py`: the analytical model. `scripts/plot_figures.py`: all figures. `scripts/make_decks.py`: sweep decks, rebuilt from the project's run guide.
- `data/`: curves, band profiles and sweep metrics exported from the ATLAS outputs.

**Sources:** ASTM G173 AM1.5G spectrum; silicon optical constants from M. A. Green (2008).
