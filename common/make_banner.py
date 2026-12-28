"""Banner from the project's own data: PN peak field, solar band diagram, MOSFET cross-section."""
import csv, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); R = os.path.join(H, '..')
from style import plt
BG, FG, DIM, B, P, G, Y = '#0d1b2a', '#f4f7fb', '#8ea3bd', '#5aa9ff', '#ff7a90', '#4fd6a5', '#ffc857'
plt.rcParams.update({'figure.constrained_layout.use': False, 'axes.grid': False}); f = plt.figure(figsize=(16, 6), facecolor=BG)
f.text(.045, .86, 'Silvaco TCAD Device Simulation', color=FG, fontsize=34, weight='bold'); f.text(.046, .785, 'From a PN junction to a solar cell to a MOSFET, each checked against hand analysis', color=DIM, fontsize=16)
def ax(x, t, s):
    a = f.add_axes([x, .13, .27, .47], facecolor='none'); a.spines[:].set_visible(False); a.set(xticks=[], yticks=[]); f.text(x, .685, t, color=FG, fontsize=16, weight='bold'); f.text(x, .635, s, color=DIM, fontsize=12); return a
r = [x for x in csv.DictReader(open(R + '/01_pn_junction/data/bias_table.csv')) if x['Emax_ATLAS_kV_cm']]; a = ax(.045, '1  PN junction', 'Peak field: theory (line) and ATLAS (dots)')
u = np.linspace(-5.2, .72, 300); w = np.sqrt(2 * 11.8 * 8.854e-14 / 1.602e-19 * 1.1e-16 * (.7547 - u)); y = 2 * (.7547 - u) / w / 1e3; a.plot(u, y, color=B, lw=3); a.fill_between(u, 0, y, color=B, alpha=.12); a.plot([float(x['VA_V']) for x in r], [float(x['Emax_ATLAS_kV_cm']) for x in r], 'o', color=Y, ms=10); a.set_ylim(0, 140)
s = [x for x in csv.DictReader(open(R + '/02_solar_cell/data/profiles.csv')) if x['state'] == 'mpp']; g = lambda k: np.array([float(x[k]) for x in s]); a = ax(.365, '2  Solar cell', 'Energy bands at the maximum power point'); d = g('depth_um')
a.fill_between(d, g('Ec_eV'), 1.0, color=B, alpha=.12); a.fill_between(d, g('Ev_eV'), -1.45, color=P, alpha=.14)
for k, c, ls in (('Ec_eV', B, '-'), ('Ev_eV', P, '-'), ('Efn_eV', G, '--'), ('Efp_eV', Y, '--')): a.plot(d, g(k), ls, color=c, lw=3)
a.set(xlim=(0, 1.4), ylim=(-1.45, 1.0))
a = ax(.685, '3  MOSFET', 'Shrunk to 0.10 µm, then redesigned'); a.set(xlim=(0, 1.4), ylim=(-1.0, .34)); T = lambda *q, **k: a.text(*q, ha='center', va='center', **k); from matplotlib.patches import Rectangle as Q
for x, y, w_, h, c in ((0, -1, 1.4, 1, '#23466f'), (0, -.4, .3, .4, '#b8475c'), (1.1, -.4, .3, .4, '#b8475c'), (0, 0, 1.4, .07, '#d9b65a'), (.3, .07, .8, .16, '#aeb9c7'), (.02, 0, .2, .12, '#aeb9c7'), (1.18, 0, .2, .12, '#aeb9c7')): a.add_patch(Q((x, y), w_, h, color=c, lw=0))
T(.7, .15, 'Gate', color=BG, weight='bold', fontsize=13); T(.15, -.2, 'n⁺', color=FG, fontsize=15); T(1.25, -.2, 'n⁺', color=FG, fontsize=15); T(.7, -.62, 'p-type silicon', color=FG, fontsize=14); a.plot([.3, 1.1], [-.03, -.03], color=G, lw=5, solid_capstyle='butt'); T(.7, -.13, 'channel', color=G, fontsize=12)
f.savefig(R + '/assets/banner.png', dpi=110, facecolor=BG); print('banner written')
