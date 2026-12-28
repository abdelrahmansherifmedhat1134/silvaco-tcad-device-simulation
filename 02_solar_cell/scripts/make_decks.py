"""Writes one ATLAS deck per sweep run into ../decks/runs.
Rebuilt from the project's run guide. Mesh for W_E = 0.1 um was not archived, so it follows
the same pattern as the 0.3 and 1.0 um decks."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'decks', 'runs')

def deck(run, SUNS=1, TEMP=300, TAUB='1e-6', WB=200, WE=0.3, sm=1.0, refl=False):
    H = WE + WB; g = lambda v: f'{v:g}'
    pre = {0.1: [(0, .002), (.08, .005), (.1, .001), (.4, .01)], 0.3: [(0, .002), (.25, .005), (.3, .001), (.6, .01)],
           1.0: [(0, .002), (.8, .01), (1, .001), (1.3, .01)]}[WE]
    y = pre + [(5, .2), (30, 2)] + ([(150, 10)] if WB >= 200 else []) + [(H, .5)]
    return '\n'.join([f'# RUN {run}: SUNS={SUNS} TEMP={TEMP} TAUB={TAUB} W_B={WB} W_E={WE} reflection={"on" if refl else "off"}', 'go atlas',
        'set NDE=1e19', 'set NAB=1e16', 'set TAUE=1e-7', f'set TAUB={TAUB}', f'set SUNS={SUNS}', f'set TEMP={TEMP}', '',
        f'mesh space.mult={sm} width=1e8', 'x.mesh loc=0.0 spac=0.5', 'x.mesh loc=1.0 spac=0.5',
        *[f'y.mesh loc={g(a)} spac={g(b)}' for a, b in y], '',
        f'region num=1 silicon x.min=0 x.max=1 y.min=0.0 y.max={g(WE)}', f'region num=2 silicon x.min=0 x.max=1 y.min={g(WE)} y.max={g(H)}',
        'electrode name=cathode top', 'electrode name=anode bottom', 'doping uniform n.type conc=$NDE region=1', 'doping uniform p.type conc=$NAB region=2', '',
        'material region=1 taun0=$TAUE taup0=$TAUE index.file=../si_nk.txt', 'material region=2 taun0=$TAUB taup0=$TAUB index.file=../si_nk.txt',
        'mobility region=1 mun=100 mup=70', 'mobility region=2 mun=1250 mup=420', 'models srh temperature=$TEMP', '',
        'beam num=1 x.origin=0.5 y.origin=-1.0 angle=90 power.file=../am15g.spec \\', f'     wavel.start=0.30 wavel.end=1.20 wavel.num=91{" front.refl" if refl else ""}',
        'method newton trap', '', 'solve init', 'solve b1=$SUNS', f'log outf={run}.log', 'solve vanode=0.0 vstep=0.005 vfinal=0.75 name=anode', 'log off', '',
        f'extract init infile="{run}.log"', 'extract name="Jsc"  y.val from curve(v."anode", -i."anode") where x.val=0.0',
        'extract name="Voc"  x.val from curve(v."anode", -i."anode") where y.val=0.0', 'extract name="Pmax" max(curve(v."anode", -v."anode"*i."anode"))',
        'extract name="Eff"  100*$"Pmax"/(0.1*$SUNS)', 'quit', ''])

RUNS = {'run1_coarse': dict(sm=2.0), 'run1_fine': dict(sm=0.5),
        'run3_with_reflection': dict(refl=True),                                  # direct bare-silicon value
        'run6_suns01': dict(SUNS=0.1), 'run6_suns02': dict(SUNS=0.2), 'run6_suns05': dict(SUNS=0.5), 'run6_suns20': dict(SUNS=2.0),
        'run7_T280': dict(TEMP=280), 'run7_T320': dict(TEMP=320), 'run7_T340': dict(TEMP=340), 'run7_T360': dict(TEMP=360),
        'run8_cairo_summer': dict(SUNS=1.12, TEMP=330),                           # corrected from 1.07
        'run8_cairo_winter': dict(SUNS=0.96),
        'run9_taub_1e7': dict(TAUB='1e-7'), 'run9_taub_1e5': dict(TAUB='1e-5'), 'run9_taub_1e4': dict(TAUB='1e-4'),
        'run9_wb_50': dict(WB=50), 'run9_wb_100': dict(WB=100), 'run9_wb_300': dict(WB=300), 'run9_we_01': dict(WE=0.1), 'run9_we_10': dict(WE=1.0)}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for r, kw in RUNS.items(): open(os.path.join(OUT, r + '.in'), 'w', newline='\n').write(deck(r, **kw))
    print(len(RUNS), 'decks written')
