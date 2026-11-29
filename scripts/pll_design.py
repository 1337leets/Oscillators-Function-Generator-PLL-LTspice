"""Loop design of the three PLLs: L(s) = Kd * Kv * F(s) / s.

pll_xor / pll_pfd: active filter, F(s) = (1 + s R2 C) / (s R1 (C+C3) (1 + s R2 C C3/(C+C3)))
pll_cd4046:        PC2 drives R3 into the R4-C2 branch and C3; the three-state output makes C2 an integrator.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import signal


def active(Kd, Kv, R1, R2=20e3, C=1e-6, C3=68e-9):
    Ct = C + C3
    return Kd * Kv * np.array([R2 * C, 1.0]), np.polymul([R1 * Ct, 0, 0], [R2 * C * C3 / Ct, 1.0])


VDD, Ce = 5, 10e-9 + 32e-12
span = 1 / (68e3 * Ce)                       # CD4046: fmax - fmin with R1 = 68k, C1 = 10n
cases = {
    'XOR (pll_xor)': active(5 / np.pi, 2 * np.pi * 250, 240e3),
    'PFD (pll_pfd)': active(5 / (2 * np.pi), 2 * np.pi * 250, 120e3),
    # CD4046 PC2: Kd = VDD/(4 pi), equivalent current Kd/R3 into Z(s) = (R4 + 1/sC2) || 1/sC3
    'CD4046 (pll_cd4046)': active(VDD / (4 * np.pi) / 82e3, 2 * np.pi * span / VDD, 1.0, R2=22e3, C=1e-6, C3=47e-9),
}
fig, ax = plt.subplots(1, 2, figsize=(12, 5))
for n, (name, (num, den)) in enumerate(cases.items()):
    w = np.logspace(0, 5, 20000)
    L = np.polyval(num, 1j * w) / np.polyval(den, 1j * w)
    i = np.argmin(abs(abs(L) - 1))
    cl = np.roots(np.polyadd(den, num))
    t, y = signal.step(signal.TransferFunction(num, np.polyadd(den, num)), T=np.linspace(0, 0.3, 30000))
    o = np.where(abs(y - 1) > 0.02)[0][-1]
    print(f"{name}: crossover {w[i] / 2 / np.pi:.1f} Hz, phase margin {180 + np.degrees(np.angle(L[i])):.1f} deg; "
          f"Vc after a frequency step: overshoot {(y.max() - 1) * 100:.1f} %, peak {t[np.argmax(y)] * 1e3:.1f} ms, "
          f"2 % settling {t[o] * 1e3:.0f} ms")
    ax[0].plot(t * 1e3, y, label=name)
    ks = np.logspace(-3, 3, 3000)
    R = np.array([np.sort_complex(np.roots(np.polyadd(den, k * num))) for k in ks])
    for j in range(3):
        ax[1].plot(R[:, j].real, R[:, j].imag, '.', ms=1.5, color=f'C{n}')
    ax[1].plot(cl.real, cl.imag, '*', ms=14, color=f'C{n}', label=name)
ax[0].set_xlabel('t [ms]'); ax[0].set_ylabel('Vc (normalized)'); ax[0].set_title('Reference frequency step')
ax[0].grid(alpha=.3); ax[0].legend()
ax[1].set_xlim(-1300, 50); ax[1].set_ylim(-700, 700); ax[1].grid(alpha=.3); ax[1].legend()
ax[1].set_title('Root locus, stars mark the design points'); ax[1].set_xlabel('sigma [1/s]'); ax[1].set_ylabel('jw [rad/s]')
plt.tight_layout(); plt.savefig('../docs/pll_root_locus.png', dpi=100)
