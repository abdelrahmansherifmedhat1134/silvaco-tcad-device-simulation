![Silvaco TCAD device simulation](assets/banner.png)

# Silvaco TCAD Device Simulation

![ATLAS](https://img.shields.io/badge/simulator-Silvaco%20ATLAS-2458a6) ![Python](https://img.shields.io/badge/analysis-Python-2a9d6f) ![Status](https://img.shields.io/badge/projects-complete-2a9d6f)

Three silicon devices simulated in Silvaco ATLAS, each checked against hand analysis. Built for Advanced Semiconductor Devices (ECE314s) at Ain Shams University.

| Project | Status | Headline result |
| --- | --- | --- |
| [**1. PN junction**](01_pn_junction) | Complete | Peak field within 6% of theory at every bias; breakdown at −56.3 V |
| [**2. Solar cell**](02_solar_cell) | Complete | Analytical model predicts J<sub>sc</sub> within 0.1% of ATLAS |
| [**3. MOSFET**](03_mosfet) | Complete | A failing 0.10 µm transistor, redesigned to drive 4 times more current at equal leakage |

## Highlights

### An independent model that matches the simulator
The dotted line is an analytical model built only from the device's design values, the solar spectrum and silicon's optical data. It uses no simulation result, and it lands on the ATLAS curve.

<p align="center"><img src="02_solar_cell/figures/quantum_efficiency.png" width="720" alt="Quantum efficiency from ATLAS and from the analytical model"></p>

### Energy bands from darkness to open circuit
Light splits the quasi-Fermi levels. At open circuit the split equals the cell's 0.546 V output.

<p align="center"><img src="02_solar_cell/figures/band_diagrams.png" width="900" alt="Solar cell energy bands at four operating points"></p>

### Theory against simulation in the PN junction

<p align="center"><img src="01_pn_junction/figures/pn_validation.png" width="860" alt="PN junction peak field and forward current"></p>

## A second look

Finishing a project is not the same as being done with it. Before publishing, the solar cell was reread from the raw files up, and five things did not hold. Each one was fixed in its own commit instead of being quietly left alone.

The biggest: the reported 13.09% efficiency had surface reflection switched off. A bare silicon surface gives 8.33%. **[Read the full review](02_solar_cell/REVIEW.md)**

## Repository layout

```text
01_pn_junction/   ATLAS deck, bias data, figures
02_solar_cell/    baseline, QE and 21 sweep decks, data, analytical model, figures, review
03_mosfet/        27 generated decks, automatic checks, plotting, run plan
common/           shared plot style and banner
```

## Reproduce it

Figures for projects 1 and 2 are redrawn from the data in this repository, with no Silvaco licence needed:

```bash
pip install -r requirements.txt
python 01_pn_junction/plot_figures.py
python 02_solar_cell/scripts/theory.py
python 02_solar_cell/scripts/plot_figures.py
```

To rerun the simulations, open the `.in` files in DeckBuild. The simulations were run in ATLAS 5.26.1.R. Raw ATLAS outputs are left out because the decks regenerate them.

## Contributions

| Part | By |
| --- | --- |
| PN junction simulation | Yossef Medhat |
| Solar cell simulation | Abdelrahman Sherif |
| MOSFET simulation and redesigns | Abdelrahman Sherif |
| Hand analysis | The rest of Group G19 |

Electronics and Communications Engineering, Ain Shams University, Fall 2026.

## License

MIT, see [LICENSE](LICENSE). The ASTM G173 solar spectrum and the silicon optical constants (M. A. Green, 2008) belong to their sources.
