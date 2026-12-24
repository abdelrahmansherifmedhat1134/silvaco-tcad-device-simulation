"""Redraws the PN junction summary figures from data/bias_table.csv (values from the project report)."""
import csv, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'common'))
from style import *
R = list(csv.DictReader(open(os.path.join(H, 'data', 'bias_table.csv')))); g = lambda k, r: np.array([float(x[k]) for x in r])
F = [x for x in R if x['Emax_ATLAS_kV_cm']]; V = g('VA_V', F)
f, ax = plt.subplots(1, 2, figsize=(12, 4.5)); vb, e, q = .7547, 11.8 * 8.854e-14, 1.602e-19; u = np.linspace(-5, .7, 300); W = np.sqrt(2 * e / q * (1e-17 + 1e-16) * (vb - u))
ax[0].plot(u, 2 * (vb - u) / W / 1e3, color=RED, label='Depletion approximation'); ax[0].plot(V, g('Emax_ATLAS_kV_cm', F), 'o', color=BLUE, ms=8, label='ATLAS'); ax[0].set(xlabel='Applied voltage (V)', ylabel='Peak field (kV/cm)'); ax[0].set_title('Peak field: theory against simulation'); ax[0].legend()
s = [x for x in R if float(x['VA_V']) >= .2]; x, y = g('VA_V', s), g('J_ATLAS_A_cm2', s); ax[1].semilogy(x, y, 'o-', color=BLUE, ms=8, label='ATLAS'); t = np.linspace(.4, .72, 50); ax[1].semilogy(t, .4663 * np.exp((t - .6) / .025852), '--', color=RED, label='Slope for n = 1'); t = np.linspace(.2, .5, 50); ax[1].semilogy(t, 1.824e-6 * np.exp((t - .2) / .051704), ':', color=GREEN, label='Slope for n = 2')
ax[1].set(xlabel='Forward voltage (V)', ylabel='Current density (A/cm²)', ylim=(1e-7, 1e3)); ax[1].set_title('Forward current'); ax[1].legend(); f.savefig(os.path.join(H, 'figures', 'pn_validation.png')); print('1 figure written')
