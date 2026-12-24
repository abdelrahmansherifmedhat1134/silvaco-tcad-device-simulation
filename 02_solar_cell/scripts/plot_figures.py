"""Redraws every solar cell figure from ../data. No ATLAS files needed."""
import csv, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', '..', 'common'), H]
from style import *
import theory as T
DAT, OUT = os.path.join(H, '..', 'data'), os.path.join(H, '..', 'figures'); os.makedirs(OUT, exist_ok=True)
rd = lambda n: list(csv.DictReader(open(os.path.join(DAT, n)))); col = lambda r, k: np.array([float(x[k]) for x in r])
def save(f, n): f.savefig(os.path.join(OUT, n + '.png')); plt.close(f)
L, K, Q, P, S = rd('jv_light.csv'), rd('jv_dark.csv'), rd('qe.csv'), rd('profiles.csv'), rd('sweeps.csv')
v, j, p = col(L, 'V'), col(L, 'J_mA_cm2'), col(L, 'P_mW_cm2'); k = p.argmax(); voc = np.interp(0, -j, v)

f, a = plt.subplots(figsize=(8, 4.8)); a.plot(v, j, color=BLUE); a.fill_between([0, v[k]], 0, j[k], color=BLUE, alpha=.10); a.plot(v[k], j[k], 'o', color=RED, ms=9, zorder=5)
a.annotate(f'Maximum power\n{v[k]:.3f} V, {j[k]:.1f} mA/cm²\n{p[k]:.2f} mW/cm²', (v[k], j[k]), (.04, 19), arrowprops=dict(arrowstyle='-', color=GREY)); b = a.twinx(); b.plot(v, p, '--', color=AMBER); b.set_ylabel('Power (mW/cm²)', color=AMBER); b.set_ylim(0, 16); b.grid(False)
a.set(xlim=(0, .58), ylim=(0, 34), xlabel='Voltage (V)', ylabel='Current density (mA/cm²)'); a.set_title('J–V and P–V under AM1.5G, reflection off'); save(f, 'jv_pv')

f, ax = plt.subplots(1, 2, figsize=(12, 4.4)); vd, jd = col(K, 'V'), col(K, 'J_A_cm2'); m = vd > .04
ax[0].plot(v, j, color=BLUE, label='Illuminated (ATLAS)'); ax[0].plot(vd, j[0] - jd * 1e3, '--', color=RED, label='$J_{sc}$ − dark curve'); ax[0].set(xlim=(0, .6), ylim=(-10, 34), xlabel='Voltage (V)', ylabel='J (mA/cm²)'); ax[0].set_title('Superposition holds'); ax[0].legend(loc='lower left')
w = (vd >= .25) & (vd <= .45); g, i0 = np.polyfit(vd[w], np.log(jd[w]), 1); ax[1].semilogy(vd[m], jd[m], color=BLUE, label='Dark curve (ATLAS)'); ax[1].semilogy(vd[m], np.exp(i0 + g * vd[m]), '--', color=RED, label=f'Fit 0.25–0.45 V: n = {1/(g*T.VT):.3f}'); ax[1].set(xlabel='Voltage (V)', ylabel='J (A/cm²)'); ax[1].set_title('Dark J–V'); ax[1].legend(); save(f, 'superposition_dark')

lam, e, i, r = (col(Q, x) for x in ('wavelength_um', 'EQE', 'IQE', 'optical_loss')); tl, _, tr, ta = T.optics(181); tq = T.iqe(ta) * (1 - tr)
f, a = plt.subplots(figsize=(8, 4.8)); a.fill_between(lam, 1 - r, 1, color=GREY, alpha=.18, label='Lost to reflection and transmission'); a.plot(lam, i, color=GREEN, label='Internal QE (ATLAS)'); a.plot(lam, e, color=BLUE, label='External QE (ATLAS)'); a.plot(tl, tq, ':', color='k', lw=1.8, label='External QE (analytical model)')
a.set(xlim=(.3, 1.2), ylim=(0, 1), xlabel='Wavelength (µm)', ylabel='Quantum efficiency'); a.set_title('Quantum efficiency with bare-silicon reflection on'); a.legend(loc='upper right', fontsize=9, frameon=True); save(f, 'quantum_efficiency')

f, ax = plt.subplots(1, 4, figsize=(14, 4.2), sharey=True)
for a, (n, t) in zip(ax, (('eq', 'Dark, equilibrium'), ('sc', 'Short circuit'), ('mpp', 'Maximum power'), ('oc', 'Open circuit'))):
    s = [x for x in P if x['state'] == n]; y = col(s, 'depth_um')
    for c_, q_, l_, ls in ((BLUE, 'Ec_eV', '$E_C$', '-'), (RED, 'Ev_eV', '$E_V$', '-'), (GREEN, 'Efn_eV', '$E_{Fn}$', '--'), (AMBER, 'Efp_eV', '$E_{Fp}$', ':')): a.plot(y, col(s, q_), ls, color=c_, label=l_)
    a.axvline(.3, color=GREY, lw=.8); a.set(xlim=(0, 1.5), xlabel='Depth (µm)'); a.set_title(t)
ax[0].set_ylabel('Energy (eV)'); ax[0].legend(fontsize=9); save(f, 'band_diagrams')

f, ax = plt.subplots(1, 2, figsize=(12, 4.4)); s = [x for x in P if x['state'] == 'eq']; y = col(s, 'depth_um')
ax[0].semilogy(y, np.maximum(col(s, 'n_cm3'), 1), color=BLUE, label='Electrons'); ax[0].semilogy(y, np.maximum(col(s, 'p_cm3'), 1), color=RED, label='Holes'); ax[0].set(xlim=(0, 1.2), xlabel='Depth (µm)', ylabel='Concentration (cm$^{-3}$)'); ax[0].set_title('Carriers at equilibrium'); ax[0].legend()
for (n, t), c_ in zip((('eq', 'Equilibrium'), ('mpp', 'Maximum power'), ('oc', 'Open circuit')), C): s = [x for x in P if x['state'] == n]; ax[1].plot(col(s, 'depth_um'), col(s, 'Ey_V_cm') / 1e3, color=c_, label=t)
ax[1].set(xlim=(.2, .8), xlabel='Depth (µm)', ylabel='Electric field (kV/cm)'); ax[1].set_title('Field weakens under forward bias'); ax[1].legend(); save(f, 'carriers_field')

G = lambda n: [x for x in S if x['sweep'] == n]
f, ax = plt.subplots(1, 2, figsize=(12, 4.4)); s = G('intensity'); x, y = col(s, 'value'), col(s, 'Voc_V'); g, b0 = np.polyfit(np.log(x), y, 1); ax[0].semilogx(x, y, 'o', color=BLUE, ms=8, label='ATLAS'); ax[0].semilogx(x, g * np.log(x) + b0, '--', color=RED, label=f'Fit: n = {g/T.VT:.3f}'); ax[0].set(xlabel='Light intensity (suns)', ylabel='$V_{oc}$ (V)'); ax[0].set_title('$V_{oc}$ rises with the log of intensity'); ax[0].legend()
s = G('temperature'); x, y = col(s, 'value'), col(s, 'Voc_V'); g, b0 = np.polyfit(x, y, 1); ax[1].plot(x, y, 'o', color=BLUE, ms=8, label='ATLAS'); ax[1].plot(x, g * x + b0, '--', color=RED, label=f'Fit: {g*1e3:.2f} mV/K (theory −2.34)'); ax[1].set(xlabel='Temperature (K)', ylabel='$V_{oc}$ (V)'); ax[1].set_title('$V_{oc}$ falls with temperature'); ax[1].legend(); save(f, 'intensity_temperature')

f, ax = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
for a, (n, xl, t, lg), c_ in zip(ax, (('base_lifetime', 'Base lifetime (s)', 'Better material', 1), ('base_thickness', 'Base thickness (µm)', 'Thicker base', 0), ('emitter_depth', 'Emitter depth (µm)', 'Shallower emitter', 0)), C):
    s = G(n); a.plot(col(s, 'value'), col(s, 'efficiency_pct'), 'o-', color=c_, ms=8); a.set_xlabel(xl); a.set_title(t); a.axhline(13.09, color=GREY, ls=':', lw=1); lg and a.set_xscale('log')
ax[0].set_ylabel('Efficiency, reflection off (%)'); save(f, 'design_sweeps'); print('8 figures written')
