%% Root locus of the Wien-bridge amplitude loop (PI controller with an RC filter)
% Plant: the envelope obeys dA/dt = (w0/2)(K-3)A, which acts as an integrator of the control voltage
% L(s) = Gp/s * 1/(tauf*s+1) * (1+s*Rz*Ci)/(s*Ri*Ci)
A0   = 5;           % target amplitude [V peak]
dsig = 1100*0.204;  % d(sigma)/d(ctl) [1/s/V], measured in wien_plant_identification.asc
Gp   = A0*dsig/pi*0.909;
Ri = 1e6; Ci = 1e-6; Rz = 100e3; tauf = 9.1e-3;

s = tf('s');
G = Gp/s * 1/(tauf*s+1);
C = (1+s*Rz*Ci)/(s*Ri*Ci);
L = C*G;

figure; rlocus(L); hold on
plot(real(pole(feedback(L,1))), imag(pole(feedback(L,1))), 'r*', 'MarkerSize', 12)
title('Wien amplitude loop'); sgrid(0.7, [])
figure; margin(L)
figure; step(feedback(L,1), 0.5); title('Reference step (normalized envelope)')
% Try Rz = 30k (the zero moves towards the filter pole) and Rz = 300k and compare
