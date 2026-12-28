"""Checks the two solar cell reruns against values predicted before they were run.
Usage: python check_reruns.py [folder with the .log files]   (default: ../decks/runs)"""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', '03_mosfet', '03_scripts'))
from silvaco_io import read_log
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '..', 'decks', 'runs')
# run: suns, then the predicted range of each quantity. How they were obtained: ../REVIEW.md
RUNS = {'run3_with_reflection': (1.00, dict(Jsc=(19.0, 19.4), Voc=(.533, .537), Pmax=(8.15, 8.45))),
        'run8_cairo_summer': (1.12, dict(Jsc=(32.9, 33.1), Voc=(.480, .482), Pmax=(12.30, 12.42)))}
WINTER = 12.537                            # mW/cm2, run8_cairo_winter
def metrics(path):
    d = read_log(path); k = next(n for n in d['V'] if 'anode' in n and 'cath' not in n); v, j = d['V'][k], -d['I'][k] * 1e3
    x = np.linspace(v.min(), v.max(), 75001); y = np.interp(x, v, j); voc = x[np.where(y > 0)[0][-1]]; p = (x * y).max()
    return dict(Jsc=float(y[0]), Voc=float(voc), Pmax=float(p), FF=float(100 * p / (y[0] * voc)))
if __name__ == '__main__':
    for r, (suns, exp) in RUNS.items():
        f = os.path.join(D, r + '.log')
        if not os.path.exists(f): print(r, ': not run yet'); continue
        m = metrics(f); print(r, f"FF {m['FF']:.2f}%, efficiency {m['Pmax'] / suns:.2f}%")
        for k, (lo, hi) in exp.items(): print(f"  {'PASS ' if lo <= m[k] <= hi else 'CHECK'} {k} {m[k]:.4f} (predicted {lo} to {hi})")
        if 'summer' in r: print(f"  Summer against winter power: {100 * (m['Pmax'] / WINTER - 1):+.1f}%")
