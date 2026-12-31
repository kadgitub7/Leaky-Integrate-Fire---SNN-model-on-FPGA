# Part II. Dataset, preprocessing and machine learning

## Chapter 4. MIT-BIH Arrhythmia Database

### 4.1 What it is

The MIT-BIH Arrhythmia Database was recorded at Boston's Beth Israel Hospital and published by MIT; Moody and Mark describe its history and use [1]. It is distributed through PhysioNet [2]. It holds 48 half-hour excerpts of two-lead ambulatory ECG. Two or more cardiologists annotated each beat. Moody and Mark state 47 subjects; records 201 and 202 come from the same person.

Table: Properties, read from the local files
| Property | Value | How obtained |
|---|---|---|
| Records | 48 | counted |
| Length | 650,000 samples = 30.09 min each | record headers |
| Sampling rate | 360 Hz | headers |
| Resolution | 11 bit, 200 counts per mV | headers |
| Leads | 2 per record | headers |
| First lead | MLII in 45 records, V5 in 3 (102, 104, 114) | headers |
| Second lead | mostly V1; V5 in 100 and 123, V2 in 103 and 117, V4 in 124 | headers (44 used records) |
| Annotations | `.atr` files: sample number and one symbol per event | files |

*Source: `REF/tools/dataset_facts.py`, `REF/data/dataset_facts.json` (**measured**).*

### 4.2 How a record is stored and read

A record consists of a header (`.hea`), a signal file (`.dat`, two interleaved channels) and an annotation file (`.atr`). The Python package `wfdb` reads them. `rdrecord` returns the signal in millivolts:

$$ x[\text{mV}] = \frac{\text{code}-\text{offset}}{\text{gain}},\quad \text{gain}=200\ \text{counts/mV} $$

One count is 5 µV. The quantisation noise of the recording itself is therefore 5/√12 = 1.4 µV rms (**calculated**), small against the 11 µV rms noise that is added on purpose.

### 4.3 Strengths and weaknesses for this project

Table: What the database can and cannot show
| Strength | Weakness |
|---|---|
| The standard for beat classification; results can be compared | Only 47 people; one patient can move the result by points |
| Beat-by-beat expert labels | Labels mark the beat, not exactly its peak: they lie up to 12 ms from it |
| Two leads, long excerpts | Recorded in the 1970s with other electrodes and filters than a modern patch |
| Contains many rare arrhythmias | Extremely unbalanced; 1,382 of the 1,837 S beats of DS2 come from one record |
| Fixed inter-patient split in the literature | The same split has been used for two decades, so designs are tuned to it |

**Annotation timing.** The detector team compared labels with the real waveform. A perfect peak finder would lie within one sample of the label on only 84 % of beats. Labels must therefore not be used to judge a trigger to the millisecond (`DET/RPEAK_DETECTOR_HANDOFF.md`, section 2).

**Variability.** Heart rate, amplitude and shape differ more between patients than between classes. R amplitudes at the electrode span from about 0.3 to more than 3 mV. Record 232 pauses for up to several seconds. Record 207 contains ventricular flutter in which no beats are labelled, and a gap of 99 s.

## Chapter 5. Filtering and AAMI classes

### 5.1 The pipeline

![From database file to training data. Grey: data handling. Blue: signal path model. Orange: trigger. Green: features and classifier](../figures/preprocessing_flow.png)

1. **Records.** Four paced records (102, 104, 107, 217) are left out, as the AAMI recommendation asks and as de Chazal et al. did [3]. 44 remain.
2. **Leads.** The channel named MLII becomes lead 1. In record 114 the order is reversed, so the channels are swapped. Records 102 and 104 have no MLII as first channel but are not used.
3. **Beats.** Only symbols in the table below count as beats. Rhythm changes, noise marks and other events are ignored.
4. **Edges.** Beats too close to the start or end of a record are skipped, because their waveform is cut off.
5. **Upsampling.** The 360 Hz signal is interpolated with a cubic spline to 1440 Hz. The circuit works in continuous time; its samples fall between database samples.
6. **Noise.** Gaussian noise of 11 µV rms is added to lead 1 and 15.4 µV rms to lead 2. This is the highest amplifier input noise the detector team simulated.
7. **Triggers.** The detector model delivers FIRE times. Triggers of the first 3 s are ignored because the detector starts up.
8. **Matching.** Each trigger is paired with the nearest annotated beat within 150 ms; each beat can be used once. A trigger without a beat is a *false trigger*. A beat without a trigger is a *missed beat*.
9. **No signal is discarded for bad quality.** Artefacts stay in.

The first and last trigger of a record are dropped because F1 and F2 need a previous interval.

### 5.2 Mapping of symbols to classes

Table: MIT-BIH symbols and AAMI classes, with counts in the two sets
| Symbol | Meaning | Class | DS1 | DS2 |
|---|---|---|--:|--:|
| N | Normal beat | N | 38,102 | 36,444 |
| L | Left bundle branch block beat | N | 3,949 | 4,126 |
| R | Right bundle branch block beat | N | 3,783 | 3,476 |
| e | Atrial escape beat | N | 16 | 0 |
| j | Nodal (junctional) escape beat | N | 16 | 213 |
| A | Atrial premature beat | S | 810 | 1,736 |
| a | Aberrated atrial premature beat | S | 100 | 50 |
| J | Nodal premature beat | S | 32 | 51 |
| S | Supraventricular premature beat | S | 2 | 0 |
| V | Premature ventricular contraction | V | 3,683 | 3,220 |
| E | Ventricular escape beat | V | 105 | 1 |
| F | Fusion of ventricular and normal beat | F | 415 | 388 |
| Q | Unclassifiable beat | Q | 8 | 7 |
| **Sum** | | | **51,021** | **49,712** |

*Source: `REF/data/dataset_facts.json`. Mapping: `aami_map` in `experiments/Complete_imp/validation/generate_circuit_feature_cache.py`. Paced beats (`/`, `f`) occur only in the excluded records and would belong to Q.*

![Beats per class. The horizontal axis is logarithmic; on a linear axis only N would be visible](../figures/class_distribution.png)

**Class Q** has 8 training beats. The network cannot learn it and never answers it on DS2. It stays in the netlist as a fifth output and in the scores as 7 beats that are always wrong.

### 5.3 Which beats are scored

Table: From annotated beats to scored beats, DS2
| Step | Beats |
|---|--:|
| Annotated in the 22 records | 49,712 |
| In the first 3 s (start-up of the detector) | −81 |
| First or last of a record, no interval available | −52 (difference) |
| **Scored** | **49,579** |
| of these with a trigger | 49,432 |
| without a trigger, counted as wrong | 147 |
| Triggers without a beat, reported but not scored | 126 |

DS1 provides 50,975 triggers, 50,618 of them with a beat: 45,575 N, 890 S, 3,741 V, 408 F and 4 Q. These are the training data.

## Chapter 6. Inter-patient evaluation and leakage audit

### 6.1 Why the split matters

Beats of one person look alike. If beats of the same person are in the training and the test set, the classifier can recognise the *person* and score 98 to 99 %. Such a result says little about the next patient. De Chazal et al. therefore divided the 44 records into two halves with different patients [3]. This division is called **DS1** (training) and **DS2** (test) and is used here unchanged.

Table: Record lists
| Set | Records |
|---|---|
| DS1, training | 101 106 108 109 112 114 115 116 118 119 122 124 201 203 205 207 208 209 215 220 223 230 |
| DS2, test | 100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234 |

![Composition of every record. N in grey; the text gives the number of S, V and F beats. DS2's S beats sit almost entirely in record 232](../figures/record_distribution.png)

**Patient overlap.** No record is in both sets. But records 201 (DS1) and 202 (DS2) are the same person. This belongs to the standard split. Without record 202 the accuracy is 95.04 % instead of 95.14 %, so the overlap does not carry the result.

### 6.2 What is fitted on what

Table: Parameters and the data they were fitted on (final version)
| Parameter | Data | Frozen before DS2? | Source |
|---|---|---|---|
| Network weights | DS1 | yes | `FX/train.py`; `RES/train_audit.txt` proves that no DS2 file was opened |
| Input centres and ranges | DS1 percentiles | yes | `RES/iface.npz` |
| Amplifier model | transistor runs on 15 DS1 windows | yes | `FX/fitamp2.py` |
| Follower model | transistor runs on DS1 windows | yes | `FX/fitfol.py` |
| Detector-to-chip delay 2.24 ms | 20 FIRE edges in DS1 windows | yes | `FX/t_chip.py` |
| Sample times 60 and 120 ms | held-out DS1 patients, 4 folds | yes | `FX/exp3.py`, `RES/trig/` |
| Energy model of the classifier | 48 DS1 beats | yes | `FX/efit.py` |
| Detector design rules | DS1, with one exception below | yes | `DET/` |

### 6.3 Known uses of DS2 information

This is the honest list. Each item is a possible optimistic bias.

Table: DS2 leakage audit
| Item | What happened | Effect | Corrected? |
|---|---|---|---|
| Feature selection | The greedy search of November trained on DS1 and ranked every candidate by its accuracy **on DS2** (`frontend_optimization.py`, around lines 773 to 805) | The choice of these eight features may favour DS2 | **No.** The feature set was kept |
| Network size | The sweep over 32, 64, 96 and 128 hidden units compared accuracies on DS2 | Small: 64 was kept for size, and 128 scored higher | **No** |
| Early spiking network | Notes state that checkpoints were chosen because "DS1 validation does not predict DS2" | None on the final network, which was trained anew | Superseded |
| Seed choice | November results quoted the best of several seeds | Optimistic by about half a point | Yes: one fixed seed, 42 |
| Diagnosis on DS2 | On 23 December DS2 was used to find why the first ReRAM classifier scored 92.53 %; input scaling was then changed | Some of the gain was found by looking at DS2 | Rule set afterwards: decisions only on DS1 folds |
| Model constants | Two constants of the circuit model had been fitted to DS2 **waveforms** (no labels) | 95.26 → 95.17 % after refitting on DS1 | Yes, 26 December. The lower number is reported |
| Detector rule | One design rule (attack rate) was prompted by record 113 | Without record 113: 94.99 % | Disclosed |
| Repeated scoring | DS2 was scored five times by successive final designs | Small; no choice was made between them by score | Disclosed |

**Conclusion.** Training, calibration, sample times and thresholds of the final system use DS1 only. Feature selection and network size do not meet the strict standard. A paper must say so. The clean remedy is a test on data nobody has looked at, as Llamedo and Martínez did for generalisation [5]. It was done on 30 December with the St. Petersburg INCART database: rules written first, frozen design, one score, 93.02 % (Section 22.13).

### 6.4 Development data

Design choices after 24 December were made on DS1 alone: its 22 patients were divided into four folds, and four such partitions were averaged. Scores on held-out DS1 patients are lower than on DS2 (93.25 against 95.17 %), because DS1 contains harder patients and each fold trains on fewer. **These development scores are not test results** and are quoted only to compare options.

### 6.5 Why class imbalance was left as it is

90 % of the training beats are N. With plain cross entropy a network prefers N when in doubt. Three remedies were tried in the project's history: weighted loss, oversampling (SMOTE) and focal loss. In the final design none is used. Weighting with exponent 0.2 raised S recall on held-out DS1 patients from 8 to between 13 and 16 % and cost 0.5 to 0.8 points of accuracy (`CL/results/cp_*.txt`). The project owner set accuracy as the goal. This is a *choice*, and Section 21.5 discusses its price.

## Chapter 7. Training and preprocessing pipeline

### 7.1 Overview

The model used for training is a chain of small physical models. Each is fitted to transistor simulations and imitates one block. The chain is called the **circuit model** in this document (in the code: "twin").

Table: The circuit model
| Block | Model | Fit against transistors | Code |
|---|---|---|---|
| Amplifier | Charge balance at both OTA inputs, measured OTA curve, pseudo-resistor current, one pole, saturation recovery | 0.4 mV rms (lead 1), 0.8 mV (lead 2) | `FX/amp.py` |
| Detector | Detector team's model with their fitted delays | FIRE within 0.3 ms median, −0.6 to +2.1 ms | `DET/model9.py`, `FX/ftwin.py` |
| High-pass | Slew-limited first-order | 0.06 to 0.36 mV rms | `hp3` in `FX/sc.py` |
| Follower | Exponential device against constant current | 1.5 mV (lead 1), 0.4 mV (lead 2) | `fol2` in `FX/sc.py` |
| Capacitors | Exact charge balance | within 1.1 mV of the netlist | `feats` in `FX/sc.py` |
| Wake-up shift | Measured gain and offset per channel | table below | `FX/train.py` |
| Classifier | sinh cells, access resistance, offsets | same class in 176 of 176 ordinary beats | `CL/net.py` |

### 7.2 Signal path equations

**High-pass.** A 6 pF capacitor couples the amplifier output into a unity-gain amplifier that can deliver at most a few picoamperes:

$$ \frac{dh}{dt} = g\,\frac{dv_{ecg}}{dt} - s\,\tanh\left(\frac{h}{u}\right),\quad g=0.9894,\ s=0.652\ \text{V/s},\ u=74.2\ \text{mV} $$

For small signals this is an ordinary high-pass with the corner

$$ f_c=\frac{s}{2\pi u}=\frac{0.652}{2\pi\cdot 0.0742}=1.40\ \text{Hz} $$

For large signals the correction is limited to 0.652 V/s. A QRS of 40 ms can therefore shift the baseline by at most 26 mV. This is the reason for the slew limit: a linear 1.4 Hz filter would leave a deep undershoot after every tall beat.

**Follower.** An NFET pulls the output up exponentially, a constant current pulls it down:

$$ C\frac{de}{dt} = I_0\left(e^{(h-e)/v_t}-1\right) $$

**Samples.** Each sample is the interpolated value of the follower at FIRE plus the delay of its switch.

**Interval.** The timer ramps with $k=0.178$ V/s, so one second is 178 mV.

### 7.3 Charge-sharing recursions

All interval and amplitude features follow from conservation of charge. With the ramp voltage $v_i$ at beat $i$, the hold capacitor $C_h$ = 8 pF, the ramp capacitor $C_r$ ≈ 60 pF, the unit difference capacitor $C_d$ = 1 pF (F1 uses 2 pF) and the average capacitor $C_e$ = 30 pF:

$$ v_{new}=\frac{C_r v_i+C_h H}{C_r+C_h},\quad F_2=v_{new}-H,\quad F_1=v_{new}-E $$

$$ H\leftarrow v_{new}-\frac{C_d\left(F_2+2F_1\right)}{C_h+3C_d},\quad E\leftarrow\frac{C_e E+2C_d H}{C_e+2C_d} $$

The average therefore moves by $2C_d/(C_e+2C_d)=2/32=1/16$ of the difference at every beat. For the amplitudes, with $C_t$ = 6 pF and $C_m$ = 1 pF:

$$ F=s_i-m,\quad h=s_i-\frac{C_d F}{C_t+C_d},\quad m\leftarrow\frac{(C_t+C_d)h+C_m m}{C_t+C_d+C_m} $$

### 7.4 Wake-up shift

When the classifier switches on, its input transistors pull some charge from the feature capacitors. The shift was measured per channel and is part of the training data:

$$ x' = x + K_O + K_S\,(x-C_K) $$

Table: Wake-up correction (order of the classifier inputs)
| | F1 | F4 | F2 | F5 | F6 | F3 | F7 | F8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Gain $K_S$ | .121 | .097 | .107 | .118 | .082 | .129 | .118 | .043 |
| Offset $K_O$, mV | −0.5 | 0.7 | 0.3 | −1.2 | −2.6 | 2.4 | −9.6 | 2.9 |
| Reference point $C_K$, mV | 0 | 0 | 0 | −4 | −25 | −8 | −83 | 90 |

### 7.5 Scaling to the input range

$$ x_n = \mathrm{clip}\left(4\,\frac{X-c}{h},\,-4,\,4\right),\quad V_{row}=0.30\ \text{V}\pm 37.5\ \text{mV}\cdot x_n $$

The centre $c$ and half range $h$ are the middle and 1.1 times half the width of the interval that contains 99 % of the DS1 beats. F4 is rectified: $x_4 \leftarrow 2\min(|x_4|,4)-4$.

Table: Input centres and half ranges (`RES/iface.npz`), relative to vcm
| | F1 | F4 | F2 | F5 | F6 | F3 | F7 | F8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Centre $c$, mV | 6.16 | 0 | 8.47 | −7.21 | −23.99 | −17.67 | −131.96 | 110.47 |
| Half range $h$, mV | 91.67 | 136.48 | 122.03 | 52.86 | 88.18 | 286.04 | 291.31 | 279.22 |

**Why percentiles.** The first version used four standard deviations. One 99 s gap in record 207 stretched F1 and F2 about tenfold, so the rhythm features used only a few millivolts of the input range. Percentiles ignore such outliers.

**Missing values** cannot occur: every trigger produces all eight voltages. Extreme values are limited by the circuit itself.

### 7.6 Network and training

The network is the circuit model of Chapter 15, written in PyTorch. Training minimises cross entropy between the five output currents and the label:

$$ L=-\frac1B\sum_{b=1}^{B}\log\frac{e^{a I_{b,y_b}}}{\sum_k e^{a I_{b,k}}} $$

where $a$ is a learned scale that exists only during training.

Table: Final training configuration
| Setting | Value |
|---|---|
| Data | DS1, 50,618 beats, circuit-model features with 11 µV noise, real triggers |
| Optimiser | Adam, learning rate 0.003, cosine decay to zero |
| Epochs, batch | 16, 512 |
| Loss | cross entropy, no class weights |
| Injected errors | in every batch a new random chip: ReRAM spread 1.3 × 3.87 µS, all offsets 1.3 × their expected size |
| Constraint | layer 1 weights in −1…1; layer 2 weights shifted so that each row's smallest is 0, then limited to 0…1 |
| Seed | 42, fixed beforehand |
| Selection of the epoch | none, the last state is used |
| Machine, time | one CPU thread, a few minutes |

**Mapping to conductance happens inside training:** $G=40\,\mu\text{S}\cdot|w|$, limited to 1 to 40 µS; weights below 0.0125 become unformed cells with 0.1 µS. The gradient passes straight through this step.

**Not used in the final design:** SMOTE, focal loss, weight quantisation and quantisation-aware training. All four appear in the old paper draft and belong to an earlier network.

### 7.7 Export

`FX/train.py` writes conductances to `RES/weights.npz` and input ranges to `RES/iface.npz`. `FX/export.py` turns each conductance into a filament thickness and writes one line per cell:

$$ T_f = 5+0.2751\,\ln\left(\frac{G_0\cdot 0.43}{6.14\cdot10^{-5}}\right),\quad G_0=\frac{G}{1-G R_{on}},\quad R_{on}=1.62\ \text{k}\Omega $$

$G$ is the conductance of the whole cell, $G_0$ that of the device alone. The export was checked by simulating the netlist against the model (Chapter 22).
