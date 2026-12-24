"""Independent analytical model of the n+/p cell: no ATLAS result is used as an input.
Collection probability in each region uses infinite surface recombination at both contacts."""
import os, math
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')
q, h, c, VT, NI, EPS = 1.602177e-19, 6.62607e-34, 2.99792e8, 0.025852, 1.45e10, 11.7 * 8.854e-14
ND, NA, WE, WB = 1e19, 1e16, 0.3e-4, 200e-4
Dp, Dn = 70 * VT, 1250 * VT; Lp, Ln = math.sqrt(Dp * 1e-7), math.sqrt(Dn * 1e-6)

def optics(n=1801):
    lam = np.linspace(.30, 1.20, n); s = np.loadtxt(os.path.join(D, 'am15g.spec'), skiprows=1); nk = np.loadtxt(os.path.join(D, 'si_nk.txt'), skiprows=1)
    flux = np.interp(lam, s[:, 0], s[:, 1]) * lam * 1e-6 / (h * c)
    nr, k = np.interp(lam, nk[:, 0], nk[:, 1]), np.interp(lam, nk[:, 0], nk[:, 2])
    return lam, flux, ((nr - 1) ** 2 + k ** 2) / ((nr + 1) ** 2 + k ** 2), np.maximum(4 * np.pi * k / (lam * 1e-4), 1e-3)
def iqe(alpha):                            # collected carriers per photon entering the silicon
    vbi = VT * math.log(ND * NA / NI ** 2); W = math.sqrt(2 * EPS * vbi / (q * NA)); H = WB - W
    x, y = np.linspace(0, WE, 400), np.r_[0, np.geomspace(1e-7, H, 1500)]
    I = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    pe, pb = np.sinh(x / Lp) / math.sinh(WE / Lp), np.sinh((H - y) / Ln) / math.sinh(H / Ln)
    return np.array([I(a * np.exp(-a * x) * pe, x) + math.exp(-a * WE) * (1 - math.exp(-a * W)) + math.exp(-a * (WE + W)) * I(a * np.exp(-a * y) * pb, y) for a in alpha])
def cell(jsc):
    j0 = q * NI ** 2 * (Dp / (ND * WE) + Dn / (NA * Ln)); voc = VT * math.log(jsc / j0 + 1)
    v = np.linspace(0, voc, 20001); p = v * (jsc - j0 * (np.exp(v / VT) - 1)); return dict(Jsc=jsc * 1e3, Voc=voc, FF=100 * p.max() / (jsc * voc), eta=p.max() * 1e3)
def run():
    lam, flux, R, a = optics(); Q = iqe(a); I = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    return cell(q * I(flux * Q, lam)), cell(q * I(flux * (1 - R) * Q, lam))
if __name__ == '__main__':
    for n, r in zip(('No reflection  ', 'Bare Si, Fresnel'), run()): print(n, {k: round(v, 4) for k, v in r.items()})
