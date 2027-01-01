# Part III. Analog feature-extraction frontend

## Chapter 8. Feature extraction theory

### 8.1 What features must do

The network sees eight numbers per beat. They must answer three questions: *Did the beat come at the right time? Does it have the right size and shape? Did something precede it?* The eight features cover them as follows.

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

"R" here means the rising edge of FIRE, about 3 ms after the peak. Names in code font are the names in the Python reference. **F6 is still called `t_wave_80ms` although it is now sampled at 120 ms.** The order of the classifier inputs follows the pins `f0`…`f7`: F1, F4, F2, F5, F6, F3, F7, F8.

![Distribution of every feature on DS2, by class. Box: middle half of the beats, line: 95 %. Values are the voltages the circuit delivers](../figures/feature_distributions.png)

![Two features at a time on DS2. Rhythm features separate S and V beats from N; no single plane separates F](../figures/feature_scatter.png)

### 8.2 The ten points for every feature

The full treatment of each feature is in Part IV. The tables here give the reasoning in one place.

Table: Meaning, usefulness and range
| Feature | Physiological meaning | Why it helps the classification | Expected input at the electrode | Output, 99 % of DS1 beats, relative to `vcm` |
|---|---|---|---|---|
| F1 | Prematurity; S and V beats start before the sinus node would fire | Separates early beats from N | RR 0.3 to 2 s | −77 to +90 mV |
| F2 | Change from beat to beat; long pause after a premature beat | Separates the first early beat of a run | same | −103 to +119 mV |
| F3 | Ventricular beats spread through muscle, not through the conduction system, and change size | V and F | 0.3 to 3 mV R waves | −278 to +242 mV |
| F4 | Same, seen from the chest lead | V and F, mostly by magnitude | 0.2 to 2 mV | −116 to +136 mV |
| F5 | Atrial contraction before the QRS; absent before V beats, moved in S beats | S, F | 0.05 to 0.3 mV | −55 to +41 mV |
| F6 | End of a wide QRS or start of ST segment | V, F | −0.5 to +0.5 mV | −104 to +56 mV |
| F7 | Width and direction of the QRS end | V, F, bundle branch block | −2 to +1 mV | −397 to +133 mV |
| F8 | Size and polarity of the QRS | V, F | −1 to +3 mV | −143 to +364 mV |

Table: Noise, timing and accepted failure cases
| Feature | Sensitivity to noise | Sensitivity to timing | Known failure cases |
|---|---|---|---|
| F1 | Only through trigger jitter: 1 ms = 0.18 mV | Low | Pauses, runs of S beats pull the average along |
| F2 | same | Low | Second and later beats of a run look normal |
| F3, F8 | 11 µV × 113 = 1.2 mV rms | High on narrow R waves: 1 ms after a 40 ms wide peak costs a few per cent of the height | Two-peaked QRS (records 108, 111, 118) |
| F4 | 15 µV × 95 = 1.5 mV | same | Lead differs between records |
| F5 | Small signal: P wave 5 to 25 mV | ±12 ms by design (phase of the memory clock) | Heart rates where the last T wave falls on the sample |
| F6 | Small signal | Low: flat optimum from 100 to 140 ms | Late or second-peak triggers |
| F7 | Low | First sample lies on the falling edge: high | Late triggers |

*Noise is calculated from 11 µV rms electrode noise and the measured gain. kT/C noise of a 1 pF capacitor at 37 °C is 65 µV (theoretical) and can be ignored.*

### 8.3 Mathematical definitions: ideal and built

Table: Reference definition (Python) and circuit
| Feature | Reference in Python | Built circuit | Why different |
|---|---|---|---|
| F1 | $RR_i-m_i$, average weight 0.015 | weight 1/16 = 0.0625 | 30 pF instead of 130 pF, slightly better on held-out patients |
| F2 | $RR_i-RR_{i-1}$ | same | – |
| F3, F4 | $s(R_i)-s(R_{i-1})$ | after a 1.4 Hz high-pass | Baseline drift would dominate |
| F5 | $s(R-131\text{ ms})-s(R-206\text{ ms})$ | mean ages 131 and 201 ms, each ±12 ms | Slots of a free-running ring |
| F6 | $s(R+80\text{ ms})$ | $s(R+120\text{ ms})$ | Tolerates trigger errors |
| F7 | $s(R+14)-s(R+69)$ | $s(R+60)-s(R+14)$, opposite sign | Fewer switches; the sign is irrelevant for a trained network |
| F8 | $s(R)$ | same, high-passed | – |

### 8.4 How the features were chosen

**What happened (November 2026).** `frontend_optimization.py` built a pool of candidate features: intervals, amplitudes, slopes, areas, wave levels of both leads. A greedy search added one candidate at a time. For every candidate a random forest (200 trees, depth 15) was trained on DS1 and scored **on DS2**; the best candidate stayed.

![Accuracy of the random forest against the number of features. Each step was chosen on DS2, so the curve is optimistic](../figures/feature_count.png)

Table: Greedy search result
| Features | 1 | 2 | 3 | 4 | 5 | 6 | 7 | **8** | 12 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| DS2 accuracy, % | 85.77 | 90.17 | 92.42 | 93.57 | 94.52 | 95.22 | 95.44 | **95.70** | 96.06 |

**What this does and does not show.**

- It shows that the gain per feature falls quickly. After six features each one adds about 0.1 to 0.3 points. Eight is a sensible compromise.
- It does **not** show that these eight are the best set for unseen patients, because the score that chose them is the test score.
- A random forest judges features differently from the final network. The importance of features in the final network is measured below.

**Rejected candidates.** The interval *after* the beat was among the best in early lists, but a circuit that answers after 125 ms cannot know it. QRS area and slope maxima need integrators or differentiators that were judged too costly. No measured energy comparison exists for them.

**Repeated without DS2 (29 December).** The choice of features and of the network size was repeated on DS1 patients only. Every number below is accuracy on DS1 patients that were held out from training (**modelled**).

Table: Search for eight features on DS1 only (random forest, 38 candidates, ideal software features)
| Set | Accuracy | S recall | V recall | F recall |
|---|--:|--:|--:|--:|
| Eight features found, all candidates allowed | 93.55 % | 32.1 % | 63.9 % | 0.0 % |
| Eight features found, only those known when the beat is decided | 93.63 % | 0.8 % | 71.2 % | 0.0 % |
| All 38 candidates | 92.91 % | 10.4 % | 56.9 % | 0.0 % |
| The circuit's eight, with their circuit errors | 90.91 % | 14.0 % | 67.7 % | 0.9 % |

The first set (`rr_ratio`, `compensatory_ratio`, `beat_instability_L1`, `rr_std_10`, `rr_std_20`, `corr_L0L1`, `pre_rr`, `rr_asymmetry`) uses the beat *after* the one to be classified, so this circuit cannot build it. The causal set is `rr_ratio`, `beat_instability_L1`, `qrs_width_L1`, `rel_width_L0`, `qrs_area_L0`, `max_slope_L1`, `peak_amp_L1`, `st_discordance_L0`. The comparison is not fair to the circuit: the candidates are exact software values, the circuit's features carry its errors. For a random forest the found sets are better. The deciding test is the real network:

Table: The same sets in the final network (8–64–5, final training recipe), held-out DS1 patients, two partitions
| Features | Accuracy, no chip errors | Mean of simulated chips | S / V / F recall |
|---|--:|--:|--:|
| Found on DS1, all candidates | 93.98 % | 93.27 % | 2.0 / 70.5 / 0.0 % |
| Found on DS1, causal | 93.58 % | 93.26 % | 0.3 / 70.7 / 0.0 % |
| **The circuit's eight, with circuit errors** | **94.20 %** | **93.93 %** | 4.9 / 74.0 / 0.0 % |

**In the network the search finds nothing better than the circuit's eight features.** They were chosen in November with DS2 in view, but the choice holds on DS1 patients alone. No redesign is justified. Two partitions separate the sets by only 0.2 to 0.7 points, so this shows that the set is not worse; it does not prove that it is the best one.

Table: Network size and removed features, final circuit features and training recipe, two partitions of DS1
| Network | Accuracy, no chip errors | Mean of simulated chips | V recall |
|---|--:|--:|--:|
| 32 hidden neurons | 94.22 % | 94.09 % | 71.5 % |
| **64 (built)** | 94.20 % | 93.93 % | 74.0 % |
| 96 | 94.17 % | 93.86 % | 71.5 % |
| 128 | 94.38 % | 94.08 % | 74.4 % |
| 64, without F1 | 94.17 % | 93.99 % | 72.6 % |
| 64, without F2 | 94.14 % | 93.78 % | 73.3 % |
| 64, without F3 | 93.24 % | 93.00 % | 72.6 % |
| 64, without F4 | 93.82 % | 93.31 % | 67.3 % |
| 64, without F5 | 94.41 % | 94.30 % | 78.3 % |
| 64, without F6 | 92.79 % | 92.66 % | 55.5 % |
| 64, without F7 | 94.31 % | 94.05 % | 73.4 % |
| 64, without F8 | 94.40 % | 94.00 % | 74.5 % |

- **The network size does not matter between 32 and 128.** The two partitions differ by more than the sizes do. 32 neurons would halve the arrays; 64 were built and stay.
- F6, F3 and F4 carry the accuracy. F1, F5, F7 and F8 can each be removed without a measurable loss on these patients. F1 is needed for S beats: without it S recall falls from 4.9 to 0.8 %.
- S recall on held-out DS1 patients is only 4 to 6 %. The 34 % on DS2 come mostly from one record (Section 23.1).

*Source: `FX/sel_ds1.py`, `FX/exp6.py`, `FX/exp8.py`; `RES/sel_ds1.txt`, `RES/sel_ds1_causal.txt`, `RES/exp6.txt`, `RES/exp8.txt`.*

### 8.5 Importance in the final network

One feature at a time was shuffled between beats of DS2, so the network got wrong values of it. The table gives the change (**modelled**, final weights).

Table: Effect of shuffling one feature, DS2, percentage points
| Shuffled | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Accuracy | −1.56 | −1.75 | −1.42 | −0.83 | −0.14 | **−3.33** | −0.27 | −0.06 |
| S recall | **−33.1** | −24.5 | −1.6 | −0.3 | −2.4 | −8.3 | −8.4 | +0.8 |
| V recall | −5.1 | −4.2 | −6.8 | −5.1 | −0.7 | **−20.4** | +0.1 | −1.0 |
| F recall | −2.4 | +1.3 | −5.0 | −11.2 | −16.2 | −18.0 | **+24.8** | −15.1 |

![Change of accuracy and of S, V and F recall when one feature is shuffled](../figures/feature_importance.png)

**Reading the table.** S beats are found almost only by F1 and F2: they are early but look normal. V beats are found mostly by F6, the level after the QRS. F5 and F8 matter little for accuracy but carry the few F beats. F7 is an oddity: *wrong* F7 values find more F beats. The trained network uses F7 in a way that fits the F beats of the DS1 patients and not those of record 213. This is a generalisation failure, not a circuit fault. On DS1 the same shuffle changes F recall by only +2.5 points.

*Source: `REF/tools/feature_facts.py`, `REF/data/feature_facts.json`.*

### 8.6 Correlation between features

F1 and F2 share the same interval. F3, F4 and F8 share the R amplitude. The matrix shows how much is redundant.

![Rank correlation between the eight circuit features on DS2](../figures/feature_correlation.png)

## Chapter 9. Analog frontend architecture

### 9.1 Overview

![Analog front end. Left: always running. Right: sampled at the times given in the boxes](../figures/frontend_block.png)

Table: Blocks of the front end
| Block | Subcircuit, line | Instance | Transistors | Capacitor area | Task |
|---|---|---|--:|---|---|
| Lead 1 amplifier | `fe9`, `NET:27` | `Xfe1` | 84 | 0.067 mm² | Gain 113, 0.6 to 178 Hz, drives the detector |
| Lead 2 amplifier | `fe2`, `NET:99` | `Xfe2` | 81 | 0.062 mm² | Gain about 95 |
| Detector bias | `bias9`, `NET:204` | `Xdb` | 9 | 0.012 mm² | `vref`, `vg` for the detector |
| R-peak detector | `rpeak_detector_v10`, `NET:445` | `Xdet` | 376 | 0.049 mm² | FIRE |
| Extractor core | `fxcore`, `NET:650` | `Xfx` | 542 | 0.124 mm² | Features, timing |
| Delay cell | `fdly`, `NET:630` | 8 inside `fxcore` | 12 | set by the delay | One time interval |
| Reference | `iref9`, `NET:945` | `Xref` | 95 | 0.000 mm² | 95 pA |
| Converter | `halver`, `NET:872` | `Xconv` | 63 | 0.100 mm² | 0.88 V |

*Counts and capacitor areas: `REF/data/netlist_inventory.json`, `REF/data/devices.csv` (**measured** by counting all levels of the netlist).*

### 9.2 Where the older circuit blocks went

The brief for this document lists blocks of the November design. They are not in the final circuit under these names.

Table: Old blocks and their successors
| Block in older reports | In the final circuit | Remark |
|---|---|---|
| P-wave predictor | Ring memory of ten capacitors in `fxcore` | Prediction was replaced by storage |
| EWMA (F1) | Capacitors `Xt6`, `Xte` in `fxcore` | No amplifier; weight 1/16 instead of 0.015 |
| RR timer | `Xt1`, `Xtr`, `Xth` in `fxcore` | New design |
| Source-follower level shifts | Two signal followers `Xf0`, `Xf1` and a replica `Xbr` | Same principle, own wells |
| Comparator bank for delays | Delay cells `Xd1`–`Xd4` | One inverter with a current-source load each, no bank |
| Analog delay timer | same delay cells | – |
| Differential pairs for F2, F3, F4, F7 | One floating capacitor per feature | Replaced on 24 December |
| Fixed 500 µs post-peak trigger, 300 ms hold | Real detector, 1.27 to 1.35 ms FIRE; the sequence ends at 120 ms | The 300 ms hold no longer exists |
| Validity gates | None as separate circuits; `busy` latch blocks a second start | – |
| Transimpedance amplifiers, clamp diodes | Self-biased inverting neurons with rectifying output | Chapter 16 |

### 9.3 Lead 1 amplifier `fe9`

![Lead 1 amplifier. Capacitors set the gain; four PFETs act as very large resistors and set the lower corner](../figures/ckt_fe9.png)

**What it is.** A capacitively coupled differential amplifier with a single output. It comes from the detector team. On 29 December its load transistors and its quick restore were changed (Section 11.5); topology and gain are the same.

**Why it is needed.** The ECG is about a millivolt on top of electrode voltages that can reach hundreds of millivolts and drift. The input capacitors block the constant part.

Table: Pins of `fe9`
| Pin | Meaning |
|---|---|
| `inp`, `inn` | Electrode pair |
| `ecg` | Output through the follower, rest level about 250 mV |
| `por` | Power-on reset: slow ramp, switches 1 to 1.5 s after power-up; short extra current then (Section 18.3) |
| `rs` | High while the amplifier resets itself |
| `vb`, `vdd`, `vss` | Bias line, 0.88 V, ground |

**Equation.** With input capacitor $C_{in}$, feedback capacitor $C_f$, stray capacitance $C_p$ and open-loop gain $A$:

$$ G=\frac{C_{in}/C_f}{1+\left(C_{in}/C_f+1+C_p/C_f\right)/A} $$

**Physical realisation.** The input pair XM1/XM2 is 60/10 µm in weak inversion. The current mirror load XM3/XM4 consists of low-threshold PFETs, 5/30 µm, three in series and five in parallel (150/3 µm standard PFETs until 28 December). The pseudo-resistors are two PFETs in series each, 0.42/10 µm, with gate and drain tied. They conduct less than a femtoampere near balance and behave like some teraohms. A slow loop watches the output (XLa to XGk). If it stays more than about 112 mV from its centre (105 to 121 mV over the corners), the switches XSp, XSn and XSo discharge the feedback capacitor. Without this loop a large artefact would block the amplifier for minutes.

**The follower.** XMF and XMG (200/0.5 µm) shift the output down by the gate-source voltage and drive the 24 pF load of the detector.

**Input and output.** 1 mV in gives about 113 mV out. Lead 1 output seen on transistors: 85 to 606 mV (`DET/`, section 6.3). Below about −1.4 mV input the output compresses because the follower runs out of voltage.

**Limits.** Gain depends on $A$ and on stray capacitance across $C_f$, which is only about 80 fF. In the first layout 44 fF of wiring reduced the gain from 112.7 to 99.4 (Section 28.4).

### 9.4 Lead 2 amplifier `fe2`

Same circuit with input capacitors of 120 × 120 µm, feedback of 7 × 7 µm, a smaller tail (14/4 µm) and no follower. The detector does not need lead 2.

**Gain.** With its real light load the amplifier has a gain of 97 at 5 Hz, 96 at 10 Hz, 92 at 20 Hz and 54 at 80 Hz (**measured** for this document, 0.2 mV sine, 0.7 pF load). The bandwidth is therefore about 50 Hz, less than lead 1's 178 Hz, because the tail current is smaller. A sharp R wave is amplified by only 64 to 90 (regression over the four complete-netlist runs). The circuit model represents this with a small-signal gain of 88 and a pole at 94 Hz, fitted to DS1 windows, 0.8 mV rms error. The training data contain the behaviour, so it causes no classification error.

**A bench trap.** `LAY/README.md` lists a gain of 64.6 for `fe2` at 10 Hz. That bench loads the output with 6 pF. In the system the 6 pF coupling capacitor leads to a floating high-impedance node, so the amplifier hardly sees it. The comparison schematic against layout (−2.8 %) remains valid; the absolute value does not describe the system.

### 9.5 High-pass and follower

![High-pass and follower of one lead. A current mirror amplifier that can deliver only a few picoamperes pulls the node back to its rest level](../figures/ckt_highpass.png)

**Why.** Electrode drift and the amplifier's slow recovery move the baseline by more than the P wave. The features compare voltages between beats, so a drift would look like a change of the beat. On held-out DS1 patients a corner of 1.4 Hz gave better accuracy than no high-pass.

**Circuit.** `Xh0` = 54.77 × 54.77 µm = 6 pF couples `ecg0` to node `h0`. (*A netlist comment still says 10 pF and 0.5 Hz; the devices are 6 pF and 1.4 Hz.*) A pair of 5/20 µm NFETs with 20/4 µm PFET mirror is connected as a unity-gain buffer to the level `vh`. Its tail is three 0.42/65 µm transistors in series.

**Current.** The mirror ratio gives $32\cdot 20/195 = 3.3$ pA (**theoretical**). The model fitted to transistor runs needs $0.652\text{ V/s}\cdot6.04\text{ pF}=3.9$ pA (**calculated**). The difference comes from the way short and stacked transistors scale and is one reason why all constants are fitted, not computed.

**Follower.** `Xf0` 50/0.5 µm in its own p-well, so that the body follows the source and the gain is 0.98 instead of about 0.72. The current sink is 1.7/4 µm. The common level `vcm` is made by an identical follower with a rest-level input. What changes both followers equally (temperature, corner, supply) cancels in the difference.

### 9.6 One capacitor per difference

![A feature is formed by moving the bottom plate of a floating capacitor from the old to the new value](../figures/ckt_diffcap.png)

This is the central circuit idea of the extractor.

1. *Rest:* the top plate is connected to `vcm`, the bottom plate to the **old** value $v_{old}$. Charge $Q=C(v_{cm}-v_{old})$.
2. *Trigger:* the switch of the top plate opens. $Q$ is trapped.
3. *A moment later* the bottom plate is connected to the **new** value. Because $Q$ cannot change,

$$ v_{top}=v_{cm}+\frac{C}{C+C_{par}}\left(v_{new}-v_{old}\right) $$

**Why the order matters.** If the bottom plate moved first, charge would flow back into `vcm` and the difference would be lost. The signals `idle` (top) and `bd` (bottom) come from one latch through a chain of inverters with 0.1 pF loads, so `bd` is always later. The opposite order applies when returning to rest.

**Accuracy.** Each feature is within 1.1 mV of the difference it should form at the typical corner, 1.5 mV in the slow and fast corners, and mismatch adds at most 0.4 mV, 1 sigma over 8 chips (**measured**, `FX/cmp_mc.py`).

### 9.7 Interval features and the running average

![RR timer, F1 and F2. The average is a 30 pF capacitor that receives one sixteenth of the difference at every beat](../figures/ckt_interval.png)

A PFET charges `Xtr` (61.5 pF) with one third of the unit current. At each beat the ramp voltage is shared with the hold capacitor `Xth` (8 pF), then the ramp is reset. F2 is the step of the hold node, taken by `Xt4`. F1 is the difference between hold node and average, taken by `Xt6`; when `Xt6` returns to the average node `em`, it carries part of the difference with it. This makes a running average without an amplifier.

**Worked example.** RR changes from 0.80 to 0.55 s. The ramp falls from $0.8\cdot178=142$ to 98 mV, a step of −44 mV. After charge sharing with 8 pF, F2 is about $-44\cdot60/68=-39$ mV. The average moves by $-39/16 = -2.4$ mV.

### 9.8 Amplitude features

![Hold capacitors and difference capacitors of one lead](../figures/ckt_lead_features.png)

Between beats `Xl02` (6 pF) follows the signal. At the trigger it holds R. F8 is this node itself. `Xl04` (1 pF) keeps the last beat's value. F3 is the difference on `Xl05` (1 pF). After the decision the pulse `upd` joins 6 pF and 1 pF, so the memory moves three quarters of the way to the new value: $m\leftarrow \tfrac34 s+\tfrac14 m$, including the charge returned by the difference capacitor. The same circuit on lead 2 makes F4.

The devices `Xen0`, `Xen1` were added after the first joint simulations: a 0.88 V switch conducts badly at 0.5 to 0.6 V, and the feature moved by 74 to 126 mV when the classifier woke up. The extra switches are driven by the classifier's 1.8 V enable.

### 9.9 Delay cells

![Delay cell and the chain of delays. Capacitor size sets the time](../figures/ckt_delay.png)

**Operation.** While the input is low, a transistor holds capacitor node `x` at 0 V. When the input rises, a PFET current source charges `x`. A single NFET (0.42/20) with a PFET current-source load decides: it switches when its gate reaches the voltage at which it carries the unit current, which is by definition the bias voltage `vb`. A Schmitt trigger cleans the edge.

$$ t=\frac{C\,v_b}{I} $$

This is a useful property: threshold and current follow the same reference, so much of the process variation cancels.

Table: Delay cells, hand calculation and simulation
| Cell | Capacitor | $C v_b/I$ with 32 pA, 297 mV | Transistor simulation | Difference |
|---|--:|--:|--:|--:|
| `Xd1`: FIRE → +14 ms | 1.436 pF | 13.3 ms | 14.3 ms | +7 % |
| `Xd2`: +14 → +60 ms | 4.785 pF | 44.4 ms | 45.8 ms | +3 % |
| `Xd3`: +60 → +120 ms | 6.317 pF | 58.6 ms | 60.0 ms | +2 % |
| Ring clock `Xc1`+`Xc2` | 2.32 pF | 21.5 ms | 23.7 ms | +10 % |

*The excess is largest for small capacitors: gate and wiring capacitance add to them, and the reset and the Schmitt trigger take a fixed time.*

**Tolerance.** All delays move together. A common error of ±10 % costs at most 0.3 points of accuracy; −20 % costs 1.0 (**modelled**, DS1, `RES/trig/tol_new2.txt`).

### 9.10 Ring memory

![Ring memory for the P wave. Ten capacitors are written in turn; two read lines point to fixed ages](../figures/ckt_ring.png)

**Why.** The P wave comes *before* the R peak. When the detector fires, it is over. The signal must be remembered.

**How.** A clock of 23.7 ms moves a token through ten flip-flops. The slot with the token follows the signal; the others hold. Ten slots cover 237 ms. The read line `la` always points to the slot six steps back, `lb` to the slot nine steps back. When the trigger comes, `busy` stops the clock, and F5 is formed as $v_{la}-v_{lb}$ with a 2 pF capacitor.

**Ages.** The trigger falls at a random moment within a clock period. The ages therefore vary by ±12 ms around 131 and 201 ms. This is part of the training data.

**Baseline averaging.** Reading a 4 pF slot through the 2 pF capacitor leaves one third of the previous charge on it. The baseline line is therefore a weighted mean of about the last three slots, which reduces noise.

**Self start.** A NOR gate inserts a new token only when slots 0 to 8 are empty. After at most ten clock periods exactly one token circulates.

**The correction of 28 December.** The switches of line `la` became low-threshold NFETs (`fswl`). At the slow corner the ordinary switches conducted so badly at 0.4 V (21 MΩ against 0.93 MΩ) that the P-wave node moved 120 mV when the classifier woke up; now it moves 1 mV (**measured**, `FX/t_lvt.py`). F5 itself stays the same within 0.5 mV in all three corners.

### 9.11 Reference and converter

![Current reference. A transistor in the linear region replaces the resistor](../figures/ckt_reference.png)

`iref9` follows the resistor-free reference of Oguey and Aebischer [12]. Two current mirrors in weak inversion with different sizes force a small voltage across a chain of long transistors in the linear region. The current is set by geometry and mobility, not by a resistor. Four trim legs at the PFET side switch the current in steps. The output feeds three unit diodes: 95.1 pA typical, about 32 pA per unit.

![Switched-capacitor converter, 1.8 V to 0.88 V](../figures/ckt_halver.png)

`halver` charges four 50 pF capacitors in series with the output and then connects them in parallel with it, about 1,000 times per second. An ideal halver gives 0.9 V. Under the front-end load it gives 879 mV at 74.7 % efficiency, with its own clock counted as loss (**measured**, `RES/conv_tt.txt`).

Table: Converter
| Corner | Input | Output | Efficiency |
|---|---|---|---|
| Typical, 37 °C | 1.80 V | 879 mV | 74.7 % at 10.9 nW |
| Slow, 37 °C | 1.71 V | 830 mV | 80 %, starts in 1.2 s |
| Slow, 20 °C | 1.71 V | 829 mV | 80 %, starts in 3 s |
| Slow, 37 °C | 1.62 V | 785 mV | 80 %, starts within 9 s |
| Fast, 45 °C | 1.98 V | 974 mV | 57 % |

One case, slow at 32 °C and 1.62 V, had not started after 2 s and was not run longer.

## Chapter 10. Transistor-level explanations

### 10.1 How a transistor behaves at a few picoamperes

Textbooks treat the MOSFET as a square-law device above its threshold voltage. **No transistor of the front end's signal path works there.** With gate-source voltages of 0.2 to 0.45 V and thresholds around 0.5 to 0.7 V, they work in weak inversion (subthreshold). The current then depends exponentially on the gate voltage:

$$ I_D=I_S\frac{W}{L}\,e^{(V_{GS}-V_{T})/(nU_T)}\left(1-e^{-V_{DS}/U_T}\right),\quad U_T=\frac{kT}{q}=26.7\ \text{mV at }37\ \text{°C} $$

Enz, Krummenacher and Vittoz give the model that covers weak to strong inversion [10]. Three consequences shape the design:

1. **Transconductance depends only on current:** $g_m=I_D/(nU_T)$. A pair at 32 pA has about 0.9 nS. Speed and noise are bought with current, not with size.
2. **Saturation needs only about 100 mV** ($4U_T$). Stacks of three transistors work from 0.88 V.
3. **Mismatch is an exponential of the threshold.** A threshold error of 5 mV changes a mirrored current by $5/35=14$ %. Mirrors must be large. The threshold error falls with area, $\sigma=A_{VT}/\sqrt{WL}$ (Pelgrom et al. [11]).

The ngspice simulation uses the complete BSIM4 models of the PDK: body effect, channel-length modulation, drain-induced barrier lowering, junction leakage, and gate capacitances that change with voltage. Hand equations are used here for understanding only.

### 10.2 Differential pair

**Conceptually** two transistors share one tail current. The one with the higher gate takes more of it. **Mathematically** in weak inversion

$$ I_1-I_2=I_T\tanh\left(\frac{V_1-V_2}{2nU_T}\right) $$

**Physically** the tail transistor sets $I_T$; the pair divides it; a PFET mirror turns the difference into an output current. The output voltage follows from the output resistances, $A\approx g_m(r_{oN}\|r_{oP})$. The fitted high-pass equation of Section 7.2 has exactly this tanh, with $2nU_T=74$ mV, or $n=1.39$ (**calculated**), a normal value for this process.

### 10.3 Current mirror

A diode-connected transistor converts current into a gate voltage; a second transistor with the same gate voltage repeats the current. The ratio should equal the ratio of W/L. At picoamperes and in this process it does so **only between identical units**:

Table: When W/L does not predict the current
| Case | W/L prediction | Simulation | Lesson |
|---|---|---|---|
| `fe2`, tail 14/4 against unit 0.42/20 | 5.3 nA for the tail alone | 2.89 nA for the whole amplifier (measured) | Narrow and wide transistors have different thresholds |
| High-pass tail, 3 × L 65 against L 20 | 3.3 pA | 3.9 pA (fitted) | Stacks of different length do not scale |
| Interval timer, first version with stacks | nominal | 13 % off | Redesigned with parallel devices of one length |

The delay cells and timers therefore use the same unit transistor in parallel.

### 10.4 Source follower

The NFET keeps its gate-source voltage nearly constant, so the source follows the gate. In weak inversion the output rises quickly (the transistor's current grows exponentially) but falls only as fast as its current sink allows. Here 1.7/4 µm draws a few hundred picoamperes and the fitted fall rate is 20 V/s with the hold capacitor, 33 V/s without. A 1 mV R wave that falls within 20 ms gives 5.6 V/s at the amplifier output (**calculated**); the follower copes with it, and the model of its slewing agrees with transistors within 1.5 mV rms.

### 10.5 Capacitive coupling

A voltage step on one plate appears on the other, divided by the capacitances: $\Delta v_{top}=\Delta v\,C/(C+C_{par})$. The extractor uses this on purpose for features and suffers from it at switching: gate-to-channel overlap injects a few femtocoulombs. On 1 pF, 1 fC is 1 mV. Countermeasures: dummy switches driven by the opposite phase (`ftsw`), and switching the sensitive plate first.

### 10.6 Charge leakage

A held value must survive 120 ms, and the memory of the last beat must survive seconds. Leakage of 1 fA on 1 pF changes the voltage by 1 mV per second (**theoretical**). Low-threshold transistors leak most at the fast, warm corner; the new switches of 28 December leak less than 60 fA there (**measured**, `FX/t_lvt.py`), at most 3.6 mV on a 4 pF slot after 240 ms (**calculated** upper limit). In three complete front-end windows (typical, slow, fast) the new switches changed F5 by 0.4 to 0.5 mV and every other feature by 0.1 mV or less (**measured**, `RES/cor_*_l.npz`).

### 10.7 Source, bulk and wells

A follower whose bulk is grounded has gain $1/n\approx0.72$, because the source voltage changes the threshold. Placing the transistor in its own p-well inside a deep n-well and tying the bulk to the source removes the effect. The signal followers do this. It costs area and a well junction that adds capacitance.

### 10.8 Theory against simulation

Table: Expected and simulated values
| Quantity | Theoretical expectation | Simulated result | Difference |
|---|--:|--:|--:|
| `fe9` ratio $C_{in}/C_f$ | 426 | – | – |
| `fe9` closed-loop gain, $A=180$ | 115.0 | 112.7 | −2 % |
| `fe9` gain with 44 fF more across $C_f$ (first layout, wires estimated) | 100.0 | 99.4 | −1 % |
| `fe2` closed-loop gain, low frequency | 88.2 (fitted constants) | 97 at 5 Hz | +10 %, the fit trades gain against bandwidth, see 9.4 |
| High-pass corner | 1.40 Hz | fit rms 0.06 to 0.36 mV | consistent |
| Timer slope $I/(3C_{tr})$ | 0.173 V/s | 0.178 V/s | +3 % |
| Delay to +120 ms | 116.3 ms | 120.1 ms | +3 % |
| F1 average weight $2C_d/(C_e+2C_d)$ | 0.0625 | model within 1.1 mV per beat | consistent |
| kT/C noise on 1 pF | 65 µV | not simulated | – |
| Converter output, no load | 900 mV | 879 mV at 10.9 nW | −2.3 % |

*Source: `REF/tools/theory_checks.py`, `REF/data/theory_checks.txt`; simulated values from `LAY/README.md`, `FX/sc.py`, `RES/conv_tt.txt`.*

**The first row needs a comment.** A gain of 426 would be expected from the capacitors alone. The amplifier reaches 113 because its open-loop gain is only 180. The gain is thus set as much by the transistor's output resistance as by the capacitors. This is unusual and explains why gain differs between chips more than capacitor matching would suggest.

## Chapter 11. R-peak detection and timing

### 11.1 Principle

![Blocks of the R-peak detector](../figures/detector_block.png)

The detector answers two different questions with two different circuits. *Is there a beat?* is decided by energy: a 4.8 Hz high-pass, a rectifier and a threshold that follows recent beats. *Where is its peak?* is decided by slope: at a peak the slope changes sign.

1. **Threshold.** The rectified signal `e` charges a peak-hold capacitor (30 pF) with at most 4 V/s. The threshold `vth` moves towards the average of this peak and the rest level. When `e` exceeds `vth`, the ARM latch is set.
2. **Peak.** `XC6` (4 pF) and a transistor used as resistor form a differentiator. A comparator, whose offset is removed by an auto-zero capacitor between beats, gives the sign of the slope. The next sign change after arming fires.
3. **Second look.** For 45 ms (`WIN`) a deflection that is 16 mV larger than the first re-arms the latch, and FIRE comes again.
4. **Refractory time.** For about 210 to 220 ms (`REFR`) no new beat can start, which hides the T wave.
5. **Timeout.** If no sign change comes within 80 ms, FIRE comes anyway.

![Transistor simulation of the detector inside the complete netlist, record 228](../figures/wave_detector.png)

### 11.2 Time line of one beat

![Sampling sequence. Times are counted from the rising edge of FIRE](../figures/sampling_timing.png)

![Control signals of the extractor in the complete netlist](../figures/wave_timing.png)

Table: Times relative to the electrode R peak and to FIRE, typical corner
| Event | After FIRE | After the peak | Label |
|---|--:|--:|---|
| P-wave slot, mean age | −131 ms | −128 ms | Measured |
| Baseline slot, mean age | −201 ms | −198 ms | Measured |
| FIRE | 0 | about 3 ms | Measured |
| F1, F2, F3, F4, F5, F8 formed | < 2 ms | | Measured |
| First sample of F7 | 14.3 ms | 17 ms | Measured |
| Second sample of F7 | 60 ms | 63 ms | Measured |
| F6 | 120 ms | 123 ms | Measured |
| `go` | 122.3 to 122.8 ms with the real reference | 125 ms | Measured, 4 runs |
| Answer | + 2.55 µs | | Measured |

Over all DS2 beats the answer comes 125.1 ms after the annotated R (median), with 98 % between 81 and 130 ms (**modelled**). Values far below 125 ms belong to beats whose first FIRE came before the annotated peak.

### 11.3 How good is the trigger?

Table: Detector performance
| Test | Beats | Result | Label |
|---|--:|---|---|
| All 44 records, detector team's model | about 100,600 | Se 99.59 %, PPV 99.52 % | Modelled |
| DS2 only, same model | 49,712 | Se 99.71 %, PPV 99.75 % | Modelled |
| Last FIRE within 1 ms of the peak | 163 | 91.4 %; median 0.13 ms, 95 % below 1.60 ms (constant delay removed) | Measured, transistors |
| First FIRE within 1 ms, clean / with 11 µV noise | about 100,000 | 92.1 / 85.0 % | Modelled |
| In this project's run, DS2 | 49,579 | 147 missed (0.30 %), 126 false (0.25 %) | Modelled |
| Transistor front end, one window per DS2 record | 23 beats | one trigger per beat, none false; 0.3 ms median from the model | Measured |

**The 1 ms goal is not fully met.** 4.7 % of all beats have two FIREs because the QRS has two peaks. The extractor uses the first one. On records 111 and 118 this happens in about 70 % of the beats. Section 23.6 explains the effect.

**The user's goal of 0.5 % timing error.** For the interval, 1 ms jitter on 0.8 s is 0.13 %. For the delays, corners change them by up to 19 % without trim. The effect on accuracy is small because the sample times lie on a flat optimum.

### 11.4 RR estimation, hold and trigger intervals

The timer counts from trigger to trigger. A missed beat doubles an interval; a false trigger splits it. The sequence blocks new triggers for 122 ms. In DS2 the shortest gap between two starts is 101 ms in the model, so a second beat can come before the last sequence ends; this affects single beats and is counted as the model computes it.

The old design held its values for 300 ms and lost beats that followed each other closely. This hold no longer exists.

### 11.5 The detector of the final netlist (v10, 29 December)

**The problem.** In the slow corner at 830 mV the detector v9 fired 37 to 77 ms late on record 111 and would have lost 4 to 7 % of all beats.

**The cause.** Every amplifier of v9 has standard PFET mirror loads. In the slow corner such a transistor needs about 575 mV between gate and source even at 15 pA. From an 830 mV supply only 66 mV are left for the input pair, and the comparator stops working when a small beat arrives. No trim can repair this: it is a lack of voltage, not a wrong current.

Table: Changes from v9 to v10 (`DET10/build10.py`)
| Part | v9 | v10 | Why |
|---|---|---|---|
| Loads of all detector amplifiers | Standard PFET | Low-threshold PFET, long, narrow, several in series | Needs less voltage; the length keeps gain and matching |
| Tails of three fast amplifiers | – | Twice the current | The larger loads would slow the path |
| Threshold follower | 6.93 µm fingers | 13 fingers of 6 µm | Threshold floor of 17 to 19 mV in every corner |
| Main loads of both ECG amplifiers | 150/3 µm standard | 5/30 µm low-threshold, three in series, five parallel | Same open-loop gain in the typical corner (about 180), 176 instead of 95 in the slow one |
| Quick restore after an electrode step | Upper half never triggers in the slow corner | Mirror image of the lower half and one inverter | Fault of v9, found on 29 December |
| Small sampling switches of the extractor | Standard PFET 0.42/0.5 | Low-threshold PFET 0.42/1 | Conduct at 830 mV |

Table: FIRE against the annotated R peak, ms, first FIRE of each beat, transistor level with real ECG (**measured**)
| Record at time, s | v9 typical | v10 typical | v9 slow | v10 slow, 830 mV |
|---|---|---|---|---|
| 111 at 1174 | −0.5, −0.5 | −1.8, −0.6 | **76.6, 37.0** | **−2.1, −1.1** |
| 106 at 600 | | −1.2, −0.8 | | −1.8, −1.7 |
| 108 at 700 | −1.0 | −1.0 | | −1.8 |
| 114 at 500 | miss, −8.0 | miss, −8.1 | | 49.2, −7.7 |
| 118 at 901 | | −1.0, −1.1 | | −1.5, −1.5 |
| 119 at 500 | | −1.2, −1.1 | | −1.5, −1.6 |
| 201 at 1571 | | | | −4.3, −0.9 |
| 203 at 600 | | 0.1, 0.3, −1.0, −4.8 | | 0.6, 0.3, −1.5, −6.0 |
| 207 at 900 | | 0.2, 0.1 | | 1.2, 0.8 |
| 208 at 1070 | −0.5, −2.0 | −0.8, −2.8 | | −1.0, −4.9 |
| 215 at 700 | | −0.8, −1.0, −0.9, −1.0 | | −1.1, −1.1, −1.0, −1.2 |
| 223 at 800 | | | | −1.2, −1.2, −1.2 |

- **Slow corner: all 28 beats of 12 records found, 25 of them within 5 ms, no false FIRE.** The three others are the two very small beats of record 114 (49 ms late, 8 ms early) and one broad beat of 203 (6 ms early).
- Fast corner (974 mV): records 108 and 208, −1.3 to 0.9 ms. Cross corners: record 108, −1.6 and −0.8 ms. Slow at 810 mV: record 208, −1.0 and −5.3 ms.
- The first beat of 114 is missed in the typical corner by both versions. It is a small beat, not a corner effect.
- Record 203 contains steps that start the quick restore. With the old restore circuit the typical run had one false FIRE; with the corrected one it has none.
- These are twelve chosen DS1 records, not a statistic. The statistic comes from the behavioural model with mismatch:

Table: Yield of the detector, 100 simulated chips after trim (**modelled**)
| | v10 |
|---|--:|
| Sensitivity, mean / worst chip | 99.55 / 99.25 % |
| Precision, mean / worst chip | 99.47 / 98.72 % |
| Chips with sensitivity ≥ 99.4 % and precision ≥ 99 % | 84 of 100 |
| Beats within 1 ms of the peak, mean / worst chip | 94.2 / 88.4 % |

Table: Output level that starts the quick restore, distance from rest, up / down (**measured**)
| | Typical | Slow | Fast |
|---|--:|--:|--:|
| v9 | 157.6 / −115.6 mV | **never** / −123.5 mV | 108.7 / −108.7 mV |
| v10 | 111.6 / −113.9 mV | 117.9 / −120.6 mV | 105.3 / −107.2 mV |

**Cost.** Amplifier and detector together take 7.7 to 7.8 nW typical (v9: 7.2), 7.8 to 7.9 nW slow and 11.8 to 12.1 nW fast. Low-threshold PFETs mismatch about 1.5 times more for the same area; the yield above includes this.

**Left open.** 16 of 100 simulated chips miss one of the two limits. The trim code is set by hand in every corner. *Source: `DET10/README.md`, `DET10/log/`, `DET10/results/yield_v10.txt`, `DET10/results/restore_window.txt`.*
