"""Root locus of the Wien-bridge amplitude loop (wien_pi_amplitude_control.asc).

Plant: the envelope obeys dA/dt = (w0/2)(K-3)A, so near K = 3 it acts as an integrator of the control voltage.
Loop:  L(s) = Gp/s * 1/(tf s + 1) * (1 + s Rz Ci)/(s Ri Ci) = k (s+z) / (s^2 (s+p))
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import signal

A0 = 5.0                      # target amplitude [V peak]
dsig = 1100 * 0.204           # d(sigma)/d(ctl) [1/s/V], measured in wien_plant_identification.asc, times the divider ratio
Gp = A0 * dsig / np.pi * 0.909  # ctl -> average of the rectified output (A/pi), 0.909 = loading of the filter by Ri
Ri, Ci, Rz, tf = 1e6, 1e-6, 100e3, 9.1e-3

Tz = Rz * Ci
z, p = 1 / Tz, 1 / tf
k = Gp * Tz / (Ri * Ci * tf)
num = np.array([1, z])
den = np.polymul([1, 0, 0], [1, p])
cl = np.roots(np.polyadd(den, k * num))
print(f"Gp = {Gp:.1f}, zero {z:.2f} rad/s, pole {p:.0f} rad/s, k = {k:.0f}")
print("closed-loop poles:", np.round(cl, 2))

w = np.logspace(0, 4, 20000)
L = k * (1j * w + z) / ((1j * w) ** 2 * (1j * w + p))
i = np.argmin(abs(abs(L) - 1))
print(f"crossover {w[i]:.1f} rad/s, phase margin {180 + np.degrees(np.angle(L[i])):.1f} deg")
print("Routh condition z < p:", z < p)   # s^3 + p s^2 + k s + k z: stable for p*k > k*z

t, y = signal.step(signal.TransferFunction(k * num, np.polyadd(den, k * num)), T=np.linspace(0, 0.4, 4000))
print(f"reference step: overshoot {(y.max() - 1) * 100:.1f} %, 2 % settling {t[np.where(abs(y - 1) > 0.02)[0][-1]] * 1e3:.0f} ms")

ks = np.logspace(0, 6, 3000)
R = np.array([np.sort_complex(np.roots(np.polyadd(den, kk * num))) for kk in ks])
plt.figure(figsize=(7, 6))
for j in range(3):
    plt.plot(R[:, j].real, R[:, j].imag, 'b.', ms=1.5)
plt.plot([0, 0, -p], [0, 0, 0], 'kx', ms=10, mew=2, label='poles')
plt.plot([-z], [0], 'ko', mfc='none', ms=10, mew=2, label='zero')
plt.plot(cl.real, cl.imag, 'r*', ms=14, label=f'design, k = {k:.0f}')
plt.axvline(0, color='gray', lw=.5); plt.axhline(0, color='gray', lw=.5)
plt.xlim(-130, 10); plt.ylim(-120, 120)
plt.title('Wien amplitude loop: L = k(s+z)/(s^2(s+p))')
plt.xlabel('sigma [1/s]'); plt.ylabel('jw [rad/s]'); plt.legend(); plt.grid(alpha=.3)
plt.savefig('../docs/wien_root_locus.png', dpi=110, bbox_inches='tight')
