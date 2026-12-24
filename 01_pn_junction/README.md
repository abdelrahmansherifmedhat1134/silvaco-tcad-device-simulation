# 1. PN junction

An abrupt silicon junction followed from equilibrium through forward and reverse bias to avalanche breakdown.

**Simulation by Yossef Medhat. Hand analysis by the rest of Group G19.**

| Setting | Value |
| --- | --- |
| Doping | N<sub>A</sub> = 10¹⁷ cm⁻³, N<sub>D</sub> = 10¹⁶ cm⁻³ |
| Size | 100 µm long, junction at 50 µm |
| Temperature | 300 K |
| Models | Doping- and field-dependent mobility, SRH, Auger, Selberherr impact ionisation |

## Results

| Quantity | Theory | ATLAS | Difference |
| --- | --- | --- | --- |
| Built-in potential | 0.7547 V | 0.752 V | 0.4% |
| Peak field, 0 V | 45.87 kV/cm | 43.99 kV/cm | 4.1% |
| Peak field, −5 V | 126.67 kV/cm | 125.64 kV/cm | 0.8% |
| Breakdown voltage | about −60 V (empirical) | −56.25 V | 6.2% |

![Theory against simulation](figures/pn_validation.png)

- **Reverse bias** widens the depletion region, so the depletion approximation gets more accurate and the error drops below 1%.
- **Forward current** bends away from the ideal slope above 0.6 V, where injected holes become comparable to the n-side doping and series resistance matters.

## Inside the device

| | |
| --- | --- |
| ![Bands at equilibrium](figures/tonyplot/bands_equilibrium.png) Bands at equilibrium | ![Carriers at equilibrium](figures/tonyplot/carriers_equilibrium.png) Carriers at equilibrium |
| ![Field under forward bias](figures/tonyplot/field_forward_bias.png) Field shrinks, 0 to 0.8 V | ![Field under reverse bias](figures/tonyplot/field_reverse_bias.png) Field grows, 0 to −5 V, then breakdown |
| ![Bands under reverse bias](figures/tonyplot/bands_reverse_bias.png) Bands under reverse bias | ![Avalanche current](figures/tonyplot/avalanche_iv.png) Avalanche near −56 V |

These are TonyPlot exports. Horizontal axes show position in µm, except the avalanche plot, which shows anode voltage.

**Files:** [`decks/pn_junction.in`](decks/pn_junction.in) runs every case. [`data/bias_table.csv`](data/bias_table.csv) holds the values behind the summary figure.
