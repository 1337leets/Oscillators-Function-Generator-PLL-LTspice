"""Gain, distortion and step response of the discrete 10-BJT op-amp.

usage: python discrete_opamp_analysis.py run.raw [run_rshort1.raw run_ccomp1p.raw]
The first file is the schematic as it is. The optional files are the two experiments written in
the schematic, saved under new names: RSHORT=1 (bias diodes shorted) and CCOMP=1p.
Writes docs/discrete_opamp.png when all three files are given.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ltspice_raw import read_raw

HERE = os.path.dirname(os.path.abspath(__file__))
labels = ['as drawn', 'RSHORT = 1 (no bias)', 'CCOMP = 1p']
T_STEP = 2.91e-3          # last rising edge of the step source


def thd_last_period(t, v, ref, n_harm=9):
    up = np.where((ref[:-1] < 0) & (ref[1:] >= 0))[0]
    t0, t1 = t[up[-2]], t[up[-1]]
    tt = np.linspace(t0, t1, 4096, endpoint=False)
    s = np.abs(np.fft.rfft(np.interp(tt, t, v))) / 4096 * 2
    h = s[1:n_harm + 1]
    return h[0], 100 * np.sqrt((h[1:] ** 2).sum()) / h[0], (t0, t1)


runs = []
for path, label in zip(sys.argv[1:], labels):
    d = read_raw(path)
    t = np.abs(d['t'])
    a1, thd, span = thd_last_period(t, d['V(vout)'], d['V(vin)'])
    w = (t > T_STEP - 2e-6) & (t < T_STEP + 45e-6)
    ts, y = t[w] - T_STEP, d['V(follow)'][w]
    y0 = d['V(follow)'][(t > T_STEP - 5e-6) & (t < T_STEP)].mean()
    y1 = y[ts > 35e-6].mean()
    over = (y.max() - y1) / (y1 - y0) * 100
    rise = ts[np.argmax(y > y0 + 0.9 * (y1 - y0))] - ts[np.argmax(y > y0 + 0.1 * (y1 - y0))]
    runs.append(dict(label=label, d=d, t=t, span=span, ts=ts, y=y))
    print(f'{label:22s} gain {a1 / 0.5:.3f}, THD {thd:.3f} %, step overshoot {over:.1f} %, '
          f'10-90 % rise {rise * 1e9:.0f} ns, offset at the buffer {1e3 * (y1 - 0.1):+.2f} mV')

if len(runs) == 3:
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    r = runs[0]
    t, d = r['t'], r['d']
    w = (t >= r['span'][0]) & (t < r['span'][1])
    a = ax[0]
    a.plot((t[w] - r['span'][0]) * 1e3, 10 * d['V(vin)'][w], color='#868e96', lw=3, label='10 x V(vin)')
    a.plot((t[w] - r['span'][0]) * 1e3, d['V(vout)'][w], color='#2a6fdb', lw=1.4, label='V(vout)')
    a.set_title('Non-inverting amplifier, gain 10, 1 kOhm load')
    a.set_xlabel('time (ms)')
    a.set_ylabel('V')
    a.grid(alpha=0.25)
    a.legend(fontsize=8)
    a = ax[1]
    for r, c in zip(runs[:2], ['#2a6fdb', '#e8590c']):
        t, d = r['t'], r['d']
        w = (t >= r['span'][0]) & (t < r['span'][1])
        a.plot((t[w] - r['span'][0]) * 1e3, 1e3 * (d['V(vout)'][w] - 10 * d['V(vin)'][w]), color=c, lw=1.4,
               label=r['label'])
    a.set_title('Output error V(vout) - 10 x V(vin)')
    a.set_xlabel('time (ms)')
    a.set_ylabel('mV')
    a.grid(alpha=0.25)
    a.legend(fontsize=8)
    a = ax[2]
    for r, c in zip([runs[0], runs[2]], ['#2a6fdb', '#2b8a3e']):
        a.plot(r['ts'] * 1e6, r['y'] * 1e3, color=c, lw=1.4, label=r['label'])
    a.set_xlim(-1, 3)
    a.set_title('Unity-gain buffer, 200 mV step')
    a.set_xlabel('time (us)')
    a.set_ylabel('mV')
    a.grid(alpha=0.25)
    a.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, '..', 'docs', 'discrete_opamp.png'), dpi=110)
    print('wrote docs/discrete_opamp.png')
