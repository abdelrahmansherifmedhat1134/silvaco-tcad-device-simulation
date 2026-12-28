"""Writes every ATLAS deck into ../02_sim. Change settings here, never in a .in file.
   python make_decks.py              normal use
   python make_decks.py --e2vg -0.1  after E1, set the gate bias for the barrier runs (E2, S5)"""
import argparse, csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); SIM = os.path.join(HERE, '..', '02_sim')

DEV = dict(L=1.0, tox=0.005, NA=1e17, NSD=1e20, xj=0.025, WF=4.50, T=300, sm=1.0,
           mob='cvt', cap=False, dg=None)
LS = 0.2; LC = 0.15; DEPTH = 0.6

def graded(d, a, b):                       # rough interval count for a graded section
    return d / a if abs(a - b) < 1e-12 else d * abs(math.log(b / a)) / abs(b - a)

def device(**kw):
    p = {**DEV, **kw}; L, tox, sm = p['L'], p['tox'], p['sm']
    x1, x2, xm = LS, LS + L, LS + L / 2; xd, xmax = x2 + 0.05, L + 2 * LS; f = lambda v: f'{v:.6g}'
    X = [(0, .03), (LC, .012), (x1, .0015), (xm, max(L / 25, .004)), (x2, .0015), (xd, .012), (xmax, .03)]
    dg = p['dg']
    if dg:
        Y = [(-tox, .0012), (0, .0003), (.002, .0005), (dg / 2, .0015), (dg - .002, .0005), (dg, .0003), (dg + tox, .0012)]
    else:
        Y = [(-tox, .0012), (0, .0003), (.002, .0005), (p['xj'], .0015), (.15, .012), (DEPTH, .06)]
    cnt = lambda A: 1 + sum(graded(b[0] - a[0], a[1] * sm, b[1] * sm) for a, b in zip(A, A[1:]))
    nodes = int(cnt(X) * cnt(Y))
    o = ['go atlas', f'mesh space.mult={sm}']
    o += [f'x.mesh loc={f(a)} spac={f(s)}' for a, s in X] + [f'y.mesh loc={f(a)} spac={f(s)}' for a, s in Y]
    bot = dg or DEPTH
    o += [f'region num=1 silicon y.min=0 y.max={f(bot)}', f'region num=2 oxide y.min={f(-tox)} y.max=0']
    if dg: o += [f'region num=3 oxide y.min={f(dg)} y.max={f(dg + tox)}']
    o += [f'electrode name=gate x.min={f(x1)} x.max={f(x2)} y.min={f(-tox)} y.max={f(-tox)}']
    if not p['cap']:
        o += [f'electrode name=source x.min=0 x.max={f(LC)} y.min=0 y.max=0',
              f'electrode name=drain x.min={f(xd)} x.max={f(xmax)} y.min=0 y.max=0']
    if dg: o += [f'electrode name=gate2 x.min={f(x1)} x.max={f(x2)} y.min={f(dg + tox)} y.max={f(dg + tox)}']
    else:  o += ['electrode name=substrate bottom']
    o += [f'doping uniform p.type conc={p["NA"]:.4g} region=1']
    if not p['cap']:
        yj = dg or p['xj']
        o += [f'doping uniform n.type conc={p["NSD"]:.4g} x.min=0 x.max={f(x1)} y.min=0 y.max={f(yj)}',
              f'doping uniform n.type conc={p["NSD"]:.4g} x.min={f(x2)} x.max={f(xmax)} y.min=0 y.max={f(yj)}']
    o += ['material material=silicon permittivity=11.7', f'contact name=gate workfunction={p["WF"]:.2f}']
    if dg: o += [f'contact name=gate2 workfunction={p["WF"]:.2f} common=gate']
    if p['mob'] == 'cvt': o += [f'models cvt srh fermi temperature={p["T"]} print']
    else: o += [f'models srh fermi temperature={p["T"]} print', f'mobility mun={p["mob"]} mup=100']
    o += ['method newton trap maxtraps=10 climit=1e-4',
          'output con.band val.band qfn qfp e.field ex.field ey.field e.mobility']
    return o, nodes

def go(el, a, b, step):                    # ramp electrode from a (already solved) to b
    if abs(b - a) < 1e-9: return []
    s = math.copysign(step, b - a); n = max(1, math.ceil(abs(b - a) / step - 1e-9)); s = (b - a) / n
    if n == 1: return [f'solve v{el}={b:.4g}']
    return [f'solve v{el}={a + s:.4g} vstep={s:.4g} vfinal={b:.4g} name={el}']

def idvg(run, vg0, vds=(0.05, 1.0), eq=False):
    o = []
    for vd in vds:
        o += ['solve init'] + ([f'save outf={run}_eq.str'] if eq and vd == vds[0] else [])
        o += go('drain', 0, .05, .005) + (go('drain', .05, vd, .1) if vd > .05 else [])
        o += go('gate', 0, vg0, .1)
        o += [f'log outf={run}_VD{int(round(vd * 100)):03d}.log',
              f'solve vgate={vg0:.4g} vstep=0.025 vfinal=1.5 name=gate', 'log off']
    return o
def cv(run, freq):
    return ['solve init'] + go('gate', 0, -2, .1) + [f'log outf={run}.log',
        f'solve vgate=-2.0 vstep=0.05 vfinal=1.5 name=gate ac freq={freq:.3g} aname=gate', 'log off',
        f'extract init infile="{run}.log"',
        f'extract name="Cgg" curve(v."gate", c."gate""gate") outf="{run}_cgg.dat"']
def barrier(run, vg):
    o = ['solve init'] + go('gate', 0, vg, .1) + go('drain', 0, .05, .005) + [f'save outf={run}_VD005.str']
    return o + go('drain', .05, 1, .1) + [f'save outf={run}_VD100.str']

def runs(e2vg):
    R = []; add = lambda gate, run, brief, dev, bias, note: R.append((gate, run, brief, dev, bias, note))
    # Gate 1
    add(1, 'A0', '1', {}, ['solve init', 'save outf=A0_eq.str', 'solve vdrain=0.05', 'log outf=A0_VD005.log',
        'solve vgate=0 vstep=0.1 vfinal=1.5 name=gate', 'log off'], 'Smoke test and structure')
    for L in (1.0, .1):
        for sm, t in ((2.0, 'coarse'), (.7, 'fine')):
            r = f'A1_L{int(L*100):03d}_{t}'; add(1, r, '1', dict(L=L, sm=sm), idvg(r, 0 if L == 1 else -.5), f'Mesh check, L={L}, {t}')
    # Gate 2
    b = ['solve init', 'save outf=B1_VG0000.str'] + go('gate', 0, -1.5, .1) + ['save outf=B1_VGm150.str', 'solve init'] \
        + go('gate', 0, .3, .1) + ['save outf=B1_VG0030.str'] + go('gate', .3, 1.2, .1) + ['save outf=B1_VG0120.str'] \
        + go('drain', 0, .05, .005) + go('drain', .05, 1, .1) + ['save outf=B2_VG0120_VD100.str']
    add(2, 'B1_B2', '2', {}, b, 'Bands, carriers, fields; four VG at VD=0, then VD=1 V')
    add(2, 'C1_L100', '3a 3b 3d 5', {}, idvg('C1_L100', 0, eq=True), 'Transfer curves, L=1.0')
    c = []
    for vg in (.8, 1.0, 1.2):
        c += ['solve init'] + go('gate', 0, vg, .1) + [f'log outf=C2_VG{int(round(vg*100)):03d}.log',
              'solve vdrain=0 vstep=0.05 vfinal=1.5 name=drain', 'log off']
    add(2, 'C2', '3c', {}, c, 'Output curves')
    add(2, 'D1', '4', {}, cv('D1', 1e6), 'MOSFET C-V, 1 MHz')
    # Gate 3
    for L in (.25, .1):
        r = f'E1_L{int(round(L*100)):03d}'; add(3, r, '5', dict(L=L), idvg(r, -.5), f'Transfer curves, L={L}')
    add(3.5, 'E2', '5', dict(L=.1), barrier('E2', e2vg), f'Barrier at VG={e2vg} V (set with --e2vg)')
    # Gate 4: core standouts
    for r, d, n in (('S4_R1', dict(tox=.002), 'Oxide 2 nm'), ('S4_R2', dict(NA=5e17), 'Body 5e17'),
                    ('S4_R3', dict(tox=.002, NA=5e17), 'Oxide 2 nm + body 5e17'), ('S4_R4', dict(dg=.02), 'Double gate, 20 nm film')):
        add(4, r, 'beyond', dict(L=.1, **d), idvg(r, -.5), 'Rescue: ' + n)
    s = []
    for vb in (.5, 1.0, 2.0):
        s += ['solve init'] + go('substrate', 0, -vb, .1) + go('drain', 0, .05, .005) + [ f'log outf=S3_VBm{int(vb*100):03d}.log',
              'solve vgate=0 vstep=0.025 vfinal=1.5 name=gate', 'log off']
    add(4, 'S3', 'beyond', {}, s, 'Body bias -0.5, -1, -2 V')
    add(4, 'S1', 'beyond', dict(mob=300), idvg('S1', 0, (.05,)), 'Constant mobility 300')
    # Gate 5: optional
    add(5, 'S4_R5', 'optional', dict(L=.1, dg=.02, WF=4.75), idvg('S4_R5', -.5), 'Rescue: double gate with a retuned gate metal, 4.75 eV')
    add(5, 'S2_HF', 'optional', dict(cap=True), cv('S2_HF', 1e6), 'MOS capacitor, 1 MHz')
    add(5, 'S2_LF', 'optional', dict(cap=True), cv('S2_LF', 1e-2), 'MOS capacitor, 0.01 Hz')
    add(5.5, 'S5_L100', 'optional', {}, barrier('S5_L100', e2vg), 'Barrier landscape, L=1.0 (E2 gives L=0.10)')
    for L in (.5, .18, .13):
        r = f'S6_L{int(round(L*100)):03d}'; add(5, r, 'optional', dict(L=L), idvg(r, -.5), f'Roll-off, L={L}')
    for T in (330, 358):
        add(5, f'S7_T{T}', 'optional', dict(T=T), idvg(f'S7_T{T}', 0), f'Hot device, {T} K')
    return R

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--e2vg', type=float, default=-0.05); a = ap.parse_args()   # -0.05 V chosen from the E1 results
    os.makedirs(SIM, exist_ok=True); rows, batch = [], {}
    for gate, run, brief, dev, bias, note in runs(a.e2vg):
        d, nodes = device(**dev); L = dev.get('L', 1.0)
        head = [f'# RUN {run} | brief section {brief} | {note}', '# Generated by make_decks.py. Do not edit by hand.']
        text = head + d + bias
        with open(os.path.join(SIM, run + '.in'), 'w', newline='\n') as f: f.write('\n'.join(text + ['quit']) + '\n')
        key = {1: 'gate1', 2: 'gate2', 3: 'gate3_curves', 3.5: 'gate3_barrier', 4: 'gate4_core', 5: 'gate5_optional', 5.5: 'gate5_barrier'}[gate]
        batch.setdefault(key, []).extend(text + [''])
        outs = [w.split('outf=')[1].strip('"') for w in bias if 'outf=' in w]
        rows.append([int(gate), run, brief, L, note, nodes, ' '.join(outs)])
    for k, t in batch.items():
        with open(os.path.join(SIM, f'_batch_{k}.in'), 'w', newline='\n') as f: f.write('\n'.join(t + ['quit']) + '\n')
    # Double-click runners: call DeckBuild from the Silvaco tools folder, one deck at a time, skipping finished runs
    for name, gates, title in (('RUN_1_required.bat', (1, 2, 3), 'Gates 1 to 3, required curves'), ('RUN_2_barrier_and_core.bat', (3.5, 4), 'Barrier plot and core standouts'), ('RUN_3_optional.bat', (5, 5.5), 'Optional studies')):
        sel = [r[1] for r in runs(a.e2vg) if r[0] in gates]
        b = ['@echo off', 'cd /d "%~dp0"', f'title {title}', 'set DB=C:\\sedatools\\exe\\deckbuild.exe', 'if not exist "%DB%" (echo DeckBuild not found at %DB% & pause & exit /b)']
        for k, r in enumerate(sel, 1): b += [f'call :one {r} {k} {len(sel)}']
        b += ['echo.', 'echo ALL DONE. You can close this window.', 'pause', 'exit /b', ':one',
              'if exist %1.out (findstr /c:"finished at" %1.out >nul && (echo [%2/%3] %1 already finished, skipped & exit /b))',
              'echo [%2/%3] %1 started %time:~0,8%', 'start "" /wait /b "%DB%" -run %1.in -outfile %1.out >nul 2>&1',
              'findstr /c:"finished at" %1.out >nul && (echo        finished %time:~0,8%) || (echo        PROBLEM: see %1.out)', 'exit /b']
        with open(os.path.join(SIM, name), 'w', newline='\r\n') as f: f.write('\n'.join(b) + '\n')
    with open(os.path.join(HERE, '..', '01_plan', 'run_manifest.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['gate', 'run', 'brief_section', 'L_um', 'purpose', 'approx_nodes', 'outputs']); w.writerows(rows)
    for r in rows: print(f'gate {r[0]}  {r[1]:16s} ~{r[5]:6d} nodes  {r[4]}')
    print(len(rows), 'decks; barrier bias VG =', a.e2vg)
