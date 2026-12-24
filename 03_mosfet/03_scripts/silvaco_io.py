"""Readers for ATLAS .log (I-V), extract .dat and .str (structure) files."""
import numpy as np

def read_log(path):
    """Return {'V':{electrode:array}, 'I':{electrode:array}} from a DC ATLAS log.
    Column codes: electrode k (1-based, order of the 'f' line) has V = 1+k, I = 19+k."""
    names, codes, rows = [], [], []
    with open(path) as f:
        for ln in f:
            if ln.startswith('f '):
                names = [s for s in ln.split('"')[1::2]]
            elif ln.startswith('p '):
                codes = [int(v) for v in ln.split()[2:]]
            elif ln.startswith('d '):
                rows.append([float(v) for v in ln.split()[1:]])
    if not rows:
        raise ValueError(f'{path}: no solved bias points')
    a = np.array(rows)
    if a.shape[1] != len(codes):
        raise ValueError(f'{path}: {a.shape[1]} columns but {len(codes)} codes')
    out = {'V': {}, 'I': {}}
    for k, n in enumerate(names, 1):
        if 1 + k in codes: out['V'][n] = a[:, codes.index(1 + k)]
        if 19 + k in codes: out['I'][n] = a[:, codes.index(19 + k)]
    return out

def read_dat(path):
    """Two-column file written by DeckBuild 'extract ... outf=' or exported by TonyPlot."""
    xy = []
    with open(path) as f:
        for ln in f:
            p = ln.replace(',', ' ').split()
            if len(p) == 2:
                try: xy.append([float(p[0]), float(p[1])])
                except ValueError: pass
    if len(xy) < 2: raise ValueError(f'{path}: no data rows')
    a = np.array(xy); return a[:, 0], a[:, 1]

CODE = {'psi': 100, 'E': 103, 'Ex': 120, 'Ey': 121, 'n': 106, 'p': 107,
        'Efn': 111, 'Efp': 112, 'Ev': 113, 'Ec': 114, 'ND': 71, 'NA': 72}
SILICON = 3

class Structure:
    def __init__(self, path):
        xyz, idx, mat, val, codes = {}, [], [], [], []
        with open(path) as f:
            for ln in f:
                t = ln[:2]
                if t == 'c ':
                    p = ln.split(); xyz[int(p[1])] = (float(p[2]), float(p[3]))
                elif t == 's ':
                    codes = [int(v) for v in ln.split()[2:]]
                elif t == 'n ':
                    p = ln.split(); idx.append(int(p[1])); mat.append(int(p[2]))
                    val.append([float(v) for v in p[3:]])
        keep = [i for i, m in enumerate(mat) if m == SILICON and len(val[i]) == len(codes)]
        if not keep: raise ValueError(f'{path}: no silicon node data')
        self.v = np.array([val[i] for i in keep]); self.codes = codes
        xy = np.array([xyz[idx[i] + 1] for i in keep]); self.x, self.y = xy[:, 0], xy[:, 1]
    def get(self, name):
        c = CODE[name]
        if c not in self.codes: raise KeyError(f'{name} (code {c}) not saved in this structure')
        return self.v[:, self.codes.index(c)]
    def _cut(self, along, across, at, name):
        u = np.unique(np.round(across, 9)); near = u[np.argmin(abs(u - at))]
        m = abs(across - near) < 1e-8
        o = np.argsort(along[m]); a = along[m][o]; d = self.get(name)[m][o]
        a, i = np.unique(a, return_index=True)
        return a, d[i], near
    def vcut(self, x, name): return self._cut(self.y, self.x, x, name)   # versus depth
    def hcut(self, y, name): return self._cut(self.x, self.y, y, name)   # along channel
