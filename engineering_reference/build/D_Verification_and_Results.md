# Verification and results

> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.

## Chapter 20. Verification methodology

### 20.1 Principle

A transistor simulation of all DS2 beats is impossible (50 hours per second of ECG). The evidence is therefore built in layers.

![Levels of evidence](../figures/evidence_levels.png)

1. **Blocks on transistors**, including corners and mismatch.
2. **Models fitted to these blocks**, on DS1 waveforms only.
3. **All beats through the models.**
4. **Random beats through transistors**, to test whether the models are right.
5. **A few beats through the complete netlist**, to find errors that appear only when all blocks are together.

### 20.2 Common conditions

Table: Default simulation conditions
| Item | Value |
|---|---|
| Simulator | ngspice 43, KLU matrix solver |
| Models | SKY130 BSIM4, corner `tt` unless noted; ReRAM read equation |
| Temperature | 37 °C |
| Supply | 1.8 V, or ideal 879 mV when the converter is left out |
| Method | Gear second order |
| Relative / charge / current tolerance | 10⁻⁴ / 2·10⁻¹⁷ C / 10⁻¹⁴ A; corner windows 10⁻⁴ / 10⁻¹⁵ C / 10⁻¹³ A |
| Longest step | 30 µs in corner front-end runs; finer around `go` |
| Start | Stored operating points (`FX/results/*.ic`) or prepared values, `uic` |
| Check of every run | Reaches its end time, no repeated solver failures (`FX/chkrun.py`) |

Appendix K gives the complete option lines.

### 20.3 Verification map

Table: Feature-level verification
| Test | Objective | Script | Conditions | Pass criterion | Cases | Result | Limit |
|---|---|---|---|---|--:|---|---|
| Amplifier transient | Fit the model | `FX/fitamp2.py`, `FX/amp.py` | tt, 37 °C, 15 windows of DS1 | rms below 1 mV | 15 | 0.4 / 0.8 mV | tt only |
| High-pass, follower | Fit the model | `FX/fithp.py`, `FX/fitfol.py` | tt | rms below 2 mV | DS1 windows | 0.06 to 0.36; 1.5 / 0.4 mV | tt only |
| Extractor alone | Features equal the intended difference | `FX/t_fx.py`, `FX/cmp_mc.py` | tt, ss, ff, 8 mismatch chips, record 208 | within 2 mV | 11 | 1.1 mV tt, 1.5 mV corners, 0.4 mV mismatch (σ) | one record |
| Delay cells | Time and spread | `FX/t_fx.py`, `FX/t_mirror.py` | corners, 8 chips | spread below 5 % | 8 | 1.9 % | – |
| Wake-up shift | Size of the kick | `FX/t_if.py`, `FX/t_wake.py`, `FX/t_kick.py` | tt, ss, ff | known, repeatable | several per channel | Table in 7.4 | – |

Table: Model-level verification
| Test | Objective | Script | Conditions | Cases | Result | Limit |
|---|---|---|---|--:|---|---|
| Choice of trigger and sample times | Best on unseen patients | `FX/exp3.py` | DS1, 4 folds, 4 partitions | 50,618 beats | 93.25 % with final times | DS1 is small |
| Delay tolerance | Cost of timing errors | `FX/t_tol.py` | DS1, −30 to +20 % | 50,618 | −20 % costs 1.0 point | common error only |
| Full DS2 | Final score | `FX/report_all.py` | frozen weights, 11 µV noise | 49,579 | 95.17 % | model |
| Ten chips | Spread | `FX/score_chips.py` | random errors | 10 × 49,579 | 94.42 %, worst 93.63 % | assumed distributions |
| Lock test | No DS2 file opened in training | `FX/train_guard.py` | – | 1 | passed | does not cover early choices |

Table: Transistor-level classifier verification
| Test | Objective | Script | Conditions | Pass criterion | Cases | Result |
|---|---|---|---|---|--:|---|
| Random sample | Same decision as model | `FX/sample.py`, `FX/clsfast.py`, `FX/est.py` | tt, 37 °C, model features as input | same class | 286 | 176/176 ordinary, 88/110 close |
| Repeat of doubtful runs | Exclude solver errors | `FX/recheck.py` | fine steps | – | 5 | 2 changed |
| Corners, mismatch (earlier weights) | Same decision | `CL/t_full.py` | 6 corners; 8 chips | same class | 30; 32 | 30/30; 31/32 |
| Decision circuit | Resolves 5 % current difference | `CL/t_wta.py` | 6 corners, 16 mismatch chips | one line high | – | passed, 2.6 % offset (σ) |
| Latch, sequencer | Store and power off | `CL/t_latch.py`, `CL/t_seq.py` | corners | correct state | – | passed |

Table: Full-system transistor verification
| Test | Objective | Script | Conditions | Cases | Result | Limit |
|---|---|---|---|--:|---|---|
| Front end, one window per DS2 record | Trigger, features | `FX/e2e.py`, `FX/pick22.py` | tt, 879 mV ideal | 23 beats | one trigger each | – |
| Front end, chosen S, V, F beats | same | `FX/e2e.py` | tt | 26 beats, 2 of them DS1 | see 22.2 | chosen, not random |
| 1.8 V to `go` | Converter, reference | `FX/full.py` | 2 records, 1 s | 4 beats | 14.6 nW, 1.5 mV ripple | no classifier |
| **Complete netlist** | Everything together | `FX/mono.py` | tt, 37 °C, 1.8 V, 0.19 s | 4 beats | 4/4 as model, 3/4 as annotated | one beat each |

Table: Real-detector, noise, energy, corner and Monte Carlo verification
| Group | Test | Script | Cases | Result |
|---|---|---|--:|---|
| Detector | Full chip on all 44 records | `DET/16_all_records.py` | 163 beats | 0 missed, 4 false, 91.4 % within 1 ms |
| Detector | Every beat, model | `DET/model9.py` | 100,600 | Se 99.59, PPV 99.52 % |
| Noise | 11 µV rms at the electrodes | all DS2 scores | 49,579 | included in 95.17 % |
| Noise | Converter ripple on the detector | `FX/t_ripple.py` | – | no false FIRE even with five times the ripple |
| Noise | Transistor noise of the classifier blocks | `FX/t_noise.py` | 50,618 | 0.12 % of the decisions flip, accuracy unchanged (17.5) |
| Noise | Transistor noise of the extractor | – | 0 | **not simulated** |
| Energy | Idle power, classification | `FX/mono.py`, `FX/efit.py` | 4; 48 + 286 | Chapter 19 |
| Corners | Detector codes, power, triggers | `FX/t_refcode.py`, `FX/corner.py` | 26 windows per corner | 22.7 |
| Corners | Every beat through the corner model | `FX/cormodel.py`, `FX/clscor.py` | 49,579 | 22.7 |
| Monte Carlo | Detector chips | `DET/` | 100 | 85 pass both targets |
| Monte Carlo | Extractor delays | `FX/t_fx.py` | 8 | 1.9 % spread |
| Monte Carlo | Complete transistor system | – | 0 | **not done** |

## Chapter 21. Full DS2 results

### 21.1 Overall

Table: DS2 result of the nominal chip (modelled)
| Quantity | Value |
|---|--:|
| Records / beats scored | 22 / 49,579 |
| Accuracy | **95.17 %** |
| Interval from drawing patients again (95 %) | 91.1 to 97.9 % |
| Mean / median over records | 95.08 / 98.15 % |
| Cohen's kappa | 0.735 |
| Mean F1 of N, S, V, F | 0.654 |
| Answer "always N" for comparison | 89.02 % |

**Why the interval is so wide.** Beats of one patient are not independent. The relevant sample size is 22 patients, not 49,579 beats. The interval was obtained by drawing 22 records with replacement many times.

### 21.2 Classes

*Classifier model of 27 December. Section 22.8 gives the values with the refitted model.*

Table: Results per class, %
| Class | Beats | Correct | Recall | Precision | Specificity | F1 |
|---|--:|--:|--:|--:|--:|--:|
| N | 44,137 | 43,655 | 98.91 | 96.46 | 70.60 | 97.67 |
| S | 1,834 | 667 | **36.37** | 74.69 | 99.53 | 48.92 |
| V | 3,213 | 2,789 | 86.80 | 89.02 | 99.26 | 87.90 |
| F | 388 | 73 | **18.81** | 48.34 | 99.84 | 27.09 |
| Q | 7 | 0 | 0 | – | – | – |

Definitions: recall = found beats of the class / all beats of the class (also called sensitivity). Precision = correct answers of the class / all answers of the class (positive predictivity). Specificity = beats of other classes not called this class. F1 is the harmonic mean of recall and precision.

![Recall, precision and F1 per class](../figures/per_class.png)

![Confusion matrix of DS2. Each row is a true class](../figures/confusion_matrix.png)

Table: Confusion matrix in beats
| Annotated ↓ / answer → | N | S | V | F | Q | none |
|---|--:|--:|--:|--:|--:|--:|
| N | 43,655 | 206 | 167 | 39 | 0 | 70 |
| S | 1,098 | 667 | 50 | 1 | 0 | 18 |
| V | 314 | 20 | 2,789 | 38 | 0 | 52 |
| F | 183 | 0 | 126 | 73 | 0 | 6 |
| Q | 5 | 0 | 1 | 0 | 0 | 1 |

**What the errors are.** 2,395 beats are wrong. 1,098 of them, almost half, are S beats called N. The V class is found well. If V beats are the clinical target, 9.8 % are called N, 1.6 % are missed by the trigger, and the rest go to S or F.

### 21.3 Records

![Accuracy per record](../figures/per_record.png)

Table: Results per DS2 record (recall in %, – where the class does not occur)
| Record | Beats | Accuracy | N | S | V | F | Missed | False | nJ/beat |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100 | 2,266 | 99.07 | 100.0 | 36.4 | 100.0 | – | 0 | 0 | 18.43 |
| 103 | 2,079 | 99.76 | 99.9 | 0.0 | – | – | 0 | 0 | 19.61 |
| 105 | 2,566 | 96.38 | 96.8 | – | 80.5 | – | 17 | 94 | 16.88 |
| 111 | 2,119 | 99.72 | 99.8 | – | 0.0 | – | 4 | 1 | 19.20 |
| 113 | 1,789 | 99.89 | 100.0 | 66.7 | – | – | 0 | 0 | 21.84 |
| 117 | 1,529 | 99.93 | 99.9 | 100.0 | – | – | 0 | 1 | 24.09 |
| 121 | 1,858 | 99.84 | 99.8 | 100.0 | 100.0 | – | 2 | 1 | 20.93 |
| 123 | 1,513 | 98.61 | 98.6 | – | 100.0 | – | 0 | 1 | 24.61 |
| 200 | 2,594 | 95.37 | 99.9 | 0.0 | 89.4 | 0.0 | 1 | 2 | 17.60 |
| 202 | 2,132 | 97.56 | 99.8 | 32.7 | 52.6 | 0.0 | 13 | 2 | 19.31 |
| 210 | 2,642 | 95.69 | 99.4 | 0.0 | 64.9 | 0.0 | 62 | 4 | 17.05 |
| 212 | 2,741 | 99.96 | 100.0 | – | – | – | 0 | 0 | 16.59 |
| 213 | 3,242 | 89.05 | 98.8 | 0.0 | 97.7 | 19.6 | 3 | 0 | 15.41 |
| 214 | 2,256 | 98.23 | 98.4 | – | 98.0 | 0.0 | 3 | 2 | 18.92 |
| 219 | 2,149 | 94.93 | 95.1 | 14.3 | 100.0 | 0.0 | 0 | 0 | 19.41 |
| 221 | 2,421 | 99.79 | 100.0 | – | 99.0 | – | 3 | 0 | 17.93 |
| 222 | 2,477 | 93.62 | 96.2 | 65.6 | – | – | 22 | 1 | 17.69 |
| 228 | 2,047 | 98.24 | 98.7 | 0.0 | 97.0 | – | 11 | 15 | 20.02 |
| 231 | 1,566 | 96.36 | 96.4 | 0.0 | 100.0 | – | 0 | 0 | 23.88 |
| 232 | 1,775 | 49.97 | 99.5 | 35.8 | – | – | 4 | 2 | 22.10 |
| 233 | 3,071 | 91.70 | 99.4 | 0.0 | 72.8 | 18.2 | 1 | 0 | 16.20 |
| 234 | 2,747 | 98.07 | 99.9 | 0.0 | 66.7 | – | 1 | 0 | 16.40 |

**Five records explain most errors.** 232 (888 errors), 213 (355), 233 (255), 222 (158) and 200 (120) make 1,776 of 2,395. Without record 232 the accuracy is 96.85 %.

### 21.4 Missed and false triggers

Of 147 missed beats 62 are in record 210 (atrial fibrillation with small V beats), 22 in 222, 17 in 105 (electrode motion). Of 126 false triggers 94 are in record 105. Missed beats are counted as errors. False triggers produce an answer where no beat is; they are reported but not counted in the accuracy.

![Time from the annotated R peak to the stored answer, all DS2 beats with a trigger](../figures/latency.png){w=5.2}

The answer comes 125.1 ms (median) after the annotated R peak; 98 % of the answers come between 81.2 and 130.0 ms, the latest after 266.1 ms (**modelled**). No answer came later than the next trigger. Early answers belong to beats whose QRS fires on its first peak.

### 21.5 What the result means

- For **V beats** the system is useful: 87 % found, 89 % of the alarms right.
- For **S beats** it is not reliable: two of three are missed in this table, about half with the refitted model (Section 22.8), and the difference is mostly one patient. A patient with frequent atrial premature beats would be reported mostly as normal.
- For **F beats** it is not usable. F1 is 27 %.
- Accuracy is dominated by N. It must never be quoted without the class table.

Without class weighting this was to be expected (Section 6.5). It is a decision that can be reversed: the weights are programmable. No hardware change is needed to retrain for higher S recall at the price of more false alarms.

### 21.6 Four accuracies

![Accuracy at four levels of evidence](../figures/evidence_accuracy.png)

Table: What the four numbers prove
| Number | What was done | It shows | It cannot show |
|---|---|---|---|
| **95.17 %** | Nominal circuit model, all 49,579 DS2 beats | Performance over all patients and rhythms if the chip is nominal and the model right | Errors the model does not contain; spread between chips |
| **95.17 %** (94.67 to 95.67); netlist of 27 December 95.26 %; retrained weights 95.19 % (95.00 to 95.37) | 286 random beats with the classifier on transistors, extrapolated with weights | The classifier model is not optimistic; its few differences go both ways | Front-end errors: the input voltages came from the model. The interval contains sampling error only |
| **93.93 %** (92.98 to 94.80); retrained weights 94.48 % (93.69 to 95.21) | Ten simulated chips with random errors, all beats | Expected loss through mismatch and ReRAM spread, about 1.2 points, 0.7 with the retrained weights | Corners; effects without an assumed distribution. No fabricated chips |
| **3 of 4** | Complete netlist, four selected beats, one per class | All blocks work together; the answer equals the model's in all four | Any accuracy. The 95 % interval of 3 of 4 is 19 to 99 % |

These numbers answer different questions. They must not be averaged or ranked. An abstract must take all its numbers from one set of weights: 95.17 %, 93.93 % and the recalls of Section 22.8 for the weights of 26 December, or 95.14 % (transistor sample 95.19 %), 94.48 % and the recalls of Section 22.9 for the retrained ones. Mixing the higher chip accuracy of one with the higher S recall of the other would be wrong.

## Chapter 22. Transistor-level validation

### 22.1 Overview

Table: Transistor-level validation at a glance
| Level | Cases | Same as model | Same as annotation |
|---|--:|--:|--:|
| Front end, then classifier | 47 DS2 beats (+ 2 of DS1) | 47 of 47 | 41 of 47 (model also 41) |
| Classifier, ordinary beats | 176 | 176 | – |
| Classifier, close decisions | 110 | 88 | 49 (model 47) |
| Complete system | 4 | 4 | 3 |

### 22.2 Front end: the 49 beats

**How the count arises.** Two sets were simulated from the electrode signal to the eight feature voltages, with the real detector on transistors:

1. 17 windows chosen to contain S, V and F beats: 26 beats. Two of them are from record 208, which belongs to DS1.
2. One random window in each of the 22 DS2 records (seed fixed): 23 beats.

Together 49 beats. The final report quotes **47**, because it counts DS2 only. "49-beat validation" and "47 beats" are the same test. All 22 DS2 records are covered, most with one or two beats.

**Triggers.** Every beat has exactly one trigger. In the random windows FIRE was 0.3 ms (median) after the model's time, range −0.6 to +2.1 ms. Two of the chosen V beats differ more: +9.1 ms (record 200) and −2.1 ms (record 221). There the QRS has two similar turning points.

**Features.** Table at the start of Part IV: 0.9 to 7.8 mV rms.

**Classes.** The feature voltages were given to the transistor classifier. All 47 DS2 beats got the model's class (**measured**), so the true agreement is at least 92.5 % (95 % limit).

### 22.3 Classifier: the 286 beats

**Sampling.** All DS2 beats were sorted by the *margin* of the model, the difference between the two largest class currents. The lowest 5 % are "close decisions" (margin below 3.8 µA). The sample contains 8 ordinary beats per record (176) and 110 random close decisions. The list was fixed before the first simulation. Each beat has a weight: how many beats it stands for.

**Result.** 176 of 176 ordinary beats agree. Of the close ones 88 of 110 agree.

**Estimate.** The agreement over all beats is

$$ a = 0.95\cdot\frac{176}{176}+0.05\cdot\frac{88}{110}=0.99 $$

with the weights of the records. Disagreements among close decisions go both ways: the transistors are right in 49 cases, the model in 47. The difference in accuracy is therefore only +0.09 points, and the estimate 95.26 %. Its interval, 94.90 to 95.62 %, is a sampling interval.

**What the close mismatches mean.** The largest class current is typically about 30 µA. At a margin below 3.8 µA small errors decide. The transistor circuit has small systematic errors that the model does not contain, so it decides differently. Such beats are uncertain for the network as well: it is right in only 47 of 110. So the mismatches hardly change the accuracy, but they show that *individual* decisions near a boundary are not reproducible from chip to chip.

**Worst case.** With no disagreement in 176 beats, up to 2.1 % unseen disagreements are possible (95 % limit). If each of them were an additional error, accuracy would be 93.2 %.

**Repeat with the corrected netlist of 28 December.** The same 286 beats and 48 beats of DS1 were simulated again. Sample, weights and evaluation are unchanged. Four doubtful runs were repeated with small time steps under the rule of Section 22.4 (two of them had the right class during the strobe and lost it only when the solver stepped over its falling edge; one had failed completely).

Table: The 286 beats before and after the correction (typical corner)
| Quantity | Netlist 27 December | Netlist 28 December | Label |
|---|--:|--:|---|
| Ordinary beats, same class as the model | 176 of 176 | 176 of 176 | Measured |
| Close decisions, same class as the model | 88 of 110 | 73 of 110 | Measured |
| Right among the 110 close ones (model: 47) | 49 | 47 | Measured |
| Agreement over all beats, weighted | 99.00 % | 98.32 % | Estimated |
| Accuracy | 95.26 % (94.90 to 95.62) | 95.17 % (94.67 to 95.67) | Estimated |
| S recall, triggered beats (model: 36.7 %) | 46.7 % (40.5 to 54.1) | 52.9 % (45.4 to 61.5) | Estimated |
| S precision (model: 73.9 %) | 75.1 % | 70.9 % (62.8 to 79.5) | Estimated |
| V recall (model: 88.2 %) | 88.9 % | 89.7 % (88.2 to 91.8) | Estimated |
| V precision (model: 87.2 %) | 82.7 % | 81.2 % (77.8 to 84.4) | Estimated |
| F precision (model: 48.0 %) | 41.8 % | 37.0 % (27.6 to 48.0) | Estimated |
| Energy per classification, weighted mean / largest | 6.90 / 9.68 nJ | 6.92 / 9.67 nJ | Measured |
| Answer after `go` | 2.564 µs | 2.564 µs | Measured |

**What changed.** Between the two netlists 271 of 286 decisions are the same. All 15 changes are close decisions, and all 15 went from N to another class: 8 were right before, 6 are right now. In DS1, 47 of 48 are the same; the one that changed (beat 44809, S) is now right, and its mean energy went from 7.16 to 7.20 nJ.

**Why.** The error has a systematic part. On average the transistors give class N less current than the model: 2.3 µA less before the correction and 3.3 µA less after it, on a typical 30 to 40 µA. In addition the error varies from beat to beat (standard deviation 4.1 and 4.4 µA). The correction itself lowers N by 0.95 µA and raises V by 0.43 and S by 0.15 µA (mean of 285 beats, **measured**). This does not matter for a clear decision, but it moves the border between N and S.

**Check over all beats.** The measured current error was fitted as a linear function of the model's currents, without using any annotation, and applied to every DS2 beat together with its random rest. The accuracy is then 95.24 % for the old and 95.25 % for the new netlist, with an S recall of 47 and 55 %. The fit on the 48 separate DS1 beats gives 95.5 % and 54 and 62 % (**modelled**). These figures are not independent of the sample where they use the same beats, but the DS1 fit points the same way.

**How to read this.** The accuracy is confirmed. The *class recalls* of the model are not exact for the transistor circuit: it finds more S beats and raises more false V and F alarms. Neither circuit nor weights were adjusted with this result. The model was then refitted on DS1 beats; Section 22.8 gives the cause and the new numbers.

Sources: `RES/ds2_transistor_sample_fix.txt`, `RES/ds2_transistor_class_fix.txt`, `RES/ds2_current_error.txt`; scripts `FX/cmpnet.py`, `FX/cmpclass.py`, `FX/curerr.py`.

### 22.4 The five repeated runs

Five runs ended with doubtful output lines and were repeated with small time steps; the rule for the repetition did not look at the annotation. Two changed. In beat 47144 the latch had stored N, and the solver then crossed the 0.6 ns falling edge of the strobe in a single step of 5.5 ns and landed in the wrong latch state. See Section 23.9.

### 22.5 Complete system: four beats

Table: Complete-netlist runs (measured)
| Record | Annotated | Model | Circuit | FIRE after model | Classification | Idle power | Feature error, worst |
|---|---|---|---|--:|--:|--:|--:|
| 221 | N | N | **N** | 1.0 ms | 6.77 nJ | 14.72 nW | 13 mV |
| 232 | S | S | **S** | 1.6 ms | 7.13 nJ | 14.68 nW | 15 mV |
| 228 | V | V | **V** | 2.9 ms | 7.60 nJ | 14.70 nW | 23 mV |
| 213 | F | V | **V** | 5.4 ms | 7.61 nJ | 14.77 nW | 68 mV against the model's own trigger time, 30 mV at the same time |

**Why the F beat was called V.** A fusion beat is a mixture of a normal and a ventricular beat. Its features lie between both classes. This one has F7 = −244 mV, F8 = 292 mV and F6 = −88 mV, far from the F beats of the training patients (F7 mean −106 mV) and inside the range of V beats. The model gives V with a margin of 12.1 µA, a clear and wrong decision. The error is therefore in the *training*, not in the circuit: model and transistors agree.

**Limits of four beats.** They were chosen, one per class, with different record and random position. They show that the interfaces, the supply, the sequencing and the decision work together. They say nothing statistical. They do not cover several beats in a row, start-up, corners or mismatch.

**Repeat with the corrected netlist.** All four beats were simulated again with the netlist of 28 December and the weights of 26 December (6 to 10 hours per beat).

Table: Complete circuit before and after the correction of the netlist (measured; each pair is 27 December / 28 December)
| Record | Annotated | Model | Circuit | Classification, nJ | Idle power before the answer, nW | FIRE after model, ms |
|---|---|---|---|--:|--:|--:|
| 221 | N | N | N / **N** | 6.77 / 6.82 | 14.72 / 14.61 | 1.0 / 0.8 |
| 232 | S | S | S / **S** | 7.13 / 7.07 | 14.68 / 14.58 | 1.6 / 2.0 |
| 228 | V | V | V / **V** | 7.60 / 7.79 | 14.70 / 14.77 | 2.9 / 2.2 |
| 213 | F | V | V / **V** | 7.61 / 7.69 | 14.77 / 14.67 | 5.4 / 4.8 |

All four answers are the same as before and the same as the model's; three match the annotation. The answer comes 2.56 µs after `go`, the classifier is awake for 2.67 µs, and the internal supply stays between 877.8 and 879.8 mV. The correction for the corners has therefore not disturbed the typical corner. The limits of four beats stated above apply here too.

*Sources: `RES/mono_fix.txt`, `RES/rec/mono_*_tt_fix.npz`, `FX/anamono.py`.*

### 22.6 Ten simulated chips

*This section shows the calculation of 27 December with the old classifier model. With the refitted model the mean is 93.93 % (Section 22.8), with the retrained weights 94.48 % (Section 22.9).*

Each chip gets its own random errors, drawn from normal distributions, and then processes all DS2 beats.

Table: Errors drawn for every chip
| Error | Standard deviation | Basis |
|---|---|---|
| Conductance of every formed cell | 3.87 µS | NeuRRAM [8] |
| Neuron offset | 2.0 mV | area of the pair, PDK mismatch |
| Row driver offset | 2.0 mV (×2 noise gain) | same |
| Conditioning offset at the feature | 2.8 mV | same |
| Output stage offset | 0.85 mV | same |
| Copy of the class current | 3 % | 16 mismatch runs gave 2.6 % |
| Trigger times | own simulated detector per chip | `FX/trigchips.py` |

![Accuracy and S recall of the ten simulated chips](../figures/ten_chips.png)

Table: The ten chips, %
| Chip | Accuracy | N | S | V | F |
|---|--:|--:|--:|--:|--:|
| 1 | 93.89 | 98.60 | 8.72 | 84.78 | 38.14 |
| 2 | 94.90 | 98.22 | 37.24 | 88.48 | 44.59 |
| 3 | 93.63 | 97.48 | 31.52 | 86.21 | 12.63 |
| 4 | 94.01 | 98.83 | 8.12 | 88.39 | 0.52 |
| 5 | 94.38 | 99.12 | 10.63 | 88.64 | 0.00 |
| 6 | 94.66 | 98.02 | 53.71 | 77.84 | 46.91 |
| 7 | 95.02 | 98.58 | 39.97 | 87.30 | 15.98 |
| 8 | 94.63 | 96.24 | 79.39 | 88.20 | 37.63 |
| 9 | 94.63 | 99.29 | 16.74 | 86.62 | 0.52 |
| 10 | 94.48 | 99.03 | 17.99 | 86.71 | 4.90 |
| **Mean (SD)** | **94.42 (0.42)** | 98.34 (0.87) | 30.4 (21.9) | 86.3 (3.1) | 20.2 (18.5) |

**The important line is the spread of S recall: 8 to 79 %.** Overall accuracy varies by 1.4 points, but the ability to find S beats is a lottery between chips. S and N lie so close together that small offsets move the border across record 232's 1,379 S beats. A product would need calibration per chip.

These are calculations with assumed distributions. **They are not measurements of ten fabricated chips.**

### 22.7 Process corners

**Result with the final blocks (29 December).** The new detector v10 removes the largest corner loss. DS2, all beats, retrained weights unchanged, **modelled** with the measured gain and shift of every feature, the refitted classifier of the corner, and the triggers of the corner's own detector:

Table: DS2 in the corners, final blocks, %
| Corner | Accuracy | N | S | V | F | With the old detector |
|---|--:|--:|--:|--:|--:|--:|
| Slow, 37 °C, 1.71 V | **94.98** | 99.39 | 25.1 | 85.9 | 0.0 | 87.80 to 90.70 |
| Typical, 37 °C, 1.80 V | **95.14** | 98.97 | 34.0 | 86.9 | 18.6 | 95.14 |
| Fast, 45 °C, 1.98 V | **95.00** | 97.49 | 57.5 | 89.2 | 39.2 | 95.53 |

**What it rests on (measured in simulation).** The complete front end on transistors ran 25 windows in the slow, 9 or more in the typical and 9 or more in the fast corner. Every beat was found and none was false, apart from the second FIRE on the split QRS of record 111, which the design expects.

Table: Front end with the final blocks, medians
| | Slow | Typical | Fast |
|---|--:|--:|--:|
| Beats evaluated | 28 | 11 | 11 |
| FIRE minus model | −1.3 ms | −0.7 ms | −2.0 ms |
| Largest single difference | −7.4 ms (record 121) | – | −12.4 ms (record 121) |
| `go` after FIRE | 124.8 ms | 121.5 ms | 117.4 ms |
| Front-end power | 11.4 to 11.5 nW | 11.4 to 11.5 nW | 17.1 to 17.5 nW |
| Gain of F8 / F6 / F7 against the model | 0.91 / 0.80 / 0.90 | 1.03 / 0.91 / 0.94 | 1.06 / 0.74 / 0.74 |

**Classifier on transistors in the corners** (the held voltages of these windows, retrained weights, no window was used to fit a model):

Table: Classifier on transistors against the model of its corner (**measured**)
| | Slow | Typical | Fast |
|---|--:|--:|--:|
| Beats | 28 | 11 | 11 |
| Answered | 28 | 11 | 11 |
| Same class as the model | 28 | 11 | 10 |
| Same class as the annotation | 25 | 10 | 10 |
| Error of the class currents, without the part common to all classes, rms | 0.25 µA | 0.23 µA | 0.27 µA |
| Energy per classification, mean | 4.98 nJ | 6.92 nJ | 13.04 nJ |

The one difference is a tie between V and F with a margin of 0.17 µA. *Source: `FX/clscor.py`, `FX/clscorcmp.py`, `RES/clscor_v10.txt`.*

The slow corner still finds no F beat. The three conditions use matched trim; cross corners (sf, fs) and mismatch at the same time were not tested. *Source: `RES/trig/cormodel_*_v10.txt`, `RES/corscore_ss_v10.txt`, `RES/corscore_ff_v10.txt`, `FX/corpairs.py`.*

**The rest of this section is the history up to 28 December, with the earlier detector.**

The front end was trimmed in each corner as a tester would do it: reference code 8 typical, 9 slow, 4 fast; 15, 13 and 24 mirror legs for the delays.

Table: Corner conditions
| | Slow (ss) | Typical (tt) | Fast (ff) |
|---|---|---|---|
| Temperature, input | 37 °C, 1.71 V | 37 °C, 1.80 V | 45 °C, 1.98 V |
| Internal supply | 830 mV | 879 mV | 974 mV |
| `go` after FIRE | 124.8 ms | 121.5 ms | 117.4 ms |
| Front-end power | 10.8 nW | 10.7 nW | 16.3 to 16.8 nW |

**Method.** Front end on transistors: 26 windows per corner. From these the change of gain and offset of every feature was measured. The wake-up shift was measured on the transistor classifier per corner. Both were put into the model, and all DS2 beats were scored with the *unchanged* weights. These are robustness estimates, not new test results, and nothing was tuned with them.

![DS2 accuracy in the corners before and after the correction](../figures/corner_results.png)

Table: DS2 in the corners with the old classifier model and the weights of 26 December (modelled with measured corner effects), %
| Corner | Netlist | Accuracy | N | S | V | F |
|---|---|--:|--:|--:|--:|--:|
| Typical | 27 Dec | 95.18 | 98.85 | 38.2 | 86.8 | 18.6 |
| | **28 Dec** | **95.19** | 98.78 | 39.9 | 87.1 | 17.8 |
| Slow, typical triggers | 27 Dec | 93.90 | 99.50 | 0.0 | 82.1 | 0.5 |
| | **28 Dec** | **95.17** | 99.16 | 34.8 | 86.4 | 0.3 |
| Slow, triggers of the slow detector | 27 Dec | 89.06 | | | | |
| | **28 Dec** | **90.48** | 93.64 | 46.2 | 83.5 | 0.0 |
| Slow detector, pessimistic variant | 28 Dec | 87.24 | 90.39 | 40.8 | 81.2 | 0.0 |
| Fast | 27 Dec | **77.20** | 76.92 | 66.5 | 96.6 | 0.3 |
| | **28 Dec** | **95.49** | 97.42 | 74.3 | 90.5 | 19.6 |

*Source: `RES/trig/cormodel_*.txt`. The typical value differs from 95.17 by 0.01 because it uses the measured rather than the trained wake-up constants.*

**Repeat with the refitted classifier model (28 December, evening).** The numbers above come from the old classifier model (Section 22.8). The refit was therefore repeated in each corner: the 16 DS1 calibration beats, shifted by the corner's gain and offset, ran through the transistor classifier of that corner with all inner nodes recorded. The result was then tested on the 28 corner windows, which were not used for the fit.

Table: Corner models against the transistor classifier (measured)
| | Slow | Fast |
|---|--:|--:|
| Same class as the transistors | 28 of 28 | 28 of 28 |
| Error of the class currents | 0.33 µA rms | 0.76 µA rms |
| The same without the part common to all classes | 0.15 µA rms | 0.24 µA rms |
| Bias rows (design 150 mV, typical 144 mV) | 162 mV | 118 mV |
| Loop gain of the neurons (typical 375) | 940 | 140 |

Table: DS2 in the corners with the refitted corner models, all 49,579 beats (modelled), %
| Corner | Weights | Accuracy | N | S | V | F | V precision |
|---|---|--:|--:|--:|--:|--:|--:|
| Slow, typical triggers | 26 Dec | 95.24 | 99.10 | 37.5 | 86.9 | 0.0 | 87.8 |
| | retrained | **95.00** | 99.37 | 26.4 | 85.8 | 0.0 | 91.8 |
| Slow, triggers of the slow detector | 26 Dec | 90.33 | 93.56 | 43.1 | 84.1 | 0.0 | 73.9 |
| | retrained | **90.70** | 94.24 | 38.0 | 83.2 | 0.0 | 78.7 |
| Slow detector, pessimistic variant | 26 Dec | 87.10 | 90.46 | 34.4 | 81.8 | 0.0 | 70.4 |
| | retrained | **87.80** | 91.26 | 35.7 | 80.9 | 0.0 | 76.1 |
| Fast | 26 Dec | 94.56 | 96.08 | 76.9 | 92.8 | 21.9 | 76.8 |
| | retrained | **95.53** | 97.57 | 70.1 | 90.6 | 25.8 | 83.6 |

The fast corner with the weights of 26 December is 0.9 points worse than the old model said (94.56 instead of 95.49 %); the retrained weights bring it back. The slow corner hardly changes. The slow detector stays the dominant problem: it costs 4 to 7 points with either set of weights. In the slow corner no F beat is found at all. The energy goal is missed in the fast corner: a classification takes 13.1 nJ there on average (measured, 28 windows).

**Two traps in this work.** *Time steps:* with the coarse steps used in the typical corner, half of the fast runs stopped while the classifier switched on, and in one run a row landed at −424 mV instead of −19 mV. Fine steps remove both; this is a solver artefact. *Starting state:* a first sample moved F8 but not the P-wave-side capacitor node that is always joined to it before the wake-up. The difference jumped onto F3 by up to 124 mV. On the chip this state cannot occur. All numbers above come from the corrected sample with fine steps.

**A small real weakness.** In the slow corner F5 still jumps at the wake-up when the stored P-wave level is very high. The read switch has only 830 mV at its gate. A sweep shows a normal shift of 10 mV up to an absolute level of 402 mV, then 42 mV at 415, 146 mV at 427 and 226 mV at 442 mV (**measured**). Between 0.05 and 0.1 % of the beats lie above about 400 mV, so the effect on the accuracy is negligible (open issue O27).

*Sources: `FX/cornersmp.py`, `FX/probecls.py`, `FX/fitcls.py`, `FX/corscore.py`; `RES/refit_fit_ss.txt`, `RES/refit_fit_ff.txt`, `RES/corscore_ss.txt`, `RES/corscore_ff.txt`, `RES/probe_ssb5_*.npz`.*

**Reading.** The fast corner was broken before the correction and works after it. With the old detector the slow corner with its low supply lost 4 to 7 % of the beats; detector v10 solved this on 29 December (top of this section). **The design cannot be called robust over process, voltage and temperature**: three conditions were tested, each with matched trim, without cross corners and without mismatch at the same time.

### 22.8 Refitted classifier model

The comparison of Section 22.3 showed that the classifier model is not exact near the decision border. On 28 December the inner nodes of the transistor classifier (18 rows, 64 columns, 64 neuron outputs, 5 class nodes) were recorded and compared stage by stage with the model.

Table: What was wrong in the model (netlist of 28 December, typical corner)
| Stage | Model as trained | Transistors (**measured**) | Effect |
|---|---|---|---|
| Bias rows | 150 mV | 144.0 mV, because the common level is 290.7 instead of 302 mV | Less N current |
| Row voltages | Centre and gain as designed | Shifts of up to 12 mV (F5), compression of F3 and F7 more than 250 mV below the reference | Main cause of the N error |
| ReRAM cell with access transistor | Current grows more than linearly (119 % of $GV$ at 450 mV) | 87 to 119 % at 450 mV, 72 to 131 % at 600 mV, lower for large $G$: the access transistor loses gate voltage as the row rises | V current of the strongest V beats up to a third too high in the model |
| Neuron | Ideal amplifier | Loop gain about 375 | Small |
| Neuron offset (simulated chips only) | Gain $R_FG-1$ | $1+R_FG$ (5.9, 9.8 and 15.6 mV for 2 mV at 50, 100 and 175 µS) | Offsets understated by 25 to 67 % |

**Refit.** The structure stays the same. The input curves, the bias level and the loop gain were fitted to the node voltages of 16 DS1 beats, chosen by their feature voltages only; annotations were not used. The cell comes from a separate DC sweep. There is no correction per class, and the weights are unchanged.

Table: Check on transistor beats that were not used for the fit
| Set | Old model | Refitted model |
|---|--:|--:|
| 48 DS1 beats, same class as the transistors | 46 | **48** |
| 176 ordinary DS2 beats | 176 | **176** |
| 110 close DS2 decisions | 73 | **108** |
| Error of the class currents on DS2, common part removed | 2.03 µA rms | 0.42 µA rms |

Table: All 49,579 DS2 beats with the same frozen weights (modelled)
| Quantity | Old model | Refitted model |
|---|--:|--:|
| Accuracy | 95.17 % | 95.17 % |
| 95 % interval if other patients were drawn | 91.1 to 97.9 % | 92.6 to 97.7 % |
| Kappa / macro F1 | 0.735 / 0.654 | 0.753 / 0.669 |
| N recall / precision | 98.91 / 96.46 % | 98.18 / 97.34 % |
| S recall / precision | 36.37 / 74.69 % | 51.69 / 72.53 % |
| V recall / precision | 86.80 / 89.02 % | 88.24 / 82.73 % |
| F recall / precision | 18.81 / 48.34 % | 17.53 / 38.20 % |
| Accuracy without record 232, triggered beats | 97.14 % | 96.58 % |
| Ten simulated chips, mean (SD) | 94.42 % (0.42) | **93.93 % (0.62)** |
| Ten simulated chips, worst | 93.63 % | **92.98 %** |
| S recall over the ten chips | 8 to 79 % | 7 to 86 % |

**How to read this.** The equal accuracy is partly a coincidence. 827 decisions change. Record 232 gains 15 points, because 760 instead of 493 of its 1,376 S beats are found. In all other patients together S goes only from 174 to 188 of 440, and the accuracy without record 232 falls by 0.56 points. So the higher S recall is mostly *one patient*, and the price is more false V and F.

**The simulated chips become worse**, on average below 94 %. The same random draws and trigger times were used. Almost all of the change comes from the corrected cell and input stage; the corrected offset gain alone costs 0.05 points.

**Which numbers to use.** The refitted model describes the transistors better and should be used from now on. Tables elsewhere in this document that give results per record, per feature or per corner still come from the old model and are marked by their source file. The weights were trained with the old model, so they are not matched to the real cell and input stage. Retraining with the refitted model and its DS2 result are described in Section 22.9.

**Limits.** Typical corner and 37 °C only. The front end still comes from its own model. The refit for the slow and fast corners is in Section 22.7.

Sources: `FX/probecls.py`, `FX/stageerr.py`, `FX/cellcurve.py`, `FX/fitcls.py`, `FX/clsmodel.py`, `FX/chkcls.py`, `FX/scorecls.py`, `FX/chips2.py`, `FX/t_neuoff.py`; `RES/refit_DS2.txt`, `RES/refit_check.txt`, `RES/ds2_chips_refit.txt`.

### 22.9 Retraining with the refitted model

**Why.** The frozen weights of 26 December were trained with the old classifier model. Section 22.8 shows that this model overstated strong currents. The network therefore learned to rely on currents the circuit does not deliver.

**What was kept.** Every circuit block, the input ranges and centres, the size 8–64–5, seed 42, 16 epochs, all 22 DS1 patients, no class weighting. Only the programmed conductances change. No transistor, resistor or layout is touched.

**What was changed.** The training now runs through the refitted model: measured input curves, measured ReRAM cell, bias level, loop gain and the right effect of a neuron offset, $1+R_FG$. The trainable model reproduces the refitted model on 2,039 DS1 beats with zero difference.

**Rules written down before the comparison** (`RES/retrain_plan.txt`): adopt the new training only if it is better than the old one on *held-out DS1 patients*, averaged over simulated chips, and the j-kappa index does not fall by more than one point; another strength of the training noise only if it is better by more than 0.10 points; check on transistors with DS1 beats; then score DS2 *once*, and keep that result whatever it is.

Table: Held-out DS1 patients, 4 folds × 4 partitions, 10 simulated chips each, all scored with the refitted model (modelled), %
| Training | Accuracy | N | S | V | F | V precision | j-kappa |
|---|--:|--:|--:|--:|--:|--:|--:|
| Old model (as the frozen weights) | 93.27 | 97.49 | 7.87 | 72.40 | 0.53 | 72.54 | 51.6 |
| **Refitted model, noise 1.3** (chosen) | **93.54** | 98.24 | 7.17 | 67.05 | 0.62 | 77.27 | 51.2 |
| Refitted model, noise 1.0 | 93.42 | 98.08 | 8.90 | 66.96 | 0.89 | 77.24 | 51.3 |
| Refitted model, noise 1.8 | 93.62 | 98.35 | 3.79 | 67.66 | 0.21 | 76.16 | 50.7 |

*Source: `RES/retrain_heldout.txt`.* The gain of the chosen variant is 0.27 points (0.00, 0.39, 0.21 and 0.45 in the four partitions). Noise 1.8 is only 0.07 points better than 1.3, so the default stayed.

**The price.** On held-out patients 5.4 points fewer V beats are found, and V alarms are right 4.7 points more often. The network became more cautious with V. Rare classes do not improve: S and F need different features or class weighting, not a better circuit model.

**Training result.** On the 50,618 DS1 training beats the nominal accuracy is the same as before (95.62 against 95.61 % of all annotated beats). An audit hook confirmed that no DS2 file was opened (`RES/train2_audit.txt`).

**Transistor check with DS1 beats.** Passed. 48 DS1 beats (19 ordinary, 29 with a small margin) ran through the transistor classifier with the new weights, and 16 more with all inner nodes recorded.

Table: New weights on transistors, DS1 beats, typical corner (measured)
| Quantity | Value |
|---|--:|
| Ordinary beats, same class as the refitted model | 19 of 19 |
| Close decisions, same class | 28 of 29 |
| Current error, inputs inside the calibrated range (45 beats) | 0.44 µA rms; 0.23 µA without the part common to all classes |
| Current error, an input outside that range (3 beats) | 6.54 µA rms; 2.71 µA without the common part |
| Energy per classification, mean / largest | 7.09 / 8.18 nJ |

The one beat that differs has two class currents within 0.4 µA of each other. One beat was repeated with small time steps under the rule of Section 22.4. The model constants were fitted again on the 16 beats with the new weights: only 5 of 50,975 DS1 decisions change, so the constants stay as they were.

**A limit of the refitted model, found here.** The model holds each input curve constant outside the range of its 16 calibration beats. The circuit does not stop there. 4.5 % of the DS1 beats and 3.2 % of the DS2 beats have at least one such input. If the curves are continued in a straight line instead, the error on the three beats falls from 6.5 to 3.6 µA rms, and the accuracy on triggered beats changes by −0.04 points in DS1 and −0.08 points in DS2 (−0.14 with the old weights). The effect is small, but the beats concerned are the unusual ones. It was decided before DS2 was opened that the constant version gives the headline and the other is reported beside it.

*Sources: `FX/chkcls.py`, `FX/t_ends.py`, `RES/refit_fit_v2.txt`, `RES/ends_v2_DS1.txt`, `RES/ends_DS2.txt`.*

**DS2.** Scored once on 28 December, after the check above, with the frozen new weights. The rule was that this result stays, whatever it is.

Table: DS2 before and after the retraining, refitted classifier model, all 49,579 beats (modelled)
| Quantity | Weights of 26 December | Retrained weights |
|---|--:|--:|
| Accuracy, nominal chip | 95.17 % | **95.14 %** |
| 95 % interval if other patients were drawn | 92.6 to 97.7 % | 91.3 to 98.2 % |
| Kappa / macro F1 of N, S, V, F | 0.753 / 0.669 | 0.732 / 0.648 |
| N recall / precision | 98.18 / 97.34 % | 98.97 / 96.37 % |
| S recall / precision | 51.69 / 72.53 % | **33.97** / 76.63 % |
| V recall / precision | 88.24 / 82.73 % | 86.87 / **88.97 %** |
| F recall / precision | 17.53 / 38.20 % | 18.56 / 47.68 % |
| Accuracy without record 232, triggered beats | 96.58 % | 97.18 % |
| S beats found in record 232 / in all others | 760 of 1,376 / 188 of 440 | 459 of 1,376 / 164 of 440 |
| Ten simulated chips, accuracy mean (SD) | 93.93 % (0.62) | **94.48 % (0.48)** |
| Ten simulated chips, worst | 92.98 % | **93.69 %** |
| Ten chips, S recall mean, range | 35 %, 7 to 86 % | 29 %, 9 to 79 % |
| Ten chips, V recall mean / V precision mean | 88.2 / 75.9 % | 86.2 / 84.3 % |

**What the retraining did.** For the *nominal* chip nothing was gained: the accuracy is the same within 0.03 points (864 decisions change), kappa and macro F1 are lower. For chips *with errors* it helped: all ten simulated chips became better, by 0.08 to 1.75 points and 0.55 on average, with the same random draws. This agrees with the choice on held-out DS1 patients, which was made by the mean over simulated chips and predicted +0.27 points. The mean chip is above the goal of 94 % again; three of the ten chips are at 93.7 to 94.2 %.

**What it costs.** S recall falls by 18 points. Of the 325 S beats lost, 301 belong to record 232, whose accuracy falls by 17 points. That record lies on the border between N and S (Section 23.1), so a small shift of the border moves hundreds of its beats. The other direction shows elsewhere: 14 records improve, 5 get worse, and V alarms are right 89 instead of 83 times out of 100.

**Which weights are the design.** The adoption rule used DS1 only and was fixed before; by that rule the retrained weights are adopted. Going back to the old weights *because* of the S recall seen on DS2 would be a choice made on the test set. If S matters more than accuracy, the right way is a class weighting chosen on DS1. The four complete-circuit runs were made with the old weights; they were not repeated, because the two netlists differ only in the programmed values (811 of 1,477 cells), not in any device or connection.

**DS2 beats on transistors.** A new sample was drawn for the new weights before the first simulation, by the method of Section 22.3: 8 ordinary beats per record and 110 close decisions (margin below 4.45 µA).

Table: Transistor classifier with the retrained weights, 286 DS2 beats, corrected netlist, typical corner
| Quantity | Weights of 26 December, their own sample | Retrained weights | Label |
|---|--:|--:|---|
| Ordinary beats, same class as the refitted model | 176 of 176 | **176 of 176** | Measured |
| Close decisions, same class | 108 of 110 | **104 of 110** | Measured |
| Right among the close ones, transistors / model | 47 / 47 (old model) | 54 / 53 | Measured |
| Accuracy | 95.17 % (94.67 to 95.67) | **95.19 % (95.00 to 95.37)** | Estimated |
| S recall / precision, triggered beats | 52.9 / 70.9 % | 33.1 (28.1 to 36.8) / 77.9 % | Estimated |
| V recall / precision, triggered beats | 89.7 / 81.2 % | 88.3 / 86.3 % | Estimated |
| Error of the class currents, common part removed | 0.42 µA rms | 0.54 µA rms | Measured |
| Energy per classification, weighted mean / largest | 6.92 / 9.67 nJ | 7.00 / 9.68 nJ | Measured |

The transistors confirm the model, including the lower S recall. The six beats that differ all have two class currents within 1.1 µA of each other. Thirteen doubtful runs were repeated with small time steps under the rule of Section 22.4: four had ended without a single high output line and now have one; the other nine kept their class. The narrower interval has a method reason as well as a good one: the refitted model predicts the transistors better, so less has to be corrected from the sample. The interval contains sampling error only. If every unseen disagreement (up to 2.1 % of the ordinary beats) were an additional error, the accuracy would be 93.2 %.

*Sources: `RES/scorev2_DS2.txt`, `RES/ds2_transistor_sample_v2.txt`, `RES/chkcls_DS2w.txt`, `FX/estw.py`, `RES/ds2_chips_v2.txt`, `RES/ds2_chips_refit.txt`.*

Sources: `FX/train2.py`, `FX/exp4.py`, `FX/sumexp4.py`, `FX/scorev2.py`, `FX/smpv2.py`; weights `RES/weights_v2.npz` (the weights of 26 December stay in `RES/weights.npz`).

### 22.10 Calibration of single chips (proposed)

The ten chips of Section 22.6 differ partly because device errors add a constant current to each class. Five cells can correct this part: the output bias cells of layer 2, one per class. **Proposed procedure:** the tester applies a few known feature voltages, measures the five class currents, compares their means with the design values and reprograms these five cells, twice. No new block is needed in the array, but the chip needs test access to the feature nodes and class currents and, like every weight, the programming circuit of Section 13.4.

Table: Calibration in the model (refitted model, weights of 28 December, 6,000 DS1 beats, 20 chips, the same draws in every line)
| ReRAM spread | Calibration | Accuracy, mean (SD) | Worst chip | S recall, range | V recall, range | Mean error of the class currents |
|---|---|--:|--:|--:|--:|--:|
| 3.87 µS | not calibrated | 95.77 % (0.29) | 95.12 % | 2 to 31 % | 69 to 94 % | 2.45 µA |
| 3.87 µS | 8 test inputs | 95.98 % (0.17) | 95.62 % | 6 to 29 % | 78 to 92 % | 0.99 µA |
| 3.87 µS | 64 test inputs | 95.93 % (0.19) | 95.37 % | 6 to 29 % | 73 to 91 % | 0.91 µA |
| 10 µS | not calibrated | 93.78 % (1.25) | 91.35 % | 0 to 66 % | 25 to 96 % | 5.55 µA |
| 10 µS | 64 test inputs | 94.25 % (1.11) | 91.27 % | 0 to 66 % | 17 to 96 % | 3.98 µA |

*Source: `FX/t_calib.py`, `RES/calib_v2_a.txt`, `RES/calib_v2_b.txt`. Training patients: read the differences.* With the assumed spread the calibration recovers about half of what the chip errors cost (without any chip error the model reaches 96.12 % on the same beats). The difference between 8 and 64 test inputs is not significant. With 10 µS it helps less, because one bias cell can move its class by 5.8 µA at most. For such a spread the network has to be trained with that spread as well.

**Status:** a calculation, not part of the design and not contained in any DS2 result.

### 22.11 Mismatch of the complete front end (29 December)

Six chips were simulated on transistors: both amplifiers, detector and extractor, final blocks, typical corner. Each of the 710 transistors got its own threshold error from the PDK mismatch model. Every chip first settled in its own quiet state and then processed the same normal beat of record 221 (**measured** in simulation).

Table: Six front ends with mismatch against the one without, same beat
| Quantity | Result |
|---|---|
| Beat found | 6 of 6 |
| FIRE, change | −0.1 to +0.1 ms |
| `go` after FIRE | 120.2 to 125.9 ms (121.5 without mismatch), spread 1.6 % |
| Front-end power | 11.1 to 11.8 nW |
| Change of F1, F2, F3, F4, rms | 0.8, 0.9, 3.1, 1.0 mV |
| Change of F5, F6, F7, F8, rms | 2.1, 1.3, **8.2**, 5.3 mV |

F7 changes most, because its sample lies on a slope: the timer spread explains part of it. The errors left after that are 0.7 to 6.4 mV rms. **For F3, F7 and F8 they are 3 to 21 times larger than the ten-chip score had assumed** (3.1, 6.4 and 5.3 mV instead of 1.0, 0.3 and 1.5 mV). The score was therefore repeated with the measured values, same ten chips, same frozen weights:

Table: Ten simulated chips, DS2, retrained weights (**modelled**)
| Errors of the features | Accuracy, mean (worst) | S recall, mean and range | V recall, mean and range |
|---|--:|--:|--:|
| As assumed on 28 December | 94.48 % (93.69) | 28.9 %, 9 to 79 % | 86.2 %, 78 to 89 % |
| **As measured on six chips** | **94.48 % (93.70)** | 29.1 %, 8 to 81 % | 86.2 %, 79 to 89 % |

Nothing changes, because these three features span hundreds of millivolts. *Limits:* six chips give the spread only within about ±30 %, one beat cannot separate an offset from a gain error, and corners were not combined with mismatch. *Source: `FX/mmfe.py`, `FX/mmsum.py`, `RES/mmsum6.txt`, `RES/ds2_chips_v2_mm.txt`.*

## Chapter 19. Energy and power

### 19.1 Method

Energy is $E=\int V\,i\,dt$ at the 1.8 V input. Two numbers describe the system:

- $P_0$ = 14.75 nW, the power of everything except the classification, clock and converter losses included. **Measured** 14.6 nW without classifier (one second of ECG), plus 0.15 nW for the sleeping classifier.
- $E_{cls}$, the energy of one classification above $P_0$.

$$ E_{beat}=P_0\cdot RR+E_{cls} $$

$E_{cls}$ depends on the beat, because larger features and hidden voltages draw more current. A small regression on 48 DS1 beats with four inputs predicts it; its error on the 286 DS2 beats is 0.16 nJ rms (`FX/efit.py`, `RES/trig/efit_new.txt`).

### 19.2 Results

Table: Energy on DS2, typical corner
| Quantity | Value | Label |
|---|--:|---|
| Mean per annotated beat | 18.76 nJ | Calculated |
| Median | 17.96 nJ | Calculated |
| 1 to 99 % of beats | 13.0 to 31.9 nJ | Calculated |
| Largest (a pause of several seconds) | 95.1 nJ | Calculated |
| Classification, model over all beats | 6.97 nJ mean, 10.08 max | Calculated from fit |
| Classification, 286 transistor runs | 6.90 nJ mean (weighted), 9.68 max | Measured |
| Classification, 4 complete runs | 6.77 / 7.13 / 7.60 / 7.61 nJ | Measured |
| Recording time | 11.01 hours, 930 µJ in total | Calculated |
| Average power | 23.5 nW | Calculated |

![Energy per beat over all DS2 beats](../figures/energy_per_beat.png)

![Breakdown of the energy of an average beat](../figures/energy_breakdown.png)

Table: Where the energy of an average beat goes (RR 0.80 s)
| Part | Power from | Energy | Share | Label |
|---|---|--:|--:|---|
| Front end at 0.88 V: amplifiers, detector, extractor, reference | 10.7 nW | 8.5 nJ | 46 % | Measured power |
| Converter loss including its clock | 3.9 nW | 3.1 nJ | 17 % | Measured power |
| Sleeping classifier | 0.15 nW | 0.1 nJ | 1 % | Measured |
| Classification | – | 7.0 nJ | 37 % | Measured and fitted |
| **Sum** | | **18.8 nJ** | | |

### 19.3 What is and is not included

Table: Accounting check
| Item | Included? | Remark |
|---|---|---|
| Both amplifiers, detector, extractor | Yes | |
| Current reference, detector bias cell | Yes | |
| 0.88 V converter, its clock and start-up branch | Yes | |
| Classifier: conditioning, arrays, decision, sequencer, latches | Yes | |
| Idle time between beats | Yes | Through $P_0\cdot RR$, with the real interval of every beat |
| Beat rate | Yes | Real rhythm of DS2, mean RR 0.7993 s = 75 beats per minute |
| False triggers | Negligible | 126 of 49,558, about 0.3 % more classifications (not added) |
| First 3 s and power-up | **No** | |
| Programming of the ReRAM | **No** | |
| Any receiver of the class lines, radio, display | **No** | |
| Electrode drive, input protection | **No** | Not designed |
| Wiring load beyond estimates | Partly | 152 estimated capacitors |

### 19.4 Checks

- **Beat rate.** At 60 beats per minute the energy is 14.75 + 7.0 = 21.7 nJ per beat, at 120 it is 14.4 nJ (**calculated**). *Energy per beat* therefore looks better for a fast heart, while *power* rises. For comparisons, both numbers and the rate must be given.
- **Consistency.** 930 µJ / 11.01 h = 23.5 nW. 23.5 nW × 0.80 s = 18.8 nJ. Both agree.
- **Goal of 30 nJ.** 1.84 % of beats are above it, all with long intervals. 27.1 % are above 20 nJ.

### 19.5 Corners

Table: Energy in the corners, final blocks
| | Slow, 1.71 V | Typical | Fast, 45 °C, 1.98 V |
|---|--:|--:|--:|
| Front end before the converter (measured) | 11.4 to 11.5 nW | 11.4 to 11.5 nW | 17.1 to 17.5 nW |
| Converter, efficiency at the load of its run (measured) | 82.3 % at 11.3 nW | 74.7 % at 10.9 nW | 63.3 % at 23.2 nW |
| Power from the 1.8 V input (calculated) | 13.9 nW | 15.2 nW | about 30.5 nW |
| Classification (measured) | 4.6 to 5.8 nJ | 7.0 nJ mean | 13.1 nJ mean |
| Beat of 0.80 s (calculated) | **about 16 nJ** | **about 19 nJ** | **about 37 nJ** |

*The converter runs use the trimmed bias code of each corner. An earlier fast run used the untrimmed code: its clock ran at 2,155 instead of 1,945 Hz. In the fast corner the converter takes about 13 nW for itself, whatever the load; its efficiency at the real load of 17.3 nW is therefore only about 57 %.*

**The fast corner misses the goal of 20 to 30 nJ.** The project owner accepted 13.1 nJ for the classification on condition that the total stays within 20 to 30 nJ. It does not: about 24 nJ come from the front end with its converter alone. This corner combines fast silicon, +10 % supply and 45 °C. The cheapest remedy would be a slower converter clock for fast chips (*proposed, not designed*).

*Source: `FX/log10/conv10_ss4.txt`, `conv10_tt.txt`, `conv10_ff.txt`; front-end power from the corner windows.*

### 19.6 Limits of the energy claim

No layout extraction of the whole system, no silicon, no leakage statistics. Leakage at 45 °C in the fast corner is modelled by the PDK only. A paper should write: *"simulated energy of 18.8 nJ per beat at the typical corner, from the 1.8 V input, including bias, converter and idle power, excluding start-up"*.

## Appendix H. Script and testbench inventory

Table: Scripts in `FX/`
| Script | Purpose (from the first lines of the file, shortened) |
|---|---|
| `allbeats.py` | Every annotated beat of a patient set through the calibrated model of the chip, record by record, as the chip would see it |
| `amp.py` | Physical model of the frontend amplifier fe9 |
| `anamono.py` | reads the complete-system single runs (mono.py) and checks them against the model and the transistor bench |
| `area.py` | silicon area of the complete netlist by block, before layout |
| `cache_amp.py` | (no description in the file; helper or early test) |
| `calsample.py` | DS1 beats for calibrating the classifier model |
| `cellcurve.py` | DC current of one programmed 1T1R cell (row to column) over row voltage and conductance, transistor against net.lin3 |
| `chips2.py` | the ten simulated chips of score\_chips.py (same random draws, own detector each) with the refitted classifier model and the … |
| `chkcls.py` | refitted classifier model against transistor runs it has not seen |
| `chkrun.py` | sanity of front-end runs |
| `clscor.py` | the classifier in the corner of its front end |
| `clscorcmp.py` | corner model of the classifier against the transistors, on the front-end windows with the final blocks (clscor.py, TAG=\_v10) |
| `clsfast.py` | full transistor classifier (1477 ReRAM cells, sequencer, regulator-free supply) on many beats in one simulator process |
| `clsmodel.py` | refitted model of the transistor classifier (netlist of 28 December, typical corner) |
| `clsys.py` | classifier\_v2 with its input stage adapted to the switched-capacitor features (the crossbars, neurons, WTA and sequencer are … |
| `cmp.py` | (no description in the file; helper or early test) |
| `cmp_e2e.py` | features left by the transistor front end (e2e.py front) against the calibrated twin for the same beats, mV. |
| `cmp_mc.py` | spread of the extractor over mismatch chips and corners, same beat |
| `cmp_sys.py` | features left by the transistor chain with the real detector (e2e.py front, TRIG=first) against the twin |
| `cmpclass.py` | recall and precision per class of the transistor classifier on DS2 |
| `cmpfx.py` | transistor feature extractor against the twin on the same window |
| `cmpnet.py` | the same random DS2 beats through the transistor classifier before (27 Dec) and after (28 Dec) the correction of the netlist |
| `cormodel.py` | DS2 with the frozen weights when every chip sits in a slow or fast corner |
| `corner.py` | the front end in the slow and fast corners, transistor level |
| `cornercls.py` | classifier model with the two corner effects of the input stage |
| `cornersmp.py` | the 16 DS1 calibration beats as the front end of a slow or fast corner would deliver them |
| `corpairs.py` | gain, shift and scatter of the front end in each corner from the corner.py windows with the final blocks (circuit minus model … |
| `corscore.py` | DS2 in the slow or fast corner with the refitted classifier model of that corner (clsmodel\_<co>.npz from DS1 beats) |
| `curerr.py` | what the measured error of the class currents (transistors minus model, no annotation used) does to every DS2 beat, for the … |
| `det.py` | the detector team's R-peak detector (snapshot of 25 December) in this folder's netlists |
| `e2e.py` | End to end, transistor level |
| `efit.py` | energy per classification from what the model knows of a beat, fitted on DS1 transistor beats, checked on DS2 transistor beats |
| `est.py` | transistor-level DS2 accuracy from the random sample (sample.py, clsfast.py, recheck.py) |
| `estw.py` | transistor-level DS2 accuracy and class results of the retrained weights (weights\_v2) from their own random sample (smpv2.py, … |
| `exp1.py` | which feature definitions? held-out DS1 patients (4 folds x partitions), chip twin of the classifier with all its errors |
| `exp2.py` | feature-extractor variants, scored on held-out DS1 patients |
| `exp3.py` | real R-peak triggers |
| `exp4.py` | held-out DS1 patients (4 folds) |
| `exp5.py` | does class weighting find more S and F beats? held-out DS1 patients only (4 folds x partitions), refitted circuit model, 6 … |
| `exp6.py` | network size and need for every feature, judged on held-out DS1 patients only (4 folds x partitions |
| `exp7.py` | issue O1 |
| `exp8.py` | the same network and training on other feature sets |
| `export.py` | writes the complete system as one netlist, spice/ecg\_system.spice |
| `export_v10.py` | the complete system of 29 December |
| `fe2.py` | second lead's amplifier |
| `fitamp.py` | (no description in the file; helper or early test) |
| `fitamp2.py` | fit of the amplifier model (stray input capacitance, feedback capacitor, bandwidth) to the transistor end-to-end runs, both leads |
| `fitamp3.py` | lead-1 amplifier model with the gain-114 capacitors (130 um in, 6 um feedback), fitted to the detector team's joint transistor … |
| `fitcls.py` | fits clsmodel.py stage by stage on the probe runs of the 16 calibration beats (DS1c) |
| `fitfol.py` | refit of the follower of each lead in the twin on the transistor end-to-end runs (real amplifiers, final capacitors) |
| `fithp.py` | (no description in the file; helper or early test) |
| `ftwin.py` | Behavioural twin of the feature extractor |
| `full.py` | the exported netlist itself (spice/ecg\_system.spice), one beat |
| `full2cls.py` | hands the hold-capacitor voltages of a full.py run (front end on its own converter) to the transistor classifier |
| `fx.py` | SPICE side |
| `fxckt.py` | Transistor netlist of the switched-capacitor feature extractor |
| `halver.py` | 1.8 V -> ~0.88 V switched-capacitor converter for the front end |
| `jit.py` | solver quality of front-end runs |
| `leadin.py` | electrode amplifier + R-peak detector alone in a corner, started several beats earlier, so that threshold and held peak are … |
| `look.py` | (no description in the file; helper or early test) |
| `look_conv.py` | (no description in the file; helper or early test) |
| `look_full.py` | (no description in the file; helper or early test) |
| `look_sys.py` | detector signals of a system run around given times |
| `mkfe.py` | builds results/smp\_FE.npz |
| `mmfe.py` | own random threshold shift for every single transistor of a netlist, hierarchy and node names unchanged |
| `mmsum.py` | front end with mismatch (corner.py, MM=1..) |
| `mono.py` | THE COMPLETE SYSTEM IN ONE SIMULATION |
| `net_stats.py` | scores without torch |
| `perrec.py` | which patients gain or lose between two trigger choices (held-out DS1 predictions kept by exp3.py) |
| `pexdiff.py` | drawn front end against the schematic one, same beats |
| `pick.py` | random beats for transistor-level runs, a few per class N S V F, from different patients where possible (no look at any result) |
| `pick22.py` | one random annotated beat from every record of a set (seed fixed beforehand, no look at any result), as a window for the … |
| `pick_sys.py` | start time and length for a system run of the beat that begins near the annotated peak R |
| `plot_e2e.py` | one real beat pair (record 208, 2 beats) through the transistor-level chain |
| `plot_mono.py` | figure of the four complete-system single runs (mono.py) |
| `plt.py` | (no description in the file; helper or early test) |
| `probecls.py` | transistor classifier on DS1 beats with the inner nodes recorded at the decision (row voltages, column nodes, 64 neuron … |
| `recheck.py` | repeats with fine time steps every transistor beat whose class lines are not beyond doubt |
| `report_all.py` | final figures for a complete patient set, every beat |
| `rho.py` | final model features (as the circuit makes them) against the Python reference features (DS1) |
| `sample.py` | which beats go through the transistor classifier |
| `sc.py` | Twin of the switched-capacitor feature extractor |
| `score.py` | DS2 (22 patients never used for training or for choosing the extractor) with the frozen weights |
| `score_chips.py` | DS2 with the frozen weights on simulated chips |
| `scorecls.py` | every beat of a patient set through the refitted classifier model, weights frozen as trained on 26 December |
| `scorev2.py` | every beat of a patient set through the refitted classifier model |
| `sel_ds1.py` | issue O5 |
| `smpv2.py` | beats for the transistor check of the retrained weights, drawn before any is simulated |
| `stageerr.py` | which stage of the classifier makes the class currents differ from the model |
| `sum_sys.py` | table of all full-chain transistor beats with the real detector (runsys.sh, runcls\_sys.sh, cmp\_sys.py) -> results/sys\_table.txt |
| `sumexp.py` | table of all exp3.py results, averaged over the partitions they have in common |
| `sumexp4.py` | held-out DS1 comparison of exp4.py, folds of a partition pooled |
| `t_calib.py` | calibration per chip, simulated |
| `t_chip.py` | FIRE of the transistor chain against the detector team's model time (without our constant T\_CHIP), per front-end run |
| `t_clscmp.py` | where the drawn classifier differs from the schematic |
| `t_clscorner.py` | why does the classifier answer differently in a corner? the same held feature voltages with one condition changed at a time |
| `t_clspex.py` | the whole classifier as drawn (cls10 |
| `t_code2.py` | current of the real bias reference for all 16 trim codes at a corner and at the supply the converter really delivers there … |
| `t_conv.py` | power converter complete and unforced |
| `t_delay.py` | what a constant delay of FIRE costs |
| `t_detset.py` | settled voltages of every internal node of the R-peak detector and its bias cell with a quiet input (operating point), used as … |
| `t_div.py` | start-up divider alone |
| `t_drawnscore.py` | what the wiring of the drawn classifier costs over all beats |
| `t_ends.py` | what the classifier model does with inputs outside the range of its 16 calibration beats |
| `t_fe.py` | front-end amplifier of the frontend team (fe9) on real ECG, against the linear twin |
| `t_fx.py` | feature extractor alone (transistors) on real ECG |
| `t_icnodes.py` | do all start values of the complete bench (results/trig/dry.spice) belong to nodes of the exported netlist? |
| `t_idle.py` | standby current of the complete classifier (go low), 1.8 V and 0.88 V applied at t = 0. |
| `t_if.py` | what the classifier's wake-up does to the floating feature nodes (4-column classifier, real hold capacitors) |
| `t_kick.py` | wake-up of the classifier's input stage alone (arrays, neurons and decision left out |
| `t_latetrig.py` | how many beats get a late or no first trigger when the detector's gate comparator sees the signal lower and smaller, as … |
| `t_leak.py` | off-state and on-state currents of the switch candidates (source at Vs, drain 0.3 V higher) |
| `t_lvt.py` | P-wave memory switch (fswb, 4/0.5) with the normal or the low-threshold NFET |
| `t_mirror.py` | currents set by the shared mirror (DC), old small devices against the enlarged ones |
| `t_miss.py` | triggers against annotated beats |
| `t_mmts.py` | are the feature changes of the mismatch chips explained by their timer speed? The model evaluates the same beat (record 221) … |
| `t_neuoff.py` | output shift of the transistor neuron for a small input offset, against the total conductance on its column |
| `t_noise.py` | thermal and flicker noise of the classifier blocks (typical corner, 37 C, 1 Hz to 1 GHz), each with its real load |
| `t_noise_fe.py` | noise of the extractor (issue O11), typical corner, 37 C |
| `t_pr.py` | pseudo-resistor I-V (two back-to-back diode PFETs, L=10 W=0.42, as in fe9) and follower / OTA curves of the frontend amplifier |
| `t_quick.py` | (no description in the file; helper or early test) |
| `t_race.py` | token ring of the P-wave memory over 24 clocks of 2 ms, driven through the real clock gates |
| `t_rails.py` | supply rails inside the drawn classifier (cls11) |
| `t_refcode.py` | front-end bias voltage against the 16 trim codes of the team's bias reference (typical corner, converter output voltage) |
| `t_refset.py` | settled internal voltages of the bias reference at the converter's output voltage, started from zero |
| `t_ring.py` | P-wave memory clock and token ring of the extractor alone, at the corner's own supply and bias |
| `t_ripple.py` | does the converter's ripple trigger the R-peak detector? the detector alone, driven by the supply, bias line and lead-1 … |
| `t_robust2.py` | what the chip tolerates, with the refitted classifier model (repeat of classifier\_v2/t\_robust.py) |
| `t_rsup.py` | how much resistance the 1.8 V line and the ground of the classifier may have (issue O13) |
| `t_spread.py` | accuracy against the ReRAM spread, refitted classifier model, 6000 random DS1 beats, 20 chips per line with all other chip … |
| `t_start.py` | front end (both amplifiers, detector, extractor) from zero volts |
| `t_sw.py` | sampling switch of the extractor |
| `t_tol.py` | (no description in the file; helper or early test) |
| `t_trig.py` | FIRE edges of the joint transistor runs against the detector team's model times (both from the start of the record), ms |
| `t_var.py` | (no description in the file; helper or early test) |
| `t_wake.py` | cost of the supply-dependent wake-up shift of the feature pins (classifier start), DS1 only, frozen weights |
| `t_wakecheck.py` | does the model with pin shift, moved reference and bias factor give the transistor classifier's answers, beat by beat? Uses … |
| `t_wire.py` | fixed gain loss of the features by the wiring of the drawn extractor (../layout, coup.py) with the frozen weights, on DS1 only |
| `t_wirer.py` | voltage drop in the wires of the two ReRAM arrays, from the drawn geometry (layout/genarr.py), and what it does to currents … |
| `t_wtadbg.py` | inside the decision circuit of the drawn classifier |
| `table.py` | table of the transistor-level end-to-end beats |
| `tol.py` | how the final weights react to errors of the feature extractor (no retraining |
| `train.py` | Final weights for the analog features |
| `train2.py` | retraining with the refitted transistor model (clsmodel.py) |
| `train_guard.py` | retraining with proof that no DS2 file is opened |
| `trigchips.py` | trigger times of simulated chips |

Table: Scripts in `CL/`
| Script | Purpose (from the first lines of the file, shortened) |
|---|---|
| `abs_test.py` | F3 and F4 were defined without sign in the original feature study |
| `anal.py` | (no description in the file; helper or early test) |
| `cells.py` | Transistor cells of the classifier |
| `chip.py` | Netlist generator for the whole classifier, SKY130 devices only |
| `data.py` | Features for the classifier |
| `diag_ds2.py` | Diagnosis only (not used to choose anything) |
| `ds2_chips.py` | Frozen weights on DS2, simulated chips |
| `exp_cp.py` | class weighting |
| `exp_diff.py` | Layer 2 as in the block diagram (differential, 650 cells) against the single positive array used here (325 cells) |
| `exp_scale.py` | Why is v2 below the software MLP? Held-out DS1 patients, 4 folds |
| `export.py` | write the final netlist (classifier + sequencer + 0.9 V regulator) to classifier\_v2.spice |
| `f4_variants.py` | F4 is the one circuit feature that clearly costs accuracy |
| `feat_swap.py` | Which feature definitions separate the old 96 % (software-style features) from the circuit features? Plain software MLP … |
| `final_train.py` | Final weights |
| `ldo.py` | 0.9 V regulator for the frontend from the 1.8 V supply |
| `net.py` | Behavioural twin of the chip, differentiable, in volts and amps, with the same elements as the netlist |
| `net_fast.py` | Behavioural twin of the chip, differentiable, in volts and amps, with the same elements as the netlist |
| `rect_effect.py` | does the real shape of the rectifier (rounded tip, offsets |
| `ref_mlp.py` | Reference |
| `reram.py` | SKY130 ReRAM cell for ngspice, from sky130\_fd\_pr\_reram\_\_reram\_cell.va (same equations and constants) |
| `robust_ds2.py` | The frozen recipe repeated |
| `sc.py` | 1.8 V -> ~0.89 V switched-capacitor halver for the frontend, SKY130 devices only |
| `score_ds2.py` | Score of the frozen weights (results/weights.npz) on DS2. DS2 was scored once with the first weights (results/v2\_sd\_scaling), … |
| `score_ds2_x15.py` | DS2 chip-to-chip spread with the circuit errors scaled x1.5, because transistor-level mismatch runs show larger errors than … |
| `sp.py` | ngspice helpers |
| `t_amp.py` | (no description in the file; helper or early test) |
| `t_blocks.py` | bias start-up, layer-2 sink and winner-take-all, per corner |
| `t_full.py` | Whole classifier, transistor level, real beats |
| `t_latch.py` | output latch |
| `t_mc.py` | Monte Carlo on the behavioural twin |
| `t_mccheck.py` | are the current errors the model draws (ReRAM spread excluded) as large as those in the transistor-level mismatch runs? |
| `t_prog.py` | Can the cell be SET, RESET and tuned to a target through the high-voltage access transistor? Dynamic model, 1 us pulses |
| `t_rect.py` | rectified input channel (F4) |
| `t_ref.py` | two-transistor reference |
| `t_reram.py` | (no description in the file; helper or early test) |
| `t_robust.py` | What the trained chip tolerates (DS1 sample, twin, every normal chip-to-chip error also on |
| `t_scpower.py` | power stage of the converter (sc.py) with an outside clock, so that tight solver tolerances are affordable |
| `t_seq.py` | power sequencer |
| `t_sink.py` | layer-2 output stage at high class current |
| `t_slim.py` | shared-model extraction (sp.slim) against the untouched PDK wrappers |
| `t_sys.py` | the system as used |
| `t_timing.py` | frozen weights when the R-peak trigger is late or jitters (DS1 |
| `t_wta.py` | decision circuit alone |
| `train.py` | Hardware-aware training of the 8-64-5 classifier |

Table: Scripts in `LAY/`
| Script | Purpose (from the first lines of the file, shortened) |
|---|---|
| `_qs.py` | fast connectivity check of a .mag drawing without Magic |
| `antenna.py` | antenna rule on the drawing (Magic's own command reported nothing even for a layout made wrong on purpose) |
| `assemble.py` | the feature extractor drawn as an assembly (second drawing) |
| `assemble_cls.py` | the classifier drawn as an assembly |
| `assemble_core.py` | the connected core of the chip |
| `assemble_shift.py` | copy one drawing into another, mirrored or not (from assemble.py) |
| `cmpwire.py` | wiring load of the feature capacitors and delay nodes |
| `complete.py` | independent check of the drawings |
| `coup.py` | wiring on the storage nodes of a block |
| `couple.py` | coupling from switching lines onto quiet analog nodes in an extracted block, largest first, and as millivolts on the quiet … |
| `flatcheck.py` | quick connectivity check of the assembled core without Magic |
| `floorplan.py` | picture of the drawn and connected core (assemble\_core.py) |
| `genarr.py` | ReRAM crossbar with one 5 V access transistor per cell (w 3, l 0.5), from the cells of the netlist |
| `genlay.py` | draws a block of spice/ecg\_system.spice as SKY130 layout (Magic .mag) and writes the schematic for LVS. How |
| `pex.py` | extracted netlist of a block for ngspice |
| `pinreach.py` | which way out has every pin of a block? The metal 3 line under the pin label is extended to the upper or lower edge of the block |
| `quickshort.py` | fast connectivity check of a .mag drawing without Magic |
| `shot.py` | (no description in the file; helper or early test) |
| `sys_cls.py` | the whole classifier as drawn (cls10 |
| `sys_pex.py` | puts the extracted blocks (devices as drawn + wiring capacitance) into a system netlist |
| `t_cls.py` | classifier with extracted decision circuit and array wiring against the schematic, on DS1 beats that were already run as … |
| `t_elec.py` | drawn amplifiers (extracted wiring) behind real electrodes |
| `t_esd.py` | pad protection on the electrode inputs (issue O14) |
| `t_pex.py` | blocks with their extracted wiring against the schematic |

## Appendix I. Commands

All commands run in `experiments/Complete_imp/feature_extractor/`. `TRIG=first` selects the real detector without noise for transistor work; the default `n11_first` includes noise and is used for training and scoring.

Table: How to reproduce the main results
| Result | Command | Time | Output |
|---|---|---|---|
| Train final weights | `python train.py` | minutes | `RES/weights.npz` |
| Same, with lock | `python train_guard.py` | minutes | `RES/train_audit.txt` |
| Write the netlist | `python export.py` | seconds | `NET` |
| Score all DS2 beats | `python allbeats.py DS2`, then `python report_all.py DS2` | minutes | `RES/ds2_full_report.txt` |
| Ten chips | `python trigchips.py`, `python score_chips.py` | an hour | `RES/ds2_real_trigger_chips.txt` |
| Draw the beat sample | `python sample.py` | seconds | `RES/smp_DS2.npz` |
| Simulate the sample | `./runcls_all.sh DS2 3` | about 2 hours | `RES/cls_DS2_*.npz` |
| Evaluate the sample | `python recheck.py`, `python est.py` | minutes | `RES/ds2_transistor_sample.txt` |
| Front-end windows | `./runsys.sh list 6` | hours | `RES/trig/` |
| Complete system | `./runmono.sh`, `python anamono.py` | 9 to 11 hours | `RES/mono_final.txt` |
| Corners | `./runcorner.sh`, `python cormodel.py` | hours | `RES/trig/cormodel_*.txt` |
| Figures of this document | `python tools/figs_data.py` and others in `REF/` | minutes | `REF/figures/` |

*Exact arguments are in the first lines of each script. Before a run, check that no old output file exists: some scripts skip existing results.*

## Appendix J. Measurement scripts

Table: Which script extracts which quantity
| Quantity | Script | Method |
|---|---|---|
| Feature voltage | `FX/cmp_sys.py`, `FX/anamono.py` | node voltage minus `vcm` at `go` |
| Trigger time | `FX/t_chip.py`, `FX/t_trig.py` | crossing of half the supply on FIRE |
| Delay | `LAY/t_pex.py dly`, `FX/t_fx.py` | same on the delay outputs |
| Class | `FX/clsfast.py` | the only line above 0.9 V after the strobe |
| Classification energy | `FX/clsfast.py`, `FX/anamono.py` | integral of the supply current times 1.8 V, minus idle |
| Idle power | `FX/anamono.py`, `FX/look_full.py` | mean over whole converter cycles before `go` |
| Amplifier gain | `LAY/t_pex.py fe` | sine of 0.5 mV, least-squares fit |
| Accuracy, recall | `FX/report_all.py` | comparison with annotations, missed beats wrong |

## Appendix K. Simulator options

```
* front end (fx.py), default
.option gmin=1e-16 reltol=1e-4 abstol=1e-14 vntol=1e-6 chgtol=2e-17 trtol=20
+       itl1=1000 itl4=200 method=gear klu cshunt=1e-15
* corner windows: abstol=1e-13 chgtol=1e-15 trtol=5, largest step 30 us
```

Library: SKY130 PDK `sky130.lib.spice`, sections `tt`, `ss`, `ff`. MIM capacitors use a version without the 0.1 mΩ series resistor. Runs with `chgtol=1e-14` must not be used (Section 23.15).

