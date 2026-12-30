"""Frequency and duty cycle of the three relaxation oscillators against the control voltage Vk.

usage: python relaxation_analysis.py [relaxation_oscillator.raw]
Writes docs/relaxation_oscillator.png.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ltspice_raw import read_raw, split_steps

HERE = os.path.dirname(os.path.abspath(__file__))
raw = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'relaxation_oscillator.raw')
VK = np.array([1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 4, 4.5, 5])
steps = split_steps(read_raw(raw))
assert len(steps) == len(VK), (len(steps), len(VK))


def measure(t, out, t0=1e-3):
    """Frequency and duty cycle of a 0 to 5 V logic output, after t0."""
    m = t > t0
    t, out = t[m], out[m]
    high = out > 2.5
    rising = np.where(~high[:-1] & high[1:])[0]
    if len(rising) < 3:
        return 0.0, np.nan
    a, b = rising[0], rising[-1]
    dt = np.diff(t[a:b + 1])
    return 1 / np.diff(t[rising]).mean(), (dt * high[a:b]).sum() / (t[b] - t[a])


F = np.zeros((3, len(VK)))
D = np.full((3, len(VK)), np.nan)
for j, d in enumerate(steps):
    t = np.abs(d['t'])
    for k in range(3):
        F[k, j], D[k, j] = measure(t, d[f'V(o{k + 1})'])

print('  Vk   f resistor  f ideal source  f transistor   duty A  duty B  duty C')
for j, v in enumerate(VK):
    print(f'{v:5.2f}  {F[0, j]:9.0f}  {F[1, j]:13.0f}  {F[2, j]:12.0f}   {D[0, j]:6.2f}  {D[1, j]:6.2f}  {D[2, j]:6.2f}')

colors = ['#2a6fdb', '#e8590c', '#2b8a3e']
labels = ['A) resistor', 'B) ideal current source', 'C) one transistor']
fig, ax = plt.subplots(2, 2, figsize=(13, 8.5))
for (r, c), vk in zip([(0, 0), (0, 1)], [1.5, 4.0]):
    j = int(np.argmin(abs(VK - vk)))
    d = steps[j]
    t = np.abs(d['t'])
    m = (t > 12e-3) & (t < 18e-3)
    a = ax[r, c]
    for k in range(3):
        a.plot((t[m] - 12e-3) * 1e3, d[f'V(c{k + 1})'][m], color=colors[k], lw=1.6, label=labels[k])
    a.axhline(2.65, color='0.6', ls='--', lw=0.8)
    a.axhline(1.6, color='0.6', ls='--', lw=0.8)
    a.text(6.05, 2.65, 'upper\nthreshold', va='center', fontsize=8, color='0.4')
    a.text(6.05, 1.6, 'lower\nthreshold', va='center', fontsize=8, color='0.4')
    a.set_title(f'Capacitor voltage at Vk = {vk} V')
    a.set_xlabel('time (ms)')
    a.set_ylabel('V')
    a.set_xlim(0, 6.8)
    a.set_ylim(-0.1, 4.5)
    a.grid(alpha=0.25)
    a.legend(fontsize=8, loc='upper left')
a = ax[1, 0]
for k in range(3):
    a.plot(VK, F[k], 'o-', color=colors[k], ms=4, lw=1.8, label=labels[k])
a.axvline(2.65, color=colors[0], ls=':', lw=1)
a.text(2.7, 0.92 * a.get_ylim()[1], 'A starts here', color=colors[0], fontsize=8)
a.set_title('Frequency against control voltage')
a.set_xlabel('Vk (V)')
a.set_ylabel('f (Hz)')
a.grid(alpha=0.25)
a.legend(fontsize=8)
a = ax[1, 1]
for k in range(3):
    a.plot(VK, D[k] * 100, 'o-', color=colors[k], ms=4, lw=1.8, label=labels[k])
a.set_title('Duty cycle (share of the period with the output high)')
a.set_xlabel('Vk (V)')
a.set_ylabel('%')
a.set_ylim(0, 100)
a.grid(alpha=0.25)
a.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(HERE, '..', 'docs', 'relaxation_oscillator.png'), dpi=110)
print('wrote docs/relaxation_oscillator.png')
