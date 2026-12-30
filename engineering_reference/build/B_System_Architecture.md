# System architecture

> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.


This is the short architecture reference. Section numbers in brackets refer to Deliverable A.

## 1. What the system does

Input: 1.8 V and two differential ECG leads. Output: one of five lines (N, S, V, F, Q) goes high for every heartbeat, about 125 ms after the R peak. No signal is converted to a number. Everything is simulated in SKY130; there is no silicon.

![Complete system](../figures/system_block.png)

Table: Key figures (typical corner, simulated)
| Quantity | Value |
|---|---|
| Accuracy on DS2, circuit model | 95.17 % (49,579 beats) |
| Recall N / S / V / F, refitted model | 98.2 / 51.7 / 88.2 / 17.5 % (old model 98.9 / 36.4 / 86.8 / 18.8) |
| Ten simulated chips, refitted model | 93.93 % mean, 92.98 % worst (old model 94.42 and 93.63) |
| Retrained weights (28 December) | 95.14 % nominal, 95.19 % estimated from 286 transistor beats, 94.48 % chip mean, 93.69 % worst; recall N/S/V/F 98.97 / 33.97 / 86.87 / 18.56 % |
| Energy, power | 18.8 nJ per beat, 23.5 nW |
| Devices | 3,550 transistors, 1,477 ReRAM cells |

## 2. Subsystems

Table: Subsystems
| Subsystem | Implementation | Verification | Status |
|---|---|---|---|
| Lead 1 amplifier | `fe9_10` (low-threshold loads), instance Xfe1 | Runs in corners; all front-end runs; drawing simulated with its wiring | Final, transistor level; drawn |
| Lead 2 amplifier | `fe2_10`, instance Xfe2 | All front-end runs; drawing simulated with its wiring | Final, transistor level; drawn |
| Detector bias | `bias9`, NET 204–217, instance Xdb | Inside detector runs | Final, transistor level; drawn |
| R-peak detector | `rpeak_detector_v10`, instance Xdet | 28 of 28 beats of 12 records in the slow corner; 100 simulated chips; 45 front-end windows in three corners | Final; 16 of 100 simulated chips miss one of two limits; drawn |
| High-pass and followers | in `fxcore` | Fit to transistor runs, 0.06–1.5 mV rms; noise 19.8 µV | Final, transistor level; drawn |
| Delay timers | `fdly`, Xd1–Xd4 | Corners, mismatch chips (2 % spread), drawing simulated | Final; needs trim in corners; drawn |
| RR timer, F1, F2 | in `fxcore`: Xt1–Xt9, Xte | 49 beats transistors; all beats model | Final |
| R amplitude features F3, F4, F8 | in `fxcore`: Xl01–Xl18, Xen0, Xen1 | 49 beats transistors; all beats model | Final |
| P-wave memory F5 | in `fxcore`: Xc1–Xc5, Xr0–Xr9, Xw/Xv/Xx, X55–X58 | 49 beats; token ring test; switch test | Final; read switches changed 28 December |
| F6, F7 samples | in `fxcore`: X61, X62, X71–X74 | 49 beats transistors | Final |
| Current reference | `iref9` (drawing `iref10`), instance Xref | Corners, 16 trim codes | Final; drawn; trim storage simulated |
| Converter 1.8 to 0.88 V | `halver`, instance Xconv; 20 nF off chip | Start-up and efficiency in corners with the trimmed code | Final, transistor level; drawn |
| Classifier input stage | `buf8`, `buf16`, `rowdrv`, `rect` | Wake-up tests; 286 beats | Final; reference hold added 28 December |
| Crossbar layer 1 | 9 × 64 pairs = 1,152 cells `cell` | 286 beats; layout | Access transistor real, ReRAM behavioural |
| Crossbar layer 2 | 65 × 5 = 325 cells | same | same |
| ReRAM device | `rram`, NET 1034: PDK read equation | Against PDK equation 0.011 %; set, reset, read disturb of one cell | Behavioural; not measured |
| Neurons | `neuron`, 64 instances | 286 beats, corners, 8 mismatch chips (earlier weights) | Final, transistor level; drawn |
| Output stage and decision | `sink` × 5, `wta`, `latch` × 5 | Corners, 16 mismatch chips, extraction of `wta` | Final, transistor level |
| Sequencer | `seq`, NET 1229–1273 | Corners | Final, transistor level |
| Weights | `weights_v2.npz`, SHA 22902d58 (adopted 28 December); before: `weights.npz`, SHA bc3c52d1 | Trained on DS1 only, seed 42 | Final, frozen |
| ReRAM programming | `programming/ckt.py`, `prog.py` | 811 of 811 cells in three corners, 12 of 12 beats after writing, assumed spread | Designed, simulated; cells drawn, not assembled |
| Trim storage | ReRAM pairs with latch, `programming/` | 160 of 160 bits with mismatch, three corners | Designed, simulated |
| Test modes, pads | Pad diodes simulated only | none | Not designed |
| Top-level layout | `core13`: all blocks wired, 1173 × 2798 µm, without pads and programming circuit | Design rules 0 errors, netlist unique, second comparison with the system netlist, antenna rule | Core drawn; not ready for fabrication |

## 3. Signal flow and timing

1. Amplifiers and high-pass follow both leads continuously. A ring of ten capacitors stores the last 237 ms of lead 1.
2. The detector raises FIRE about 3 ms after the R peak.
3. Interval, amplitudes and stored P wave are captured at once; further samples follow at 14, 60 and 120 ms.
4. `go` rises. The classifier powers up, computes, stores its answer after 2.55 µs and powers down.

![Sampling sequence](../figures/sampling_timing.png)

## 4. Interfaces

Table: Signals between the blocks
| From → to | Name | Kind | Range | Timing |
|---|---|---|---|---|
| Electrodes → amplifiers | `in1p/n`, `in2p/n` | Differential voltage | up to a few mV | Continuous |
| Amplifier 1 → detector, extractor | `ecg1` | Voltage | rest ≈ 250 mV; 85 to 606 mV seen | Continuous, about 1.4 ms delay |
| Amplifier 2 → extractor | `ecg2` | Voltage | rest ≈ 390 mV | Continuous |
| Detector → extractor | `trig` (FIRE) | Pulse, 0 to 0.88 V, 1.3 ms | rising edge counts | about 3 ms after the R peak |
| Extractor → classifier | `f0`…`f7` | **Charge held on a floating capacitor**, 1 to 8 pF | 96 to 530 mV wide per feature | Valid from their sample time until 5 ms after `go` |
| Extractor → classifier | `vcm` | Voltage reference | about 300 mV | Continuous |
| Extractor → classifier | `go` | Rising edge | 0 to 0.88 V | 120 to 123 ms after FIRE |
| Classifier → extractor | `en` | Enable, 0 to 1.8 V | – | High for 2.67 µs |
| Classifier → outside | `y0`…`y4` | Logic voltage | 0 or 1.8 V, one high | 2.55 µs after `go`, held until the next answer |
| Converter → front end | `v09` | Supply | 877.8 to 879.8 mV | Continuous |
| Reference → all | `vb` | Bias gate voltage | 297 mV | Continuous |


## 5. Front end

![Front end](../figures/frontend_block.png)

Every feature is a voltage difference made on one floating capacitor: top plate released, bottom plate moved from the old to the new value [9.6]. The interval is a voltage ramp of 178 mV per second. All delays are $t=C v_b/I$.

Table: The eight features at a glance
| Feature | Pin | Definition in the circuit | Question |
|---|---|---|---|
| F1 `rr_deviation` | `f0` | RR interval minus its running average | Early or late compared with the usual rhythm? |
| F2 `rr_diff` | `f2` | RR interval minus the previous one | Sudden change of rhythm? |
| F3 `r_amp_diff` | `f5` | R amplitude, lead 1, minus the last beat's | Did the beat change its shape? |
| F4 `lead2_r_amp_diff` | `f1` | The same on lead 2; the classifier takes its magnitude | Same question from another direction |
| F5 `pwave_amp` | `f3` | Level at about R − 131 ms minus level at about R − 201 ms | Is there a P wave? |
| F6 `t_wave_80ms` | `f4` | Level of lead 1 at R + 120 ms | What follows the QRS? |
| F7 `slope_mean` | `f6` | Level at R + 60 ms minus level at R + 14 ms | How does the QRS end? |
| F8 `r_amplitude` | `f7` | Level of lead 1 at R | How tall is the beat? |


## 6. Classifier

![Classifier](../figures/classifier_flow.png)

Layer 1: nine row pairs × 64 columns, signed weights on two cells. The neuron holds its column at 0.302 V and gives $h=\min(0.75,\,R_f\max(0,I))$ above it. Layer 2: 65 × 5 cells, positive weights only. The largest class current wins.

## 7. Supply and bias

A switched-capacitor converter makes 879 mV from 1.8 V at 74.7 % efficiency. One reference of 95 pA sets all currents and times of the front end. It needs a 4-bit trim in process corners. The bits can be stored in ReRAM pairs (simulated); how a tester finds the right code is only proposed.

![Energy of an average beat](../figures/energy_breakdown.png)

## 8. Limits of this architecture

- Two of three S beats and four of five F beats are missed with the adopted (retrained) weights.
- In the fast corner (45 °C, 1.98 V) a beat costs about 37 nJ, more than the goal of 30 nJ.
- The ReRAM is the PDK's equation. The programming circuit is simulated, its cells are drawn, but it is not assembled; forming is not modelled.
- The core is drawn and wired, but pads, the programming circuit and signoff are missing. The design is not ready for fabrication.
