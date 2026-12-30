# Oscillators, Function Generator and PLL | LTspice

![Function generator schematic](docs/schematics/function_generator.png)

## Overview

This project is a series of oscillator circuits that I designed in LTspice while studying control theory. Each circuit is treated as a feedback system: the oscillation condition is found with the Routh-Hurwitz criterion, amplitude control loops and phase-locked loops are designed with the root locus, and every prediction is compared with a transistor-level simulation.

The series starts with an RC phase-shift oscillator, continues with a Wien bridge under four kinds of amplitude control and a comparison of relaxation oscillators charged by a resistor and by current sources, and ends with a function generator built around a linear VCO and three phase-locked loops, the last of which uses a single CD4046 and can be built on a breadboard. A sine PWM generator puts the Wien bridge and the triangle generator together, once with a sine made by an op-amp that I built from ten transistors.

Every schematic comes in two versions. The plain file has comments in Turkish and the `_EN` file has the same circuit with comments in English.

## RC phase-shift oscillator

Three C-R sections and an inverting amplifier with gain K form the loop. With x = sRC the characteristic equation is

```
x^3 + 5x^2 + 6x + (1 + K) = 0
```

and the Routh array gives the stability condition 5·6 > 1 + K, so the circuit oscillates only for K ≥ 29. At K = 29 the auxiliary polynomial 5x² + 30 = 0 gives ω = √6/RC, which is 650 Hz for R = 10 kΩ and C = 10 nF.

`rc_phase_shift.asc` runs the circuit for K = 25, 29 and 32. The growth rates in the simulation agree with the real parts of the closed-loop poles.

| K | Closed-loop poles | Amplitude at 7 ms, 32 ms, 72 ms |
|---|---|---|
| 25 | −126 ± j4324 | 9.4 mV, 0.41 mV, 0.003 mV |
| 29 | ≈0 ± j4082 | 21.2 mV, 21.0 mV, 20.6 mV |
| 32 | +72.5 ± j3928 | 44.6 mV, 251 mV, 4.47 V |

Between 30 ms and 70 ms the poles predict that the amplitude at K = 32 grows by a factor of 18, and the simulation gives 17.8. At K = 29 the amplitude stays wherever it started, which shows that a linear oscillator has no preferred amplitude and needs a separate amplitude control.

## Wien bridge amplitude control

The Wien bridge oscillates at f₀ = 1/(2πRC) = 1.59 kHz when the amplifier gain is exactly 3. Four versions hold the gain at 3 in different ways. To test how each one recovers, the non-inverting input is shorted to ground for 10 ms at 0.4 s, and a 10 µV noise source stands in for the thermal noise that starts a real oscillator.

| Schematic | Amplitude control | Amplitude | THD | After the interruption |
|---|---|---|---|---|
| `wien_diode.asc` | Antiparallel 1N4148 diodes across part of the feedback | 9.1 V | 3.2 % | Back to full amplitude within 12 ms |
| `wien_lamp.asc` | Lamp with a thermal model, as in the HP200A | 4.3 V | 0.7 % | Overshoots to the supply rails and settles in about 1 s |
| `wien_jfet_agc.asc` | 2N3819 JFET driven by a peak detector | 6.55 V | 0.8 % | Bursts with a period of about 40 ms before it settles |
| `wien_pi_amplitude_control.asc` | JFET with a precision rectifier and a PI controller | set by Vref | 0.8 % | Follows the reference |

The diodes have no memory, so they act within every cycle, which makes the circuit recover quickly but bends the peaks of the sine. The lamp and the JFET detector remember the previous amplitude, so the sine is cleaner but the circuit responds slowly. `wien_jfet_agc.asc` contains three parameter sets. In the first two the JFET works only 0.12 V above pinch-off, where a gate change of 60 mV doubles its resistance, and the amplitude loop breaks into continuous bursts (squegging). Moving the operating point 0.43 V above pinch-off removes the bursts.

![Bursts of the JFET amplitude loop](docs/wien_jfet_bursts.png)

### Amplitude loop with a PI controller

Near a gain of 3 the envelope of the oscillation follows dA/dt = (ω₀/2)(K − 3)A, so the amplitude integrates any gain error. `wien_plant_identification.asc` opens the loop, drives the JFET gate with fixed voltages and measures how fast the amplitude grows or decays. The measured slope of 1100 1/s per volt agrees with the 1050 1/s per volt that follows from the JFET equations.

With the oscillator acting as an integrator, a PI controller makes the loop type 2:

```
L(s) = k(s + 10) / (s^2 (s + 110)),   k = 3568
```

The Routh array of s³ + p·s² + k·s + k·z requires z < p, so the PI zero must lie closer to the origin than the filter pole. The design has a crossover of 33 rad/s and a phase margin of 56°.

![Root locus of the Wien amplitude loop](docs/wien_root_locus.png)

For a reference step from 5 V to 6 V the model predicts 21.9 % overshoot, a 95 ms peak and 265 ms settling, and the simulation gives 25.3 %, 73 ms and 252 ms. The loop gain in the circuit is about 1.4 times higher than the estimate, most likely because the JFET resistance also changes with its drain voltage.

Three practical problems came up while building this circuit. The RC filter was first loaded by the controller input, which halved the measured amplitude and moved the target close to the rails. The source resistance of the gate divider then used up the whole range of the controller, so the bias needs a trimmer that also absorbs the wide pinch-off spread of the 2N3819. The third problem is not solved: after start-up or an interruption the integrator winds up and the output swings to the rails for a few hundred milliseconds before the loop takes over. This is a large-signal effect that the linear root locus cannot show.

## Relaxation oscillators and current sources

![Relaxation oscillator schematic](docs/schematics/relaxation_oscillator.png)

A relaxation oscillator charges a capacitor until it reaches the upper threshold of a 74HC14 Schmitt trigger, then discharges it to the lower threshold. `relaxation_oscillator.asc` runs three of them side by side with the same control voltage Vk, stepped from 1 V to 5 V. The first charges the capacitor through a resistor, the second from an ideal current source I = Vk/200k, and the third from a single 2N3904 that sinks I = (Vk − 0.65 V)/Re. The 74HC14 has no LTspice model, so I wrote a behavioural one in `hc14.lib` with the thresholds of the NXP datasheet, 0.53·VCC and 0.32·VCC.

| Vk | Resistor | Ideal current source | One transistor |
|---|---|---|---|
| 1.0 V | does not start | 246 Hz, 50 % | 1648 Hz |
| 2.0 V | does not start | 492 Hz, 50 % | 5112 Hz |
| 3.0 V | 552 Hz, 73 % | 739 Hz, 50 % | stopped |
| 5.0 V | 1184 Hz, 42 % | 1233 Hz, 50 % | stopped |

![Capacitor voltages, frequency and duty cycle](docs/relaxation_oscillator.png)

Through a resistor the capacitor can never charge above Vk, so the circuit only starts once Vk passes the upper threshold of 2.65 V. Near that point the last part of the exponential is very slow, so the frequency rises steeply and the duty cycle falls from 82 % to 42 %. The ideal current source does not care about the capacitor voltage, its ramps are straight, the frequency is exactly proportional to Vk at 246 Hz/V and the duty cycle stays at 50 %. The transistor gives a straight ramp as well, and a diode resets the capacitor at once, which makes a sawtooth. Its frequency rises linearly by about 3.5 kHz per volt, but above 2.25 V the emitter voltage leaves too little room across the transistor, it saturates and the oscillation stops. This compliance limit is the price of a real current source.

## Function generator

`function_generator.asc` is built from six blocks.

1. **Integrator.** Its non-inverting input sits at Vc/2. A BS170 switches a 50 kΩ resistor to ground, which reverses the capacitor current, so the triangle rises and falls with the same slope.
2. **Schmitt trigger.** It turns the triangle around at ±5 V. Because the slope is proportional to Vc and the thresholds are fixed, the frequency is f = Vc/(8·R·C·Vt) = 250 Hz/V.
3. **Sine shaper.** A 2N3904 differential pair has the transfer curve tanh(Vin/2VT), which rounds the tips of the triangle into a sine.
4. **Waveform selector.** It picks the sine, the triangle or the square wave and buffers it.
5. **Amplitude.** A potentiometer in the feedback of an inverting amplifier.
6. **Offset and output.** A summing amplifier adds the offset, and a 2N2222 and 2N2907 push-pull stage drives the 50 Ω output.

| Vc | Frequency | Ideal | Error |
|---|---|---|---|
| 0.1 V | 24.94 Hz | 25 Hz | −0.24 % |
| 1 V | 248.6 Hz | 250 Hz | −0.55 % |
| 5 V | 1229 Hz | 1250 Hz | −1.6 % |
| 10 V | 2428 Hz | 2500 Hz | −2.9 % |

The error at high frequencies comes from the 13 V/µs slew rate of the comparator. While its output changes state, the triangle keeps rising for about 3 µs and overshoots the threshold. On real parts the input offset of the op-amp will add an error at very low control voltages.

The distortion of the sine depends strongly on the amplitude at the base of the differential pair. Emitter resistors of 47 Ω make the middle of the transfer curve more linear, and together with the right amplitude they bring the THD down to 0.35 %.

| Emitter resistors | Lowest THD |
|---|---|
| none | 1.29 % |
| 47 Ω | 0.35 % |
| 100 Ω | 0.67 % |
| 220 Ω | 1.86 % |

The minimum is narrow, and a 5 % change in the amplitude triples the distortion, so on a breadboard Rb should be a 270 Ω resistor in series with a 100 Ω trimmer. The parameter Rsym changes the ratio of the two slopes and turns the triangle into a sawtooth. The rising part takes Rsym/Rin of the period, and the frequency changes with it.

![Outputs of the function generator](docs/function_generator_waveforms.png)

With a 1 kΩ load all three waveforms reach a fundamental of 3.82 V at amp = 0.8, the offset control moves the output by ±2.2 V, and the sine keeps its THD of 0.35 %. The feedback of the output amplifier is taken after the push-pull stage. When it is taken before the stage instead, the dead zone of the two transistors around zero is no longer corrected and the THD rises to 9.7 %.

## Sine PWM

![SPWM schematic](docs/schematics/spwm_sine_triangle.png)

`spwm_sine_triangle.asc` compares a 48 Hz sine with a 2.1 kHz triangle, which is the way the gate signals of a single-phase inverter are made. The sine comes from a Wien bridge with diode amplitude control, the triangle from a Schmitt trigger and an integrator, and a third op-amp is the comparator. A two-stage RC filter after the comparator takes the sine back out of the PWM signal, standing in for the LC filter of a real inverter. A 10 kΩ pot sets the sine amplitude, which is the modulation index.

| Quantity | Design | Simulation |
|---|---|---|
| Sine frequency, 1/(2πRC) | 48.2 Hz | 48.16 Hz |
| Triangle frequency, Rb/(4·Ra·Ri·Ci) | 2083 Hz | 2087 Hz |
| Triangle amplitude, 10.5 V·Ra/Rb | 7.0 V | 6.96 V |
| Modulation index at POT = 0.6 | | 0.79 |
| Recovered sine | 8.35 V | 8.13 V, THD 2.0 % |

![PWM, recovered sine and spectrum](docs/spwm.png)

The width of every pulse follows the instantaneous value of the sine, so the average of the PWM signal is the sine scaled by the comparator swing over the triangle peak. The spectrum shows the sine at 48 Hz and the carrier at 2.1 kHz with its sidebands, repeated at multiples of the carrier, and these are what the filter has to remove. The recovered sine is 3 % smaller than the prediction because the filter already attenuates 48 Hz a little. Most of its distortion comes from the sine itself, which the diodes flatten to a THD of 2.4 %. Above POT = 0.77 the sine peaks exceed the triangle, some pulses disappear and the modulation is overdriven.

### Discrete op-amp

![Discrete op-amp schematic](docs/schematics/discrete_opamp_test.png)

To see what is inside an op-amp I built one from ten transistors in `discrete_opamp_test.asc`. A differential pair with a current mirror load forms the input stage, a common emitter stage loaded by a current source gives most of the gain, and a complementary emitter follower biased by two diodes drives the output. Cc is the Miller capacitor that sets the dominant pole. The schematic tests it as a non-inverting amplifier with a gain of 10 and as a unity-gain buffer, and it suggests two experiments, shorting the bias diodes (RSHORT = 1) and making Cc almost zero (CCOMP = 1p).

| Version | Gain | THD at 5 V peak | Buffer step overshoot | 10 to 90 % rise |
|---|---|---|---|---|
| As drawn | 9.987 | 0.016 % | 0 % | 141 ns |
| RSHORT = 1, no bias | 9.985 | 0.116 % | 0.8 % | 146 ns |
| CCOMP = 1p | 9.987 | 0.011 % | 45.9 % | 4 ns |

![Output error and step response of the discrete op-amp](docs/discrete_opamp.png)

Without the bias diodes the output pair has a dead zone, and the output error shows a spike at every zero crossing, the same crossover distortion as a push-pull stage without bias. The loop gain hides most of it, but the THD still rises seven times. Without Cc the buffer becomes much faster and nearly unstable, with almost half of the step as overshoot and a ringing tail. `spwm_discrete_opamp.asc` uses this op-amp for the Wien bridge, and the sine comes out at 48.19 Hz with an amplitude 1 % lower and the same THD of 2.5 %.

## Phase-locked loops

In a PLL the VCO frequency is integrated into its phase, so the VCO behaves as Kv/s. The phase detector compares this phase with the reference, and a PI loop filter adds a second integrator. All three versions use the same loop structure as the Wien amplitude loop:

```
L(s) = k(s + 50) / (s^2 (s + 785))
```

with a crossover near 30 Hz and a phase margin above 60°.

![Root locus of the PLLs](docs/pll_root_locus.png)

### XOR and phase-frequency detectors

`pll_xor.asc` and `pll_pfd.asc` reuse the VCO of the function generator and a level shifter that turns its ±13 V square wave into 0 to 5 V logic levels. The first uses an XOR gate (74HC86) as the phase detector. The second uses a phase-frequency detector built from two D flip-flops and an AND gate (74HC74 and 74HC08), which is the same structure as PC2 in the CD4046.

| Test | XOR | PFD |
|---|---|---|
| Reference 700 Hz | Locks with a phase difference of −89.4° | |
| Reference 1000 Hz | Does not lock, the VCO stays near 620 Hz | Locks in about 150 ms with a phase error of 0° |
| Reference step from 1000 Hz to 1200 Hz | | Tracks the step, the phase error returns to 0° |

The XOR loop starts with Vc = 2.5 V, which is 625 Hz, because its integrator is referenced to half the supply. The PFD loop starts from Vc = 0, where the VCO is almost at rest.

![PFD PLL locking and tracking a step](docs/pll_pfd_lock.png)

When the two frequencies differ, the average output of the XOR stays close to its midpoint, so the integrator receives almost no information about which way to move. The PFD knows in every cycle which input is ahead, and it locks from far away. For the reference step the model predicts 17.6 % overshoot, a 17 ms peak and 52 ms settling of the control voltage, and the simulation of the PFD loop gives 19.9 %, 18.8 ms and 53 ms.

### CD4046 breadboard version

![CD4046 PLL schematic](docs/schematics/pll_cd4046.png)

`pll_cd4046.asc` uses a single CD4046 with a passive loop filter at 5 V. LTspice has no model for this chip, so I wrote a behavioural one in `cd4046.lib` from the design equations in the TI datasheet, with a symbol in `CD4046.asy` whose pins follow the DIP package. Its VCO agrees with the datasheet equations.

| VCOin | Model | Datasheet equation |
|---|---|---|
| 0 V | 453.1 Hz | 453.1 Hz |
| 1.7 V | 951.4 Hz | 951.5 Hz |
| 5 V | 1918.8 Hz | 1919.0 Hz |

The PC2 output of the CD4046 has three states. Between phase-error pulses it is disconnected and C2 keeps its voltage, so even the passive R3, R4 and C2 network forms an integrator and the loop stays type 2. With R1 = 68 kΩ, R2 = 390 kΩ and C1 = 10 nF the VCO covers 256 Hz to 1721 Hz, and 1 kHz falls at Vc = 2.54 V, close to half the supply.

| Test | Model | Simulation |
|---|---|---|
| Control voltage in lock at 1 kHz | 2.54 V | 2.539 V |
| Reference step from 1000 Hz to 1030 Hz | 15.5 %, 19 ms peak, 57 ms settling | 18.4 %, 18.8 ms, 58 ms |
| Reference step from 1000 Hz to 1300 Hz | outside the linear range | 8.5 %, 76 ms peak, 108 ms settling |

![Lock and frequency step of the CD4046 PLL](docs/pll_cd4046_lock.png)

The large step drives the phase error beyond the linear range of the detector, so the response no longer follows the linear model.

## Files

| File | Description | Schematic |
|---|---|---|
| `rc_phase_shift.asc` | RC phase-shift oscillator for K = 25, 29 and 32 | [view](docs/schematics/rc_phase_shift.png) |
| `wien_diode.asc` | Wien bridge with diode amplitude control | [view](docs/schematics/wien_diode.png) |
| `wien_lamp.asc` | Wien bridge with a lamp and its thermal model | [view](docs/schematics/wien_lamp.png) |
| `wien_jfet_agc.asc` | Wien bridge with JFET AGC, three parameter sets | [view](docs/schematics/wien_jfet_agc.png) |
| `wien_plant_identification.asc` | Open-loop measurement of the amplitude dynamics | [view](docs/schematics/wien_plant_identification.png) |
| `wien_pi_amplitude_control.asc` | Wien bridge with a PI amplitude loop | [view](docs/schematics/wien_pi_amplitude_control.png) |
| `function_generator.asc` | Linear VCO, sine shaper and output stage | [view](docs/schematics/function_generator.png) |
| `pll_xor.asc` | PLL with an XOR phase detector | [view](docs/schematics/pll_xor.png) |
| `pll_pfd.asc` | PLL with a phase-frequency detector | [view](docs/schematics/pll_pfd.png) |
| `pll_cd4046.asc` | PLL with a CD4046, the breadboard version | [view](docs/schematics/pll_cd4046.png) |
| `relaxation_oscillator.asc` | Relaxation oscillators charged by a resistor, an ideal current source and a transistor | [view](docs/schematics/relaxation_oscillator.png) |
| `spwm_sine_triangle.asc` | Sine PWM with a Wien bridge, a triangle generator and a comparator | [view](docs/schematics/spwm_sine_triangle.png) |
| `spwm_discrete_opamp.asc` | The same SPWM with the sine made by the discrete op-amp | [view](docs/schematics/spwm_discrete_opamp.png) |
| `discrete_opamp_test.asc` | Op-amp built from 10 BJTs, tested as an amplifier and a buffer | [view](docs/schematics/discrete_opamp_test.png) |
| `*_EN.asc` | The same schematics with comments in English |  |
| `oa.lib` | Op-amp models (10 MHz, ±13 V output, optional 13 V/µs slew rate) |  |
| `cd4046.lib`, `CD4046.asy` | Behavioural CD4046 model and its symbol |  |
| `hc14.lib`, `HC14.asy` | Behavioural 74HC14 Schmitt trigger and its symbol |  |
| `spwm.lib` | Op-amp model of the SPWM schematics and the discrete op-amp |  |
| `scripts/root_locus.py`, `scripts/root_locus.m` | Root locus of the Wien amplitude loop |  |
| `scripts/pll_design.py` | Loop design of the three PLLs |  |
| `scripts/thd.py` | THD over a whole number of periods |  |
| `scripts/pll_analysis.py` | Frequency, phase error and step response of a PLL run |  |
| `scripts/relaxation_analysis.py` | Frequency and duty cycle of the relaxation oscillators |  |
| `scripts/spwm_analysis.py` | Sine, triangle, PWM spectrum and recovered sine |  |
| `scripts/discrete_opamp_analysis.py` | Gain, THD and step response of the discrete op-amp |  |
| `scripts/ltspice_raw.py` | Reader for binary LTspice .raw files |  |

All paths are relative, so the folder structure has to be kept for the schematics to run. The scripts read `.raw` files written with `.options plotwinsize=0`, which the PLL, Wien PI, SPWM and discrete op-amp schematics already contain.

## Models

The op-amps in `oa.lib` are simple macromodels with a gain of 100 dB, a 10 MHz gain-bandwidth product and an output that clips at ±13 V. The version used in the function generator and the PLLs also has the 13 V/µs slew rate of a TL072. The SPWM schematics use an even simpler op-amp from `spwm.lib`, with a 3 MHz gain-bandwidth product, a 13 V/µs slew rate and an output that clips at ±10.5 V. The CD4046 model is behavioural and covers the VCO, both phase comparators, the inhibit input, the source follower and the zener. The VCO of a real CD4046B can differ from the datasheet equations by around 20 % and varies between parts, so R1 may need a trimmer, while the loop itself corrects the difference. The 74HC14 model is behavioural as well and covers the two thresholds, the output resistance and the supply current. The transistors, diodes and the 2N3819 use the models from the LTspice library, except in the discrete op-amp, whose transistor models in `spwm.lib` are close to the 2N3904 and 2N3906.

## Earlier work

Before this series I built several of these oscillators in Proteus, including a Wien bridge with JFET amplitude control and an NE555 oscillator: [Proteus-Analog-Oscillators](https://github.com/1337leets/Proteus-Analog-Oscillators).

## Status

All circuits have been simulated. The next step is to build the function generator and the CD4046 PLL on a breadboard. The integrator windup in the Wien PI loop is still open.

## Tools

LTspice 26.0.1, Python 3 with NumPy, SciPy and Matplotlib, MATLAB with the Control System Toolbox (optional)

## License

The schematics, scripts, documentation and my own models are released under the Apache License 2.0, which is given in `LICENSE`. The transistor, diode and JFET models belong to the LTspice library of Analog Devices.
