# 3. MOSFET

![Status](https://img.shields.io/badge/status-complete-2a9d6f)

**The question:** what happens when a transistor shrinks from 1 µm to 0.10 µm, and how do you fix it?

**Answer:** at 0.10 µm the drain takes over part of the gate's job and off-current rises almost 600,000 times. Two redesigns fix it, and at equal leakage they drive about **four times** the current of the original.

**[Read the full report (PDF)](05_report/MOSFET_Report.pdf)**: simulation results, version 1. The comparison with hand analysis will be added in the next version.

![Rescue results](04_figures/14_rescue_ion_ioff.png)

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

## Inside the failure

With 1 V on the drain, the barrier drops 83 meV at the surface but 146 meV at 20 nm depth. The leak runs underneath, where the gate's grip is weakest, which is why a second gate below the channel helps so much.

![Barrier lowering at two depths](04_figures/12_dibl_barrier.png)

Seen as a surface, the long device's hill does not move at all when the drain turns on. The short one's is pulled down.

![Conduction band surface at two gate lengths and two drain voltages](04_figures/16_barrier_landscape.png)

## How short can this design go?

At equal leakage, drive current peaks between 0.13 and 0.18 µm. Below that, shrinking makes the transistor worse. A hand scaling rule (Brews) gives a similar limit, 0.19 µm.

![Threshold, DIBL and drive current against gate length](04_figures/17_rolloff.png)

## A prediction that held

The double gate leaked only because its threshold was too low. We predicted what a different gate metal (4.75 eV) would do, wrote it down, then ran it.

| | Predicted | ATLAS |
| --- | --- | --- |
| V<sub>th</sub> | 0.332 V | 0.332 V |
| I<sub>OFF</sub> | 1.9 × 10⁻¹² A/µm | 1.85 × 10⁻¹² A/µm |
| I<sub>ON</sub> | about 940 µA/µm | 939 µA/µm |

## Hot device

From 300 to 358 K, leakage rises 52 times and drive falls 20%. At V<sub>G</sub> = 0.72 V the two effects cancel.

![Transfer curves at three temperatures](04_figures/18_temperature.png)

## Reverse-engineering the device

Treating the simulated 1 µm transistor as an unknown chip, its terminal curves alone give an oxide thickness of 5.4 nm (true 5) and a body doping of 1.0 × 10¹⁷ cm⁻³ (true 1.0 × 10¹⁷). Part of the doping match is luck: the thickness error offsets another one, so the method is good to about 20%.

![Reverse engineering](04_figures/15_reverse_engineering.png)

## Steps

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
python make_decks.py      # writes 27 decks into 02_sim
python analyze.py         # extracts results and flags anything unexpected
python plot_figures.py    # draws each figure whose data exists
```

Run `02_sim/A0.in` first. The order and pass conditions are in [`01_plan/execution_log.md`](01_plan/execution_log.md).
