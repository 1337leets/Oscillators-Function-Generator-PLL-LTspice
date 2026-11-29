"""Frequency, phase error and control voltage of a PLL run, in 40 ms windows.

usage: python pll_analysis.py run.raw [t_step]
With t_step the script also reports overshoot, peak time and 2 % settling of Vc after the reference step.
"""
import sys
import numpy as np
from ltspice_raw import read_raw

d = read_raw(sys.argv[1])
t = np.abs(d['t'])
t_step = float(sys.argv[2]) if len(sys.argv) > 2 else None


def edges(v, th):
    i = np.where((v[:-1] < th) & (v[1:] >= th))[0]
    return t[i] + (th - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])


vco = 'V(vco5)' if 'V(vco5)' in d.dtype.names else 'V(vco)'
th_ref = 0.0 if d['V(ref)'].min() < -0.1 else 2.5
er, ev, vc = edges(d['V(ref)'], th_ref), edges(d[vco], 2.5), d['V(vc)']

print(" t [ms]   Vc [V]   f_vco [Hz]  f_ref [Hz]  phase [deg]")
for a in np.arange(0.0, t[-1], 0.04):
    m = (t >= a) & (t < a + 0.04)
    vv, rr = ev[(ev >= a) & (ev < a + 0.04)], er[(er >= a) & (er < a + 0.04)]
    fv = (len(vv) - 1) / (vv[-1] - vv[0]) if len(vv) > 2 else 0
    fr = (len(rr) - 1) / (rr[-1] - rr[0]) if len(rr) > 2 else 0
    ph = np.nan
    if len(vv) > 2 and len(rr) > 2:
        idx = np.searchsorted(rr, vv[-6:]) - 1
        ok = idx >= 0
        ph = np.median(((vv[-6:][ok] - rr[idx[ok]]) * fr * 360 + 180) % 360 - 180)
    print(f"{a * 1e3:7.0f}  {vc[m].mean():7.3f}  {fv:10.1f}  {fr:10.1f}  {ph:10.1f}")

if t_step is not None and t_step < t[-1]:
    w = 0.0025
    xs = np.arange(t_step - 0.02, min(t_step + 0.15, t[-1] - w), w)
    vcm = np.array([vc[(t >= a) & (t < a + w)].mean() for a in xs])
    v0, v1 = vcm[xs < t_step].mean(), vc[t > t[-1] - 0.05].mean()
    y = (vcm - v0) / (v1 - v0)
    k = xs >= t_step
    out = np.where(abs(y[k] - 1) > 0.02)[0]
    print(f"step: Vc {v0:.3f} -> {v1:.3f} V, overshoot {(y[k].max() - 1) * 100:.1f} %, "
          f"peak {(xs[k][np.argmax(y[k])] - t_step + w / 2) * 1e3:.1f} ms, "
          f"2 % settling {(xs[k][out[-1]] - t_step + w) * 1e3 if len(out) else 0:.0f} ms")
