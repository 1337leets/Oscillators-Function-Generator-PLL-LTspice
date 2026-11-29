"""THD of a periodic trace, computed over a whole number of periods.

The period is taken from the rising zero crossings of a square-wave reference trace,
so the FFT bins fall exactly on the harmonics.
usage: python thd.py run.raw "V(sine)" ["V(out)" ...]
"""
import sys
import numpy as np
from ltspice_raw import read_raw, split_steps


def thd(t, v, square, n_periods=10, n_harm=9):
    up = np.where((square[:-1] < 0) & (square[1:] >= 0))[0]
    t0, t1 = t[up[-1 - n_periods]], t[up[-1]]
    tt = np.linspace(t0, t1, 4096 * n_periods, endpoint=False)
    y = np.interp(tt, t, v)
    spectrum = np.abs(np.fft.rfft(y)) / len(y) * 2
    h = [spectrum[k * n_periods] for k in range(1, n_harm + 1)]
    return n_periods / (t1 - t0), 100 * np.sqrt(sum(x * x for x in h[1:])) / h[0], h[0], y.mean()


if __name__ == '__main__':
    for i, d in enumerate(split_steps(read_raw(sys.argv[1]))):
        t = np.abs(d['t'])
        for name in sys.argv[2:]:
            f0, distortion, a1, dc = thd(t, d[name], d['V(sq)'])
            print(f"step {i + 1} {name}: f = {f0:.2f} Hz, THD = {distortion:.2f} %, fundamental {a1:.3f} V, DC {dc:+.3f} V")
