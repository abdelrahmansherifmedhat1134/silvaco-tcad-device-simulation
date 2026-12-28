"""Reads whatever results exist in ../02_sim, applies one set of extraction rules,
prints PASS/CHECK against the hand estimates and writes ../05_report/results.csv."""
import csv, math, os, sys
import numpy as np
from silvaco_io import read_log, read_dat
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.join(HERE, '..', '02_sim'); REP = os.path.join(HERE, '..', '05_report')
q, e0, VT, NI = 1.602e-19, 8.854e-14, 0.025852, 1.45e10
ES, EOX, ICC = 11.7 * e0, 3.9 * e0, 1e-7
COX = EOX / 5e-7
P = lambda n: os.path.join(SIM, n)

def idvg(name):
    d = read_log(P(name + '.log')); return d['V']['gate'], np.abs(d['I']['drain'])
def vth_cc(v, i, icc=ICC):                 # log-interpolated crossing; nan if never crossed
    l = np.log10(np.maximum(i, 1e-30)); t = math.log10(icc)
    k = np.where((l[:-1] < t) & (l[1:] >= t))[0]
    if len(k) == 0: return float('nan')
    k = k[0]; return float(v[k] + (t - l[k]) * (v[k + 1] - v[k]) / (l[k + 1] - l[k]))
def vth_lin(v, i, vd=0.05):                # tangent at max gm, VD/2 correction applied
    g = np.gradient(i, v); k = int(np.argmax(g)); return float(v[k] - i[k] / g[k] - vd / 2), k, g
def swing(v, i, lo=1e-10, hi=1e-8):
    m = (i >= lo) & (i <= hi)
    return float(1e3 * np.polyfit(np.log10(i[m]), v[m], 1)[0]) if m.sum() >= 3 else float('nan')
def at(v, i, x): return float(10 ** np.interp(x, v, np.log10(np.maximum(i, 1e-30))))
def knee(vd, i): return float(np.interp(0.95 * i[-1], i, vd))
def device(run):
    vl, il = idvg(run + '_VD005'); vh, ih = idvg(run + '_VD100'); a, b = vth_cc(vl, il), vth_cc(vh, ih)
    return dict(run=run, Vth_low=a, Vth_high=b, DIBL=1000 * (a - b) / .95, SS=swing(vl, il), Ioff=at(vh, ih, 0), Ion=at(vh, ih, 1.5), start_ok=ih[0] < ICC)
def matched_ion(run, ioff=1e-10, swing_v=1.0):
    """On-current after a fixed gate swing, starting where the device leaks ioff at VD = 1 V.
    A different gate metal slides the curve sideways, so this compares designs at equal leakage."""
    v, i = idvg(run + '_VD100'); return float(np.interp(vth_cc(v, i, ioff) + swing_v, v, i))
def have(*n): return all(os.path.exists(P(x)) for x in n)
def has_dev(r): return have(r + '_VD005.log', r + '_VD100.log')

def reverse_engineer():
    """Recover oxide thickness and body doping from terminal curves alone."""
    vg, c = read_dat(P('D1_cgg.dat')); cox = abs(c[np.argmin(vg)]) / 1e-8     # F/um -> F/cm^2 at L=1 um
    pts = [(0.0, vth_cc(*idvg('C1_L100_VD005')))] + [(s, vth_cc(*idvg(f'S3_VBm{int(s*100):03d}'))) for s in (.5, 1., 2.)]
    vsb, vth = map(np.array, zip(*pts)); na = 1e16
    for _ in range(100):
        two = 2 * VT * math.log(na / NI); r = np.sqrt(two + vsb); g = np.polyfit(r, vth, 1)[0]; na = (g * cox) ** 2 / (2 * q * ES)
    return dict(tox_nm=EOX / cox * 1e7, gamma=float(g), NA=float(na), vsb=vsb, vth=vth, root=r)

if __name__ == '__main__':
    bad = 0; rows = []
    def chk(label, val, lo, hi, unit=''):
        global bad; ok = lo <= val <= hi; bad += (not ok)
        print(f"  {'PASS ' if ok else 'CHECK'} {label}: {val:.4g} {unit} (expected {lo:g} to {hi:g})")
    man = list(csv.DictReader(open(os.path.join(HERE, '..', '01_plan', 'run_manifest.csv'))))
    print('RUN STATUS')
    for g in '12345':
        done = [m['run'] for m in man if m['gate'] == g and have(*m['outputs'].split())]
        miss = [m['run'] for m in man if m['gate'] == g and m['run'] not in done]
        print(f"  Gate {g}: {len(done)}/{len(done)+len(miss)} done" + (f"; missing {', '.join(miss)}" if miss else ''))
    if have('A0_VD005.log'):
        v, i = idvg('A0_VD005'); print('\nA0 SMOKE TEST'); chk('Vth', vth_cc(v, i), .3, .5, 'V'); chk('ID at VG=1.5, VD=0.05', i[-1], 2e-6, 1.6e-5, 'A/um')
    for tag in ('L100', 'L010'):
        base = 'C1_L100' if tag == 'L100' else 'E1_L010'; f = f'A1_{tag}_fine'
        if has_dev(base) and has_dev(f):
            a, b = device(base), device(f); print(f'\nMESH CHECK {tag} (base against fine)')
            chk('Vth change', abs(a['Vth_low'] - b['Vth_low']) * 1e3, 0, 2, 'mV'); chk('SS change', abs(a['SS'] - b['SS']), 0, 1, 'mV/dec')
            chk('DIBL change', abs(a['DIBL'] - b['DIBL']), 0, max(1, .02 * abs(b['DIBL'])), 'mV/V')
    if has_dev('C1_L100'):
        print('\nSECTION 3'); d = device('C1_L100'); v, i = idvg('C1_L100_VD005'); vl = vth_lin(v, i)[0]
        chk('Vth constant current', d['Vth_low'], .3, .5, 'V'); chk('Vth linear extrapolation', vl, .3, .55, 'V')
        chk('SS', d['SS'], 60, 75, 'mV/dec'); print(f"  On-current at VG=1.5, VD=1: {d['Ion']:.4g} A/um")
        for g in (80, 100, 120):
            if have(f'C2_VG{g:03d}.log'):
                o = read_log(P(f'C2_VG{g:03d}.log')); print(f"  Knee at VG={g/100}: {knee(o['V']['drain'], abs(o['I']['drain'])):.3f} V, VG-Vth = {g/100 - vl:.3f} V")
    if have('D1_cgg.dat'):
        vg, c = read_dat(P('D1_cgg.dat')); print('\nSECTION 4'); chk('Accumulation Cgg', abs(c[np.argmin(vg)]) * 1e15, 6.2, 7.6, 'fF/um (CoxWL = 6.91)')
    devs = [r for r in ('C1_L100', 'S6_L050', 'E1_L025', 'S6_L018', 'S6_L013', 'E1_L010', 'S4_R1', 'S4_R2', 'S4_R3', 'S4_R4', 'S4_R5', 'S7_T330', 'S7_T358') if has_dev(r)]
    if devs:
        print('\nDEVICE TABLE\n  run        Vth_low  Vth_high   DIBL     SS      Ioff       Ion')
        for r in devs:
            d = device(r); rows.append(d); print(f"  {r:9s} {d['Vth_low']:8.4f} {d['Vth_high']:8.4f} {d['DIBL']:8.1f} {d['SS']:7.1f} {d['Ioff']:10.3g} {d['Ion']:10.3g}")
            if not d['start_ok']: bad += 1; print('    CHECK: already above 1e-7 A/um at the first VD=1 point. Set a lower start voltage in make_decks.py')
    fix = [r for r in ('E1_L010', 'S4_R1', 'S4_R2', 'S4_R3', 'S4_R4') if has_dev(r)]
    if len(fix) == 5:
        print('\nRESCUE AT EQUAL LEAKAGE (1e-10 A/um at VD=1, then a 1 V gate swing)')
        for r in fix: print(f"  {r:9s} Ion {matched_ion(r)*1e6:6.0f} uA/um, {matched_ion(r)/matched_ion('E1_L010'):.1f} times the original")
    sizes = [(r, l) for r, l in (('C1_L100', 1.), ('S6_L050', .5), ('E1_L025', .25), ('S6_L018', .18), ('S6_L013', .13), ('E1_L010', .1)) if has_dev(r)]
    if len(sizes) == 6:
        print('\nROLL-OFF (Vth at VD=0.05 with the current criterion scaled by W/L, and Ion at equal leakage)')
        for r, l in sizes: print(f"  L={l:<5g} Vth {vth_cc(*idvg(r + '_VD005'), ICC / l):.4f} V, Ion {matched_ion(r)*1e6:4.0f} uA/um")
    if has_dev('E1_L010'):
        d = device('E1_L010'); m = min(x for x in (d['Vth_low'], d['Vth_high']) if x == x) if d['Vth_low'] == d['Vth_low'] else float('nan')
        if d['Vth_high'] == d['Vth_high']:
            print(f"\nE2 BIAS: VG=0.3 V is {'below' if m > .35 else 'NOT safely below'} threshold. Use:  python make_decks.py --e2vg {min(.3, math.floor((m - .05) / .05) * .05):.2f}")
    if have('D1_cgg.dat', 'C1_L100_VD005.log', 'S3_VBm050.log', 'S3_VBm100.log', 'S3_VBm200.log'):
        r = reverse_engineer(); print('\nREVERSE ENGINEERING'); chk('Oxide thickness', r['tox_nm'], 4.5, 5.6, 'nm (true 5)'); chk('Body doping', r['NA'], 7e16, 1.4e17, 'cm^-3 (true 1e17)')
    if rows:
        with open(os.path.join(REP, 'results.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=[k for k in rows[0] if k != 'start_ok'], extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    print(f'\n{bad} item(s) to check.')
