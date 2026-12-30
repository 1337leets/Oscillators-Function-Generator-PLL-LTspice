"""Sine, triangle, PWM and recovered sine of the SPWM schematics.

usage: python spwm_analysis.py [spwm_sine_triangle.raw] [spwm_discrete_opamp.raw]
The period of every measurement is taken from the zero crossings of V(sine), so the FFT bins
fall on the harmonics of the 48 Hz sine. Writes docs/spwm.png.
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ltspice_raw import read_raw

HERE = os.path.dirname(os.path.abspath(__file__))
runs = sys.argv[1:] or [os.path.join(HERE, '..', 'spwm_sine_triangle.raw'),
                        os.path.join(HERE, '..', 'spwm_discrete_opamp.raw')]
names = ['ideal op-amp model', 'discrete 10-BJT op-amp']


def rising(t, v):
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    return t[i] + (0 - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])


def harmonics(t, v, t0, t1, n_periods, n_harm=9):
    tt = np.linspace(t0, t1, 4096 * n_periods, endpoint=False)
    y = np.interp(tt, t, v)
    spectrum = np.abs(np.fft.rfft(y - y.mean())) / len(y) * 2
    h = np.array([spectrum[k * n_periods] for k in range(1, n_harm + 1)])
    return h, 100 * np.sqrt((h[1:] ** 2).sum()) / h[0]


results = []
for path, name in zip(runs, names):
    d = read_raw(path)
    t = np.abs(d['t'])
    up = rising(t, d['V(sine)'])
    n = 10
    t0, t1 = up[-1 - n], up[-1]
    f0 = n / (t1 - t0)
    m = (t >= t0) & (t < t1)
    h_sine, thd_sine = harmonics(t, d['V(sine)'], t0, t1, n)
    h_ref, _ = harmonics(t, d['V(ref)'], t0, t1, n)
    h_rec, thd_rec = harmonics(t, d['V(rec)'], t0, t1, n)
    tri_up = rising(t[m], d['V(tri)'][m])
    f_tri = 1 / np.diff(tri_up).mean()
    tri_peak = d['V(tri)'][m].max()
    # amplitude of the sine at the start of every period, to show the build-up
    env_t, env_a = [], []
    for a, b in zip(up[:-1], up[1:]):
        w = (t >= a) & (t < b)
        env_t.append(a)
        env_a.append(d['V(sine)'][w].max())
    r = dict(name=name, f0=f0, a_sine=h_sine[0], thd_sine=thd_sine, f_tri=f_tri, tri_peak=tri_peak,
             a_ref=h_ref[0], index=h_ref[0] / tri_peak, a_rec=h_rec[0], thd_rec=thd_rec,
             pwm_high=d['V(pwm)'][m].max(), env=(np.array(env_t), np.array(env_a)), d=d, t=t, t0=t0)
    results.append(r)
    print(f"{name}")
    print(f"  sine        {f0:.2f} Hz, {h_sine[0]:.2f} V peak, THD {thd_sine:.2f} %")
    print(f"  triangle    {f_tri:.0f} Hz, {tri_peak:.2f} V peak")
    print(f"  reference   {h_ref[0]:.2f} V peak, modulation index {h_ref[0] / tri_peak:.3f}")
    print(f"  recovered   {h_rec[0]:.2f} V peak, THD {thd_rec:.2f} %,"
          f" expected {d['V(pwm)'][m].max() * h_ref[0] / tri_peak:.2f} V before the filter loss")

r = results[0]
d, t, t0 = r['d'], r['t'], r['t0']
fig, ax = plt.subplots(2, 2, figsize=(13, 8.5))
a = ax[0, 0]
w = (t >= t0) & (t < t0 + 4e-3)
a.plot((t[w] - t0) * 1e3, d['V(tri)'][w], color='#868e96', lw=1, label='V(tri)')
a.plot((t[w] - t0) * 1e3, d['V(ref)'][w], color='#e8590c', lw=1.8, label='V(ref)')
a.fill_between((t[w] - t0) * 1e3, -9, -9 + 1.2 * (d['V(pwm)'][w] > 0), color='#2a6fdb', step='post', alpha=0.8,
               label='V(pwm) high')
a.set_title('Comparator inputs and the PWM output (first 4 ms of a period)')
a.set_xlabel('time (ms)')
a.set_ylabel('V')
a.set_ylim(-9.5, 9)
a.grid(alpha=0.25)
a.legend(fontsize=8, loc='upper right')
a = ax[0, 1]
w = (t >= t0) & (t < t0 + 2 / r['f0'])
a.plot((t[w] - t0) * 1e3, d['V(pwm)'][w], color='#2a6fdb', lw=0.3, alpha=0.5, label='V(pwm)')
a.plot((t[w] - t0) * 1e3, d['V(ref)'][w], color='#e8590c', lw=1.8, label='V(ref)')
a.plot((t[w] - t0) * 1e3, d['V(rec)'][w], color='#2b8a3e', lw=1.8, label='V(rec), after the RC filter')
a.set_title('PWM and the recovered sine over two periods')
a.set_xlabel('time (ms)')
a.set_ylabel('V')
a.grid(alpha=0.25)
a.legend(fontsize=8, loc='upper right')
a = ax[1, 0]
tt = np.linspace(t0, t0 + 10 / r['f0'], 2 ** 20, endpoint=False)
y = np.interp(tt, t, d['V(pwm)'])
spec = np.abs(np.fft.rfft(y)) / len(y) * 2
freq = np.fft.rfftfreq(len(y), tt[1] - tt[0])
a.semilogy(freq / 1e3, spec, color='#2a6fdb', lw=0.8)
a.set_xlim(0, 9)
a.set_ylim(1e-3, 20)
a.set_title('Spectrum of V(pwm)')
a.set_xlabel('frequency (kHz)')
a.set_ylabel('V peak')
a.annotate('48 Hz sine', (0.05, r['a_rec']), (0.6, 12), fontsize=8, arrowprops=dict(arrowstyle='->', lw=0.6))
a.annotate('2.1 kHz carrier with sidebands,\nrepeated at its multiples', (r['f_tri'] / 1e3, 7), (3.2, 8), fontsize=8,
           arrowprops=dict(arrowstyle='->', lw=0.6))
a.grid(alpha=0.25, which='both')
a = ax[1, 1]
for res, c in zip(results, ['#2a6fdb', '#e8590c']):
    et, ea = res['env']
    a.plot(et * 1e3, ea, color=c, lw=1.8, label=res['name'])
a.set_title('Start-up of the Wien oscillator (peak of every period)')
a.set_xlabel('time (ms)')
a.set_ylabel('V')
a.grid(alpha=0.25)
a.legend(fontsize=8, loc='lower right')
fig.tight_layout()
fig.savefig(os.path.join(HERE, '..', 'docs', 'spwm.png'), dpi=110)
print('wrote docs/spwm.png')
