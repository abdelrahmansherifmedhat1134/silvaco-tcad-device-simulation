# Figures by brief section

| Brief | Figure | Runs |
| --- | --- | --- |
| 1 | 01_structure_mesh_doping (add a TonyPlot view too) | A0 |
| 2 | 02_bands_vs_depth, 03_carriers_vs_depth, 04_vertical_field | B1_B2 |
| 2 | 05_channel_band_field | B1_B2 |
| 3a | 06_idvg_L100, 07_vth_extrapolation | C1_L100 |
| 3b | SS from results.csv | C1_L100 |
| 3c | 08_idvd | C2 |
| 3d | 09_long_channel_comparison | C1_L100, S1 |
| 4 | 10_cgg | D1, optional S2 |
| 5 | 11_short_channel_idvg and the table in results.csv | C1_L100, E1 |
| 5 | 12_dibl_barrier | E2 |
| Beyond | 13_rescue_idvg, 14_rescue_ion_ioff (DIBL, leakage, and drive at equal leakage) | E1_L010, S4 |
| Beyond | 15_reverse_engineering | C1_L100, D1, S3 |
| Optional | 16_barrier_landscape, 17_rolloff, 18_temperature | S5, S6, S7 |

Decision: Python for the main curves, plus one TonyPlot view each of (1) the structure (`A0_eq.str`), (2) a depth cutline, (3) a channel cutline and (4) an ID-VG overlay.
