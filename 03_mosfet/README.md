# 3. MOSFET

![Status](https://img.shields.io/badge/status-in%20progress-e08e1b)

**The question:** what happens when a transistor shrinks from 1 µm to 0.10 µm, and how do you fix it?

**So far:** all long-channel and short-channel curves are done. At 0.10 µm the drain takes over part of the gate's job and off-current rises almost 600,000 times. The repair runs are next.

| L (µm) | V<sub>th</sub> at V<sub>D</sub> = 0.05 V | V<sub>th</sub> at V<sub>D</sub> = 1 V | DIBL (mV/V) | SS (mV/dec) | I<sub>OFF</sub> (A/µm) |
| --- | --- | --- | --- | --- | --- |
| 1.00 | 0.457 V | 0.448 V | 10 | 71 | 6.5 × 10⁻¹⁴ |
| 0.25 | 0.380 V | 0.354 V | 27 | 73 | 1.4 × 10⁻¹² |
| 0.10 | 0.224 V | 0.049 V | 184 | 95 | 3.8 × 10⁻⁸ |

![Transfer curves at three gate lengths](04_figures/11_short_channel_idvg.png)

**How the gate works:** four gate voltages take the silicon surface from accumulation to strong inversion.

![Energy bands at four gate voltages](04_figures/02_bands_vs_depth.png)

Refining the mesh moves V<sub>th</sub> by 0.1 mV at 1 µm and 1.7 mV at 0.10 µm. Every step is explained in [`01_plan/step_log.md`](01_plan/step_log.md).

| Setting | Value |
| --- | --- |
| Device | Planar n-channel MOSFET, gate work function 4.50 eV |
| Body | p-type, 10¹⁷ cm⁻³ |
| Source and drain | n⁺, 10²⁰ cm⁻³, 25 nm deep, no gate overlap |
| Oxide | 5 nm SiO₂ |
| Gate lengths | 1.00, 0.25 and 0.10 µm |
| Models | Drift-diffusion, CVT mobility, SRH, Fermi statistics |

## Plan

1. **Foundation:** structure, mesh and a smoke test
2. **Long channel:** bands, transfer and output curves, C–V
3. **Short channel:** threshold roll-off and drain-induced barrier lowering (DIBL)
4. **Beyond the brief**
    - **Rescue the 0.10 µm transistor** with thinner oxide and heavier doping, then with a double gate, the idea behind FinFETs
    - **Reverse-engineer our own device:** recover its oxide thickness and doping from its curves alone
    - **Constant-mobility run** to separate mobility effects from the textbook equation

## How it works

One script writes every deck, so no input file is edited by hand.

```bash
cd 03_scripts
python make_decks.py      # writes 26 decks into 02_sim
python analyze.py         # extracts results and flags anything unexpected
python plot_figures.py    # draws each figure whose data exists
```

Run `02_sim/A0.in` first. The order and pass conditions are in [`01_plan/execution_log.md`](01_plan/execution_log.md).
