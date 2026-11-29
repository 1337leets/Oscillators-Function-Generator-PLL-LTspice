"""Minimal reader for binary LTspice .raw files of transient runs.

The schematics need `.options plotwinsize=0` so that LTspice does not compress the waveforms.
Time is stored as float64 and every other trace as float32.
"""
import numpy as np


def read_raw(path):
    data = open(path, 'rb').read()
    marker = 'Binary:\n'.encode('utf-16le')
    i = data.find(marker)
    header = data[:i].decode('utf-16le')
    n_vars = int(header.split('No. Variables:')[1].split()[0])
    n_points = int(header.split('No. Points:')[1].split()[0])
    names = [line.split('\t')[2] for line in header.split('Variables:\n')[1].strip().split('\n')[:n_vars]]
    dtype = np.dtype([('t', '<f8')] + [(n, '<f4') for n in names[1:]])
    return np.frombuffer(data[i + len(marker):], dtype, count=n_points)


def split_steps(d):
    """Split a stepped run (.step) into one record array per step."""
    t = np.abs(d['t'])
    breaks = np.where(np.diff(t) < 0)[0] + 1
    return [d[a:b] for a, b in zip(np.r_[0, breaks], np.r_[breaks, len(d)])]
