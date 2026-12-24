# 3. MOSFET

![Status](https://img.shields.io/badge/status-in%20progress-e08e1b)

**The question:** what happens when a transistor shrinks from 1 µm to 0.10 µm, and how do you fix it?

No simulation results yet. The decks, checks and plotting are ready, and this page will be updated as runs finish.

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
