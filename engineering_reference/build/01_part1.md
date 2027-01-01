# Part I. System overview and design motivation

## Chapter 1. Project overview

### 1.1 The problem

An electrocardiogram (ECG) is the voltage that the beating heart produces on the skin. It is one to a few millivolts high and its useful content lies below about 150 Hz. Each heartbeat shows a small P wave (the atria contract), a sharp QRS complex (the ventricles contract; its highest point is the **R peak**) and a T wave (the ventricles recover).

An **arrhythmia** is a disturbed rhythm. Some abnormal beats start in the wrong place, for example in the ventricle, and look wide and tall. Others start early in the atria and look almost normal, only too soon. Such beats can be rare, so they are easily missed in a ten-second recording at a clinic. Recording for days finds more of them, which is why long-term recorders exist. Automatic classification of every beat turns such a recording into something a physician can read. Luz et al. review the field [6].

### 1.2 Why power matters

A device that watches the heart all the time has to live on a small battery or on harvested energy. The heart beats about 100,000 times a day. If one beat costs 20 nJ, a day costs 2 mJ; a small 3 V, 1 mAh cell holds about 11 J (**calculated**). At this level the battery's own leakage and the radio dominate, not the classifier. That is the attraction of nanowatt monitoring: the classifier can run all the time and wake a radio only when something happens.

A conventional digital chain amplifies the ECG, converts it to numbers several hundred times per second, stores the numbers, moves them to an arithmetic unit and computes. Each step costs energy whether or not a beat occurs. Published chips that classify arrhythmia digitally or with mixed signals report hundreds of nanowatts to tens of microwatts (Chapter 25).

### 1.3 Two ideas

**Compute the features in the analog domain.** A beat classifier does not need the whole waveform. It needs a few quantities: how early the beat came, how tall it is, how it changed. A capacitor can hold such a quantity, and moving charge between capacitors can subtract two of them. No analog-to-digital converter is needed, and nothing has to run at the sampling rate.

**Compute the neural network where its weights are stored.** The largest cost of a digital neural network is usually moving weights from memory to the multiplier. In a resistive crossbar the weight *is* the conductance of a memory cell. Applying a voltage to it produces a current equal to the product (Ohm's law), and currents on a shared wire add up (Kirchhoff's law). Resistive memory (ReRAM) keeps its state without power, so the network can be switched off between beats.

### 1.4 Objective

Table: Goals and what was reached
| Goal | Source | Result | Reached? |
|---|---|---|---|
| Only analog SKY130 circuits in the signal path | project owner | Yes, with two clocks for sequencing (1.6) and a behavioural ReRAM equation | Yes, with these two remarks |
| 94 to 95 % on DS2 with the analog circuit | project owner | 95.14 % nominal; ten chips 94.48 % on average (modelled) | Yes for the nominal chip and the mean chip; single chips go down to 93.70 %, in the fast corner to 90.39 % |
| Whole system 20 to 30 nJ per beat | project owner | 19.5 nJ mean; 2.1 % of beats exceed 30 nJ. Slow corner about 16, **fast corner about 38 to 39 nJ** (with drawn wiring about 20 typical and 41 to 42 fast) | Typical and slow: yes. Fast: no |
| Classifier below 10 nJ per beat | project owner | 7.0 nJ typical, **13.1 nJ mean in the fast corner** (accepted by the owner on 30 December together with the total in that corner, then estimated as 37 to 40 nJ, now 38 to 42 nJ) | Typical only |
| Inputs only 1.8 V and the ECG | project owner | Yes; one 20 nF capacitor off chip; trim pins set by hand | Yes, with these two remarks |
| V recall 90 % | early goal, later relaxed to 80 % | 86.8 % | Relaxed goal reached |

### 1.5 Intended environment

Body-worn, 37 °C, two leads, electrodes with up to 11 µV rms noise in the band. The circuit was tested with recorded ECG, never with a person. **It is a research design and not a medical device.** Motion, electrode contact loss, defibrillation pulses and pacemakers were not studied; the four paced records were left out of the data.

### 1.6 What "analog" means here

- **Values are analog.** Every feature is a voltage on a capacitor. Every weight is a conductance. Every sum is a current. No value is converted to a number anywhere.
- **Control is on/off.** Switches need gate signals that are high or low. Latches, inverters and delay cells make them, as in any switched-capacitor circuit.
- **Two free-running clocks exist.** The converter's clock runs at about 1 kHz. The P-wave memory's clock runs at about 42 Hz (23.7 ms). Neither carries data. The old statement "no clock" is wrong for this design.
- **The answer is digital:** one of five lines goes to 1.8 V.
- **The ReRAM is an equation.** The PDK provides a behavioural model, not a set of transistors. The access transistors are real SKY130 device models.

A correct one-line description is therefore: *a clock-sequenced, fully analog signal path in SKY130 transistor models, with ReRAM cells represented by the PDK's behavioural equation.*

## Chapter 2. Complete system architecture

### 2.1 Block diagram

![The complete system as built in the netlist. Blue: analog front end. Orange: trigger. Green: classifier. Grey: supply and bias](../figures/system_block.png)

Table: Instances of the top level (`NET:3232`)
| Instance | Subcircuit | Task | Supply |
|---|---|---|---|
| `Xconv` | `halver` | Makes 0.88 V from 1.8 V | 1.8 V |
| `Xref`, `Xd0`–`Xd2` | `iref9`, three unit diodes | Reference current and bias line `vb` | 0.88 V |
| `Xfe1` | `fe9` | Lead 1 amplifier | 0.88 V |
| `Xfe2` | `fe2` | Lead 2 amplifier | 0.88 V |
| `Xdb` | `bias9` | Extra bias levels for the detector | 0.88 V |
| `Xdet` | `rpeak_detector_v10` | Finds the R peak | 0.88 V |
| `Xfx` | `fxcore` | Eight features and all sequencing before `go` | 0.88 V |
| `Xcls` | `classifier` | Input stage, crossbars, decision, sequencer | 1.8 V (switched), 0.88 V for the `go` input |

### 2.2 Every connection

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

*Sources: `FX/log10/anamono_v12.txt` for timing and supply, `DET/RPEAK_DETECTOR_HANDOFF.md` section 6.3 for amplifier levels, Table of features in Chapter 8 for ranges.*

**The most delicate connection is the feature interface.** A feature is a few femtocoulombs on a floating plate. Whatever touches it changes it. This decides the input stage of the classifier (Section 16.1) and caused two of the more serious problems of the project (Sections 23.10 and 23.13).

### 2.3 Signal flow for one beat

1. Both amplifiers follow the ECG all the time. The extractor removes slow drift with a 1.4 Hz high-pass.
2. A ring of ten capacitors stores the last quarter second of lead 1.
3. The R peak arrives. The detector fires about 3 ms later.
4. At that moment six quantities are frozen: the time since the last beat, R amplitudes of both leads, and the stored P wave. F1, F2, F3, F4, F5 and F8 exist within microseconds to 2 ms.
5. Delay cells wait. At +14 and +60 ms two samples form F7; at +120 ms F6 is frozen.
6. `go` rises. The classifier switches itself on, computes for about 2.5 µs, stores the answer and switches itself off.
7. The extractor stores the new values as "last beat" for the next one and returns to following the ECG.

### 2.4 Why it is fast and slow at the same time

The front end works for 120 ms with 11.4 nW. The classifier works for 2.7 µs with about 2.6 mW. Both cost a similar energy: 15.53 nW × 0.8 s ≈ 12.4 nJ against 7.1 nJ (**calculated**). Running the classifier for a microsecond is the reason a 64-neuron network fits the energy goal at all: held on permanently it would use a hundred thousand times more power than the rest.

## Chapter 3. Design philosophy and trade-offs

### 3.1 Principles that shaped the final design

1. **Train on what the circuit does, not on what it should do.** Features do not have to match a formula. They have to be repeatable. The network learns from the circuit's own version of each feature.
2. **Use capacitor ratios instead of amplifiers.** A subtraction on one capacitor needs no static current, has no offset from transistor pairs and stays linear.
3. **Let common errors cancel.** The reference level goes through a copy of the follower that carries the signal.
4. **Switch everything off that is not needed.** Only the front end is always on.
5. **Trust no single simulation type.** A model for statistics, transistors for truth, both compared.

### 3.2 Alternatives and why they were not used

Table: Architectural alternatives
| Question | Chosen | Alternative | Reason | Evidence |
|---|---|---|---|---|
| Analog or digital features | Analog, event driven | ADC and digital logic | No sampling-rate power; the project's aim. **No digital version was built here, so no measured saving is claimed** | Literature values only, Chapter 25 |
| How to subtract | One capacitor per feature | Differential pairs, one per feature (November design) | Pairs bend, need static current and pick up offsets | Seven of eight circuits replaced on 24 December |
| Continuous OTA-C filters for features | Only for the high-pass and the detector | OTA-C chain for each feature (old paper draft) | More static current, corner-dependent time constants | Old draft circuits were not carried over |
| Signal before R | Ring memory of ten capacitors | Predict the next beat (November design) | Prediction fails exactly when the rhythm changes, which is when the feature matters | Section 23.7 |
| Trigger | Real detector, first FIRE | Last FIRE; ideal trigger | First and last score the same (91.71 / 91.91 % at old times); no restart logic needed | `RES/trig/` |
| Network | Multilayer perceptron, 64 hidden units | 32 or 128 hidden units; spiking network | 32: about equal, 128: +0.3 points at twice the cells (scores seen on DS2, Section 6.5) | `mlp_sweep_results.json` |
| Second layer | One positive array | Differential array | No clear gain for twice the cells: chip means 92.62 / 92.54 % against 93.09 / 92.20 % (two partitions) | `CL/exp_diff.py` |
| Class weighting | None | Weighted loss, SMOTE, focal loss | Raises S and F recall and lowers accuracy by 0.5 to 0.8 points; owner preferred accuracy | `CL/results/cp_*.txt` |
| 0.9 V supply | Switched-capacitor halver | Linear regulator | The regulator loses 20 nJ per beat and drew 5.5 nA at rest | `CL/README.md` |
| Weight storage | Continuous conductance, 1 to 40 µS | 4-bit levels (old draft) | Programming spread is modelled as noise instead | Chapter 17 |

### 3.3 The main trade-offs

**Energy against precision.** The front end works with currents of 2 to 100 pA per branch. The reference costs 0.6 nA. At these currents transistor noise and mismatch are large compared with a logic design, and every time constant follows the bias current. The design accepts this and moves the burden to training: chip errors are part of the training loop.

**Complexity against accuracy.** With 8 features the software search reached 95.70 %, with 12 features 96.06 % (Section 8.4). Each further feature costs a circuit and 128 more cells for less than 0.1 points.

**Fixed function against adaptability.** The weights can be reprogrammed because the cells are ReRAM. The features, the sample times and the class list are fixed in the layout. There is no adaptation to a patient; the running average in F1 is the only thing that follows the wearer.

**Size against wiring.** The picoampere currents need large capacitors (about 0.43 mm² of MIM capacitor in total) and long transistors. The first layout showed that long wires cost 10 to 19 % of the smallest signals (Section 28.4).
