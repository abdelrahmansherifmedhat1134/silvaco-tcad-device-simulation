"""Draws every figure whose data exists in ../02_sim into ../04_figures. Missing runs are skipped."""
import os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from silvaco_io import Structure, read_log, read_dat
import analyze as A
OUT = os.path.join(A.HERE, '..', '04_figures')
# Sized for an A4 page: 6.5 in wide with 8 to 9 pt text, so nothing shrinks when placed in the report
from matplotlib.font_manager import fontManager
FONT = next(n for n in ('Arial', 'Liberation Sans', 'DejaVu Sans') if n in {f.name for f in fontManager.ttflist})
plt.rcParams.update({'font.family': FONT, 'mathtext.fontset': 'custom', 'mathtext.rm': FONT, 'mathtext.it': FONT + ':italic', 'mathtext.bf': FONT + ':bold', 'font.size': 8.5, 'axes.titlesize': 9, 'legend.fontsize': 7.5, 'axes.linewidth': .7, 'axes.grid': True, 'grid.alpha': .3, 'grid.linewidth': .5, 'savefig.dpi': 300, 'lines.linewidth': 1.4, 'lines.markersize': 4.5, 'figure.constrained_layout.use': True})
sci = lambda v: '{}×10$^{{{}}}$'.format(*(lambda m, e: (m, int(e)))(*f'{v:.1e}'.split('e')))
AC = C = ['#1f4e9c', '#d1495b', '#2a9d6f', '#e08e1b', '#6b4fa0']
made, skipped = [], []
def fig(name, *need):
    def deco(fn):
        if not A.have(*need): skipped.append(name); return
        f = fn(); f.savefig(os.path.join(OUT, name + '.png'), dpi=300); plt.close(f); made.append(name)
    return deco
S = lambda n: Structure(A.P(n))
VD = (('VD005', '0.05 V', '-'), ('VD100', '1 V', '--'))

@fig('01_structure_mesh_doping', 'A0_eq.str')
def _():
    s = S('A0_eq.str'); net = s.get('ND') - s.get('NA'); f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75))
    xs, ys = np.unique(np.round(s.x, 9)), np.unique(np.round(s.y, 9))
    for a, ym in ((ax[0], .6), (ax[1], .06)):
        t = a.tripcolor(s.x, s.y, np.sign(net) * np.log10(np.maximum(abs(net), 1)), cmap='RdBu_r', shading='gouraud', vmin=-21, vmax=21)
        a.axhspan(-.005, 0, color='#e8c468'); a.plot([.2, 1.2], [-.0055, -.0055], color='k', lw=2.5, solid_capstyle='butt')
        a.set(xlim=(0, 1.4), ylim=(ym, -.02 * (ym / .1) ** .5), xlabel='x (µm)', ylabel='Depth y (µm)'); a.grid(False)
    ax[0].text(.7, .3, 'p-body, $10^{17}$ cm$^{-3}$', ha='center', color='w'); ax[0].text(.02, .07, 'Source n$^+$', color='w', fontsize=7); ax[0].text(1.38, .07, 'Drain n$^+$', color='w', ha='right', fontsize=7); ax[0].text(.7, .58, 'Substrate contact (bottom)', ha='center', color='w')
    for a in ax: a.plot([0, .15], [0, 0], color='#777', lw=2.5); a.plot([1.25, 1.4], [0, 0], color='#777', lw=2.5)
    ax[1].vlines(xs, 0, .06, color='k', lw=.12); ax[1].hlines(ys[ys <= .06], 0, 1.4, color='k', lw=.12)
    for x, w in ((.1, 'n$^+$'), (1.3, 'n$^+$')): ax[1].text(x, .014, w, ha='center', color='w', weight='bold', fontsize=7)
    for a in ax: a.text(.7, -.008, 'Gate', ha='center', va='bottom')
    [a.set_xticks([0, .2, .7, 1.2, 1.4]) for a in ax]; ax[0].set_title('Full device'); ax[1].set_title('Top 60 nm with mesh'); f.colorbar(t, ax=ax, label='sign × log$_{10}$|net doping (cm$^{-3}$)|'); return f

BI = (('B1_VGm150.str', '−1.5 V'), ('B1_VG0000.str', '0 V'), ('B1_VG0030.str', '0.3 V'), ('B1_VG0120.str', '1.2 V'))
BN = [b[0] for b in BI]
@fig('02_bands_vs_depth', *BN)
def _():
    f, axs = plt.subplots(2, 2, figsize=(6.5, 3.55), sharex=True, sharey=True); ax = axs.ravel()
    for a, (n, l) in zip(ax, BI):
        s = S(n)
        for k, c in (('Ec', C[0]), ('Ev', C[1])): y, v, _x = s.vcut(.7, k); a.plot(y * 1e3, v, color=c, label={'Ec': '$E_C$', 'Ev': '$E_V$'}[k])
        a.axhline(0, color='k', ls=':', label='$E_F$'); a.set(xlim=(0, 200), title=f'$V_G$ = {l}')
    [a.set_ylabel('Energy (eV)') for a in axs[:, 0]]; [a.set_xlabel('Depth (nm)') for a in axs[1]]; ax[0].legend(); return f
@fig('03_carriers_vs_depth', *BN)
def _():
    f, axs = plt.subplots(2, 2, figsize=(6.5, 3.55), sharex=True, sharey=True); ax = axs.ravel()
    for a, (n, l) in zip(ax, BI):
        s = S(n)
        for k, c, t in (('n', C[0], 'Electrons'), ('p', C[1], 'Holes')): y, v, _x = s.vcut(.7, k); a.semilogy(y * 1e3, np.maximum(v, 1e-5), color=c, label=t)
        a.axhline(1e17, color='k', ls=':', label='$N_A$'); a.set(xlim=(0, 200), ylim=(1e2, 1e21), title=f'$V_G$ = {l}')
    [a.set_ylabel('Concentration (cm$^{-3}$)') for a in axs[:, 0]]; [a.set_xlabel('Depth (nm)') for a in axs[1]]; ax[0].legend(); return f
@fig('04_vertical_field', *BN)
def _():
    f, a = plt.subplots(figsize=(4.8, 3.1))
    for (n, l), c in zip(BI, C): y, v, _x = S(n).vcut(.7, 'Ey'); a.plot(y * 1e3, v / 1e3, color=c, label=f'$V_G$ = {l}')
    a.set(xlim=(0, 120), xlabel='Depth (nm)', ylabel='$E_y$ (kV/cm), positive = into silicon'); a.legend(); return f
@fig('05_channel_band_field', 'B1_VG0120.str', 'B2_VG0120_VD100.str')
def _():
    f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75))
    for n, l, c in (('B1_VG0120.str', '0 V', C[0]), ('B2_VG0120_VD100.str', '1 V', C[1])):
        s = S(n); x, v, _y = s.hcut(.002, 'Ec'); ax[0].plot(x, v, color=c, label=f'$V_D$ = {l}'); x, v, _y = s.hcut(.002, 'Ex'); ax[1].plot(x, v / 1e3, color=c, label=f'$V_D$ = {l}')
    ax[0].set(xlabel='x (µm)', ylabel='$E_C$ (eV)'); ax[1].set(xlabel='x (µm)', ylabel='$E_x$ (kV/cm)')
    for a in ax: [a.axvline(v, color='k', ls=':', lw=.9) for v in (.2, 1.2)]; a.legend()
    return f
@fig('06_idvg_L100', 'C1_L100_VD005.log', 'C1_L100_VD100.log')
def _():
    f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75))
    for (t, l, ls), c in zip(VD, C):
        v, i = A.idvg('C1_L100_' + t); ax[0].plot(v, i * 1e6, color=c, label=f'$V_D$ = {l}'); ax[1].semilogy(v, i, color=c, label=f'$V_D$ = {l}, $V_{{th}}$ = {A.vth_cc(v, i):.3f} V')
    ax[1].axhline(1e-7, color='k', ls=':'); ax[0].set(xlabel='$V_G$ (V)', ylabel='$I_D$ (µA/µm)'); ax[1].set(xlabel='$V_G$ (V)', ylabel='$I_D$ (A/µm)'); [a.legend() for a in ax]; return f
@fig('07_vth_extrapolation', 'C1_L100_VD005.log')
def _():
    v, i = A.idvg('C1_L100_VD005'); vt, k, g = A.vth_lin(v, i); f, a = plt.subplots(figsize=(4.8, 3.1)); x0 = vt + .025
    a.plot(v, i * 1e6, color=C[0], label='$I_D$'); xx = np.array([x0, min(v[k] + .4, 1.5)]); a.plot(xx, (i[k] + g[k] * (xx - v[k])) * 1e6, '--', color=C[1], label=f'Tangent: $V_{{th}}$ = {vt:.3f} V'); a.set(xlabel='$V_G$ (V)', ylabel='$I_D$ (µA/µm)', ylim=(0, None))
    b = a.twinx(); b.plot(v, g * 1e6, color=C[2]); b.set_ylim(0, 14); a.set_ylim(0, 14); b.set_ylabel('$g_m$ (µS/µm)', color=C[2]); b.grid(False); a.legend(loc='upper left'); return f
@fig('08_idvd', 'C2_VG080.log', 'C2_VG100.log', 'C2_VG120.log')
def _():
    f, a = plt.subplots(figsize=(4.8, 3.1))
    for g, c in zip((80, 100, 120), C):
        o = read_log(A.P(f'C2_VG{g:03d}.log')); vd, i = o['V']['drain'], abs(o['I']['drain']); k = A.knee(vd, i); a.plot(vd, i * 1e6, color=c, label=f'$V_G$ = {g/100} V'); a.plot(k, np.interp(k, vd, i) * 1e6, 'o', color=c)
    a.plot([], [], 'ko', label='Knee (95% of $I_D$ at 1.5 V)'); a.text(.13, 40, 'Linear', ha='center', style='italic'); a.text(1.1, 43, 'Saturation', ha='center', style='italic'); a.set(xlabel='$V_D$ (V)', ylabel='$I_D$ (µA/µm)'); a.set_ylim(0, 82); a.legend(loc='upper left', ncol=2); return f
@fig('09_long_channel_comparison', 'C1_L100_VD005.log', 'S1_VD005.log')
def _():
    f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75), sharey=True)
    for a, r, t, c in ((ax[0], 'C1_L100_VD005', 'CVT mobility', C[0]), (ax[1], 'S1_VD005', 'Constant mobility, 300 cm²/V·s', C[2])):
        v, i = A.idvg(r); vt = A.vth_lin(v, i)[0]; m = v > vt + .025; a.plot(v, i * 1e6, color=c, label='ATLAS')
        a.plot(v[m], 300 * A.COX * ((v[m] - vt) * .05 - .00125) * 1e6, '--', color=C[1], label=f'Equation, µ = 300, $V_{{th}}$ = {vt:.3f} V'); a.set(title=t, xlabel='$V_G$ (V)', ylim=(0, 13)); a.legend(loc='upper left')
    ax[0].set_ylabel('$I_D$ (µA/µm)'); return f
@fig('10_cgg', 'D1_cgg.dat')
def _():
    f, a = plt.subplots(figsize=(4.8, 3.1)); v, c = read_dat(A.P('D1_cgg.dat')); a.plot(v, abs(c) * 1e15, color=C[0], label='MOSFET, 1 MHz')
    for r, l, k in (('S2_HF', 'MOS capacitor, 1 MHz', C[1]), ('S2_LF', 'MOS capacitor, 0.01 Hz', C[2])):
        if A.have(r + '_cgg.dat'):
            v, c = read_dat(A.P(r + '_cgg.dat')); c = abs(c) * 1e15
            # Above 0.45 V the 0.01 Hz solution breaks charge balance (gate and substrate capacitance differ), so show points, not a line.
            ok = v < .46 if r == 'S2_LF' else v < 9
            a.plot(v[ok], c[ok], '--', color=k, label=l)
            if not ok.all(): a.plot(v[~ok], c[~ok], 'o', ms=2.8, mfc='none', color=k, label='0.01 Hz, noisy solution')
    a.axhline(6.906, color='k', ls=':', label='$C_{ox}WL$ = 6.91 fF/µm'); a.set(xlabel='$V_G$ (V)', ylabel='$C_{gg}$ (fF/µm)', ylim=(0, 10))
    for x0, x1, c, t in ((-2, -.63, AC[1], 'Accumulation'), (-.63, .46, AC[0], 'Depletion'), (.46, 1.5, AC[2], 'Inversion')): a.axvspan(x0, x1, color=c, alpha=.08, lw=0); a.text((x0 + x1) / 2, 7.2, t, ha='center')
    a.legend(loc='upper center', ncol=2, fontsize=6.8); return f
def overlay(items, title=None):
    f, a = plt.subplots(figsize=(5.2, 3.5))
    for (r, l), c in zip(items, C):
        for t, vl, ls in VD: v, i = A.idvg(f'{r}_{t}'); a.semilogy(v, i, ls, color=c, label=l if ls == '-' else None)
    a.axhline(1e-7, color='k', ls=':', lw=1); a.plot([], [], 'k-', label='$V_D$ = 0.05 V'); a.plot([], [], 'k--', label='$V_D$ = 1 V'); a.set(xlabel='$V_G$ (V)', ylabel='$I_D$ (A/µm)', ylim=(1e-14, 1e-2)); a.legend(fontsize=7.5); return f
E1 = [('C1_L100', 'L = 1.00 µm'), ('E1_L025', 'L = 0.25 µm'), ('E1_L010', 'L = 0.10 µm')]
lg = lambda I: [f'{r}_{t}.log' for r, _l in I for t in ('VD005', 'VD100')]
@fig('11_short_channel_idvg', *lg(E1))
def _(): return overlay(E1)
@fig('12_dibl_barrier', 'E2_VD005.str', 'E2_VD100.str')
def _():
    f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75), sharey=True)
    for a, y, t in ((ax[0], .002, 'At the surface (2 nm deep)'), (ax[1], .02, 'Below the surface (20 nm deep)')):
        top = []
        for n, l, c in (('VD005', '0.05 V', C[0]), ('VD100', '1 V', C[1])):
            x, v, _y = S(f'E2_{n}.str').hcut(y, 'Ec'); m = (x >= .2) & (x <= .3); top.append(v[m].max()); a.plot(x, v, color=c, label=f'$V_D$ = {l}, peak {top[-1]:.2f} eV')
        [a.axvline(v, color='k', ls=':', lw=.9) for v in (.2, .3)]; a.set(xlabel='x (µm)', title=f'{t}: drops {1e3 * (top[0] - top[1]):.0f} meV'); a.legend(loc='lower left', fontsize=7.5)
    ax[0].set_ylabel('$E_C$ (eV)'); return f
R = [('E1_L010', 'Original'), ('S4_R1', '2 nm oxide'), ('S4_R2', '5×10$^{17}$ body'), ('S4_R3', 'Both'), ('S4_R4', 'Double gate')]
@fig('13_rescue_idvg', *lg(R))
def _(): return overlay(R)
@fig('14_rescue_ion_ioff', *lg(R))
def _():
    f, ax = plt.subplots(3, 1, figsize=(5.4, 4.1)); n = ['Original', '2 nm oxide', '5×10$^{17}$ body', 'Both', 'Double gate']; D = [A.device(r) for r, _l in R]; M = [A.matched_ion(r) * 1e6 for r, _l in R]
    for a, y, t, fm in ((ax[0], [d['DIBL'] for d in D], 'DIBL (mV/V), lower is better', '{:.0f}'), (ax[1], [d['Ioff'] for d in D], '$I_{OFF}$ (A/µm) at $V_G$ = 0, lower is better', sci), (ax[2], M, '$I_{ON}$ (µA/µm) at equal leakage of $10^{-10}$ A/µm, higher is better', '{:.0f}')):
        a.bar(range(5), y, color=C); a.set_xticks(range(5), n); a.set_title(t); a.grid(False, axis='x')
        for k, v in enumerate(y): a.text(k, v, fm(v) if callable(fm) else fm.format(v), ha='center', va='bottom', fontsize=7)
    ax[1].set_yscale('log'); ax[1].set_ylim(1e-14, 1e-6); ax[1].set_yticks([1e-14, 1e-12, 1e-10, 1e-8, 1e-6]); ax[0].set_ylim(0, 230); ax[2].set_ylim(0, 650); return f
@fig('15_reverse_engineering', 'D1_cgg.dat', 'C1_L100_VD005.log', 'S3_VBm050.log', 'S3_VBm100.log', 'S3_VBm200.log')
def _():
    r = A.reverse_engineer(); f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75))
    for n, s, c in zip(['C1_L100_VD005', 'S3_VBm050', 'S3_VBm100', 'S3_VBm200'], r['vsb'], C): ax[0].semilogy(*A.idvg(n), color=c, label=f'$V_B$ = {"−" if s else ""}{s:g} V')
    ax[0].axhline(1e-7, color='k', ls=':'); ax[0].set(xlabel='$V_G$ (V)', ylabel='$I_D$ (A/µm)', ylim=(1e-14, 1e-4)); ax[0].legend()
    b = np.polyfit(r['root'], r['vth'], 1); ax[1].plot(r['root'], r['vth'], 'o', color=C[0]); ax[1].plot(r['root'], np.polyval(b, r['root']), '--', color=C[1], label=f"γ = {r['gamma']:.3f} √V\n$N_A$ = {r['NA']/1e17:.2f}×10$^{{17}}$ cm$^{{-3}}$ (true 1.00)\n$t_{{ox}}$ = {r['tox_nm']:.2f} nm (true 5)")
    ax[1].set(xlabel='$\\sqrt{2\\phi_F + V_{SB}}$ (√V)', ylabel='$V_{th}$ (V)'); ax[1].legend(); return f
@fig('16_barrier_landscape', 'S5_L100_VD005.str', 'S5_L100_VD100.str', 'E2_VD005.str', 'E2_VD100.str')
def _():
    f = plt.figure(figsize=(6.5, 5.4), layout='none'); f.subplots_adjust(left=.01, right=.95, bottom=.06, top=.95, wspace=.12, hspace=.18)
    for k, (n, t) in enumerate((('S5_L100_VD005', 'L = 1.00 µm, $V_D$ = 0.05 V'), ('S5_L100_VD100', 'L = 1.00 µm, $V_D$ = 1 V'), ('E2_VD005', 'L = 0.10 µm, $V_D$ = 0.05 V'), ('E2_VD100', 'L = 0.10 µm, $V_D$ = 1 V')), 1):
        s = S(n + '.str'); m = s.y <= .1; a = f.add_subplot(2, 2, k, projection='3d'); a.plot_trisurf(s.x[m], s.y[m] * 1e3, s.get('Ec')[m], cmap='viridis', linewidth=0, vmin=-1.1, vmax=1); a.set(xlabel='x (µm)', ylabel='Depth (nm)', title=t, zlim=(-1.1, 1)); a.set_zlabel('$E_C$ (eV)', labelpad=1); a.view_init(28, -60); a.tick_params(labelsize=6.5, pad=-1); a.xaxis.labelpad = a.yaxis.labelpad = -2; a.locator_params(nbins=5)
    return f
RO = [('C1_L100', 1.), ('S6_L050', .5), ('E1_L025', .25), ('S6_L018', .18), ('S6_L013', .13), ('E1_L010', .1)]
@fig('17_rolloff', *lg(RO))
def _():
    d = [A.device(r) for r, _l in RO]; L = np.array([l for _r, l in RO]); f, ax = plt.subplots(1, 3, figsize=(6.5, 2.7))
    sc = [A.vth_cc(*A.idvg(r + '_VD005'), 1e-7 / l) for r, l in RO]
    ax[0].plot(L, [x['Vth_low'] for x in d], 'o-', color=C[0], label='$V_D$ = 0.05 V'); ax[0].plot(L, [x['Vth_high'] for x in d], 's-', color=C[1], label='$V_D$ = 1 V')
    ax[0].plot(L, sc, 'o--', mfc='none', color=C[0], label='0.05 V, scaled')
    ax[1].plot(L, [x['DIBL'] for x in d], 'o-', color=C[2]); ax[1].axhline(100, color='k', ls=':', label='100 mV/V'); ax[1].axvline(.186, color='#777', ls='--', lw=1, label='Brews, 0.19 µm'); ax[1].legend(fontsize=6.5); ax[1].set_ylim(0, 200)
    ax[2].plot(L, [A.matched_ion(r) * 1e6 for r, _l in RO], 'o-', color=C[3]); ax[2].set_ylim(0, 240)
    for a, t in zip(ax, ('Threshold', 'DIBL', '$I_{ON}$ at equal leakage')):
        a.set_xscale('log'); a.set_xticks(L, [f'{l:g}' for l in L], fontsize=6); a.minorticks_off(); a.set(xlabel='L (µm)', title=t)
    ax[0].set(ylabel='$V_{th}$ (V)', ylim=(0, .5)); ax[0].legend(loc='lower right', fontsize=6.5); ax[1].set_ylabel('DIBL (mV/V)'); ax[2].set_ylabel('$I_{ON}$ (µA/µm)'); return f
T = [('C1_L100', '300 K'), ('S7_T330', '330 K'), ('S7_T358', '358 K')]
@fig('18_temperature', *lg(T))
def _():
    f, ax = plt.subplots(1, 2, figsize=(6.5, 2.75))
    for (r, l), c in zip(T, C):
        v, i = A.idvg(r + '_VD100'); ss = A.swing(*A.idvg(r + '_VD005')); ax[0].semilogy(v, i, color=c, label=f'{l}, SS = {ss:.1f} mV/dec'); ax[1].plot(v, i * 1e6, color=c, label=l)
    (v, a3), (v2, a4) = A.idvg('C1_L100_VD100'), A.idvg('S7_T358_VD100'); g = np.linspace(.5, 1, 501); z = g[np.argmin(abs(np.interp(g, v, a3) - np.interp(g, v2, a4)))]
    ax[1].plot(z, np.interp(z, v, a3) * 1e6, 'ko', ms=6, mfc='none', label=f'Curves cross at {z:.2f} V'); ax[0].set_ylim(1e-14, 1e-3); [a.set_title('$V_D$ = 1 V') for a in ax]
    ax[0].set(xlabel='$V_G$ (V)', ylabel='$I_D$ (A/µm)'); ax[1].set(xlabel='$V_G$ (V)', ylabel='$I_D$ (µA/µm)'); [a.legend() for a in ax]; return f
print(f'{len(made)} figures written:', ', '.join(made)); print('Skipped, data missing:', ', '.join(skipped) or 'none')
