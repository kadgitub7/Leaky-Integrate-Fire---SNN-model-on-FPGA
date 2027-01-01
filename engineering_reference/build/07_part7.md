# Part VII. Verification and experimental results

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
| **Complete netlist** | Everything together | `FX/mono.py` | tt (4 beats), ss and ff (1 beat each), 37 °C, 0.15 s | 6 beats | 6/6 as model, 5/6 as annotated | one beat each |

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

This chapter describes the **final weights** (retrained on DS1 on 28 December, Section 22.9) with the refitted classifier model (Section 22.8). DS2 was scored once with them; the tables evaluate the stored answers (`FX/report_v2.py`, `RES/report_v2.json`). The weights of 26 December are compared in Section 21.2.

### 21.1 Overall

Table: DS2 result of the nominal chip (modelled)
| Quantity | Value |
|---|--:|
| Records / beats scored | 22 / 49,579 |
| Accuracy | **95.14 %** |
| Interval from drawing patients again (95 %) | 90.9 to 97.9 % |
| Mean / median over records | 95.04 / 98.11 % |
| Cohen's kappa | 0.732 |
| j-kappa | 73.2 % |
| Mean F1 of N, S, V, F | 0.648 |
| Answer "always N" for comparison | 89.02 % |

**Why the interval is so wide.** Beats of one patient are not independent. The relevant sample size is 22 patients, not 49,579 beats. The interval was obtained by drawing 22 records with replacement many times.

### 21.2 Classes

Table: Results per class, %
| Class | Beats | Correct | Recall | Precision | Specificity | F1 |
|---|--:|--:|--:|--:|--:|--:|
| N | 44,137 | 43,684 | 98.97 | 96.37 | 69.74 | 97.65 |
| S | 1,834 | 623 | **33.97** | 76.63 | 99.60 | 47.07 |
| V | 3,213 | 2,791 | 86.87 | 88.97 | 99.25 | 87.91 |
| F | 388 | 72 | **18.56** | 47.68 | 99.84 | 26.72 |
| Q | 7 | 0 | 0 | – | – | – |

Definitions: recall = found beats of the class / all beats of the class (also called sensitivity). Precision = correct answers of the class / all answers of the class (positive predictivity). Specificity = beats of other classes not called this class. F1 is the harmonic mean of recall and precision.

![Recall, precision and F1 per class](../figures/per_class.png)

![Confusion matrix of DS2. Each row is a true class](../figures/confusion_matrix.png)

Table: Confusion matrix in beats
| Annotated ↓ / answer → | N | S | V | F | Q | none |
|---|--:|--:|--:|--:|--:|--:|
| N | 43,684 | 175 | 171 | 37 | 0 | 70 |
| S | 1,137 | 623 | 55 | 1 | 0 | 18 |
| V | 314 | 15 | 2,791 | 41 | 0 | 52 |
| F | 191 | 0 | 119 | 72 | 0 | 6 |
| Q | 5 | 0 | 1 | 0 | 0 | 1 |

**What the errors are.** 2,409 beats are wrong. 1,137 of them, almost half, are S beats called N. The V class is found well. If V beats are the clinical target, 9.8 % are called N, 1.6 % are missed by the trigger, and the rest go to S or F.

Table: The same beats with earlier weights and models (history), %
| Weights, classifier model | Accuracy | N recall | S recall | V recall | F recall |
|---|--:|--:|--:|--:|--:|
| 26 December, first model | 95.17 | 98.91 | 36.37 | 86.80 | 18.81 |
| 26 December, refitted model | 95.17 | 98.18 | 51.69 | 88.24 | 17.53 |
| **Final weights, refitted model** | **95.14** | 98.97 | 33.97 | 86.87 | 18.56 |

### 21.3 Records

![Accuracy per record](../figures/per_record.png)

Table: Results per DS2 record (recall in %, – where the class does not occur)
| Record | Beats | Accuracy | N | S | V | F | Missed | False | nJ/beat |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 100 | 2,266 | 99.07 | 100.0 | 36.4 | 100.0 | – | 0 | 0 | 19.14 |
| 103 | 2,079 | 99.76 | 99.9 | 0.0 | – | – | 0 | 0 | 20.39 |
| 105 | 2,566 | 96.30 | 96.7 | – | 80.5 | – | 17 | 94 | 17.56 |
| 111 | 2,119 | 99.72 | 99.8 | – | 0.0 | – | 4 | 1 | 19.96 |
| 113 | 1,789 | 99.72 | 100.0 | 16.7 | – | – | 0 | 0 | 22.70 |
| 117 | 1,529 | 99.87 | 99.9 | 100.0 | – | – | 0 | 1 | 25.06 |
| 121 | 1,858 | 99.78 | 99.8 | 0.0 | 100.0 | – | 2 | 1 | 21.76 |
| 123 | 1,513 | 98.81 | 98.8 | – | 100.0 | – | 0 | 1 | 25.59 |
| 200 | 2,594 | 95.30 | 99.9 | 0.0 | 89.3 | 0.0 | 1 | 2 | 18.28 |
| 202 | 2,132 | 97.42 | 99.8 | 25.5 | 52.6 | 0.0 | 13 | 2 | 20.09 |
| 210 | 2,642 | 95.69 | 99.4 | 0.0 | 64.9 | 0.0 | 62 | 4 | 17.72 |
| 212 | 2,741 | 99.96 | 100.0 | – | – | – | 0 | 0 | 17.20 |
| 213 | 3,242 | 88.96 | 98.7 | 0.0 | 97.3 | 19.6 | 3 | 0 | 15.88 |
| 214 | 2,256 | 98.23 | 98.4 | – | 97.7 | 0.0 | 3 | 2 | 19.63 |
| 219 | 2,149 | 95.21 | 95.4 | 14.3 | 100.0 | 0.0 | 0 | 0 | 20.17 |
| 221 | 2,421 | 99.79 | 100.0 | – | 99.0 | – | 3 | 0 | 18.59 |
| 222 | 2,477 | 93.90 | 96.6 | 64.6 | – | – | 22 | 1 | 18.32 |
| 228 | 2,047 | 98.14 | 98.6 | 0.0 | 96.7 | – | 11 | 15 | 20.76 |
| 231 | 1,566 | 97.06 | 97.1 | 0.0 | 100.0 | – | 0 | 0 | 24.88 |
| 232 | 1,775 | 48.06 | 99.5 | 33.3 | – | – | 4 | 2 | 23.09 |
| 233 | 3,071 | 92.02 | 99.6 | 0.0 | 73.6 | 9.1 | 1 | 0 | 16.73 |
| 234 | 2,747 | 98.07 | 99.9 | 0.0 | 66.7 | – | 1 | 0 | 17.00 |

**Five records explain most errors.** 232 (922 errors), 213 (358), 233 (245), 222 (151) and 200 (122) make 1,798 of 2,409. Without record 232 the accuracy is 96.89 %.

### 21.4 Missed and false triggers

Of 147 missed beats 62 are in record 210 (atrial fibrillation with small V beats), 22 in 222, 17 in 105 (electrode motion). Of 126 false triggers 94 are in record 105. Missed beats are counted as errors. False triggers produce an answer where no beat is; they are reported but not counted in the accuracy.

![Time from the annotated R peak to the stored answer, all DS2 beats with a trigger](../figures/latency.png){w=5.2}

The answer comes 125.1 ms (median) after the annotated R peak; 98 % of the answers come between 81.2 and 130.0 ms, the latest after 266.1 ms (**modelled**). No answer came later than the next trigger. Early answers belong to beats whose QRS fires on its first peak.

### 21.5 What the result means

- For **V beats** the system is useful: 87 % found, 89 % of the alarms right.
- For **S beats** it is not reliable: two of three are missed. A patient with frequent atrial premature beats would be reported mostly as normal.
- For **F beats** it is not usable. F1 is 27 %.
- Accuracy is dominated by N. It must never be quoted without the class table.

Without class weighting this was to be expected (Section 6.5). It is a decision that can be reversed: the weights are programmable. No hardware change is needed to retrain for higher S recall at the price of more false alarms.

### 21.6 Four accuracies

![Accuracy at four levels of evidence](../figures/evidence_accuracy.png)

Table: What the four numbers prove
| Number | What was done | It shows | It cannot show |
|---|---|---|---|
| **95.14 %** | Nominal circuit model, all 49,579 DS2 beats | Performance over all patients and rhythms if the chip is nominal and the model right | Errors the model does not contain; spread between chips |
| **95.19 %** (95.00 to 95.37) | 286 random beats with the classifier on transistors, extrapolated with weights | The classifier model is not optimistic; its few differences go both ways | Front-end errors: the input voltages came from the model. The interval contains sampling error only |
| **94.48 %** (93.70 to 95.20) | Ten simulated chips with random errors, all beats | Expected loss through mismatch and ReRAM spread, about 0.7 points | Corners; effects without an assumed distribution. No fabricated chips |
| **3 of 4** | Complete netlist, four selected beats, one per class | All blocks work together; the answer equals the model's in all four | Any accuracy. The 95 % interval of 3 of 4 is 19 to 99 % |

These numbers answer different questions. They must not be averaged or ranked. All four rows use the final weights. With the weights of 26 December the first three were 95.17, 95.17 and 93.93 %; numbers of the two sets must not be mixed.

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

### 22.5 Complete system: single beats

Everything from the electrodes to the class lines in one simulation, with the final netlist v12 and the final weights. One beat of each class in the typical corner; the V beat again in the slow and in the fast corner.

Table: Complete-netlist runs, netlist v12 (measured)
| Corner | Record | Annotated | Model | Circuit | FIRE minus model | `go` after FIRE | Classification | Idle power | Internal supply | Feature error, rms / worst |
|---|---|---|---|---|--:|--:|--:|--:|--:|--:|
| Typical | 221 | N | N | **N** | −0.7 ms | 121.3 ms | 6.73 nJ | 15.56 nW | 876.7 to 878.7 mV | 7 / 13 mV (F7) |
| Typical | 232 | S | S | **S** | −1.0 ms | 121.3 ms | 7.12 nJ | 15.51 nW | 876.8 to 878.7 mV | 6 / 9 mV (F7) |
| Typical | 228 | V | V | **V** | −0.6 ms | 121.3 ms | 7.64 nJ | 15.42 nW | 877.0 to 878.6 mV | 7 / 12 mV (F5) |
| Typical | 213 | F | V | **V** | −1.7 ms | 121.3 ms | 7.63 nJ | 15.61 nW | 876.8 to 878.8 mV | 8 / 17 mV (F5) |
| Slow, 1.71 V | 228 | V | V | **V** | −2.3 ms | 125.4 ms | 5.65 nJ | 13.90 nW | 826.8 to 828.6 mV | 8 / 14 mV (F8) |
| Fast, 1.98 V | 228 | V | V | **V** | −1.8 ms | 117.2 ms | 13.41 nJ | 32.5 nW | 970.9 to 973.1 mV | 22 / 30 mV (F5), see below |
| Fast, repeated with finer tolerance | 228 | V | V | **V** | −2.3 ms | 117.2 ms | 13.49 nJ | 31.0 nW | 970.9 to 973.2 mV | 22 / 30 mV (F5) |

The answer comes 2.55 µs after `go` (slow: 2.86 µs, fast: 2.33 µs) and the classifier is awake for 2.66 µs (slow: 2.99 µs, fast: 2.43 µs). The feature error compares with the typical circuit model, also for the slow run. In the slow corner the complete run agrees with the front end simulated alone in the same corner to 6 mV rms, 9 mV worst.

**The fast beat.** Its features look 22 mV off, but most of this is not an error. Until `go` the held features agree with the front end simulated alone in the same corner to 7 mV rms, 12 mV worst. At the wake-up every channel shifts, most of them by 18 to 55 mV (F3 by 9 mV, F8 not at all). In the same moment the classifier's own stored reference shifts by −26 mV (**measured** on the classifier alone), so most of the shift cancels at the input. The table compares with the reference outside, which does not move. This shift is part of the corner model of Section 22.7.

**Two runs of the same beat.** The first attempt stopped for a numerical reason (Section 23.15). It was repeated in two ways: with the 1.8 V input written as a current source, and with the old source and finer tolerance. Class, energy of the classification and features agree. The trigger differs by 0.5 ms and the idle power by 5 % (32.5 and 31.0 nW); the same corner without classifier gave 31.6 nW. This is the numerical uncertainty of the fast-corner values. Both are stated, and none is preferred.

*Sources: `FX/runmonoall.sh`, `FX/anamono.py`, `RES/mono_v12.json`, `FX/log10/anamono_v12.txt`, `anamono_v12b.txt`, `RES/rec/mono_*_v12.npz`, `mono_228_1424_ff_v12b.npz`.*

**Why the F beat was called V.** A fusion beat is a mixture of a normal and a ventricular beat. Its features lie between both classes. This one has F7 = −308 mV, F8 = 269 mV and F6 = −95 mV, far from the F beats of the training patients (F7 mean −106 mV) and inside the range of V beats. The model gives V with a margin of 9.5 µA, a clear and wrong decision. The error is therefore in the *training*, not in the circuit: model and transistors agree.

**Limits of these beats.** They were chosen, one per class, with different record and random position. They show that the interfaces, the supply, the sequencing and the decision work together. They say nothing statistical. The corners are covered with one beat each. Several beats in a row and mismatch are not covered. Start-up was run without the classifier (Section 18.3).

**Earlier runs.** The same four beats were simulated on 27, 28 and 29 December with earlier netlists, 12 runs in total. Every answer was the same as above. These runs used the solver option `bypass=1`, which adds false noise (Section 23.15). Their FIRE came 0.8 to 5.4 ms earlier than the model and their features were up to 31 mV off. Without the option the differences fell to 0.6 to 1.7 ms and 17 mV in the typical corner. The numbers of the earlier runs are superseded.

### 22.6 Ten simulated chips

*Final weights, refitted classifier model, and feature errors measured on six transistor-level chips (Section 22.11). Earlier calculations of the same ten chips gave a mean of 94.42 % (first model), 93.93 % (refitted model, Section 22.8) and 94.48 % (retrained weights with the older error estimate, Section 22.9).*

Each chip gets its own random errors, drawn from normal distributions, and then processes all DS2 beats.

Table: Errors drawn for every chip
| Error | Standard deviation | Basis |
|---|---|---|
| Conductance of every formed cell | 3.87 µS | NeuRRAM [8] |
| Neuron offset | 2.0 mV | area of the pair, PDK mismatch |
| Row driver offset | 2.0 mV (×2 noise gain) | same |
| Own error of the features F1, F4, F2, F5, F6, F3, F7, F8 | 0.75, 1.5, 0.8, 2.5, 1.5, 3.1, 6.4, 5.3 mV | six chips on transistors, Section 22.11 |
| Output stage offset | 0.85 mV | same |
| Copy of the class current | 3 % | 16 mismatch runs gave 2.6 % |
| Trigger times | own simulated detector per chip | `FX/trigchips.py` |

![Accuracy and S recall of the ten simulated chips](../figures/ten_chips.png)

Table: The ten chips, %
| Chip | Accuracy | N | S | V | F |
|---|--:|--:|--:|--:|--:|
| 1 | 93.70 | 98.45 | 7.58 | 83.97 | 42.78 |
| 2 | 95.20 | 98.72 | 34.35 | 88.14 | 42.78 |
| 3 | 93.70 | 97.94 | 22.68 | 86.43 | 9.02 |
| 4 | 94.11 | 98.92 | 8.89 | 88.30 | 0.26 |
| 5 | 94.42 | 99.17 | 10.80 | 88.58 | 0.00 |
| 6 | 94.57 | 98.02 | 49.13 | 78.84 | 47.94 |
| 7 | 94.98 | 98.88 | 33.91 | 86.34 | 14.18 |
| 8 | 94.76 | 96.37 | 80.64 | 88.05 | 35.31 |
| 9 | 94.79 | 99.31 | 20.34 | 86.71 | 0.77 |
| 10 | 94.60 | 98.99 | 22.41 | 86.93 | 1.55 |
| **Mean (SD)** | **94.48 (0.51)** | 98.48 (0.87) | 29.1 (22.3) | 86.2 (2.9) | 19.5 (20.3) |

**The important line is the spread of S recall: 8 to 81 %.** Overall accuracy varies by 1.5 points, but the ability to find S beats is a lottery between chips. S and N lie so close together that small offsets move the border across record 232's 1,379 S beats. A product would need calibration per chip.

These are calculations with assumed distributions. **They are not measurements of ten fabricated chips.**

### 22.7 Process corners

**Result with the final blocks (29 December).** The new detector v10 removes the largest corner loss. DS2, all beats, retrained weights unchanged, **modelled** with the measured gain and shift of every feature, the refitted classifier of the corner, and the triggers of the corner's own detector:

Table: DS2 in the corners, final blocks, %
| Corner | Accuracy | N | S | V | F | With the old detector |
|---|--:|--:|--:|--:|--:|--:|
| Slow, 37 °C, 1.71 V | **94.98** | 99.39 | 25.1 | 85.9 | 0.0 | 87.80 to 90.70 |
| Typical, 37 °C, 1.80 V | **95.14** | 98.97 | 34.0 | 86.9 | 18.6 | 95.14 |
| Fast, 37 °C, 1.98 V | **95.00** | 97.49 | 57.5 | 89.2 | 39.2 | 95.53 |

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

**Repeated with the real start line (30 December).** The runs above used an ideal edge at the start input. They were repeated for all corners and both temperature cases with the final netlist, `go` coming from its own driver through 0.62 pF (the drawn line has 0.48 pF, so this is the harder case): 94 of 94 beats answered, 94 of 94 with the same class as above, 92 of 94 with the class of the model. The mean energies agree within 0.03 nJ. The class currents agree within 0.03 µA rms, in the fast corner within 0.6 µA, there nearly the same for all classes. The netlist of 29 December did not start at all in the slow corner under these conditions (Section 23.17). *Source: `FX/runclsgo.sh`, `RES/clscor_v11.txt`.*

**Mixed corners** (NFET slow and PFET fast, `sf`; NFET fast and PFET slow, `fs`; 37 °C, 1.80 V). They were tested on 29 December for the first time: converter, bias reference and trim first, then the nine windows of the typical corner on the complete front end, then the classifier on transistors with the held voltages.

Table: Mixed corners against the typical one, final blocks
| | sf | Typical | fs |
|---|--:|--:|--:|
| Internal supply, converter efficiency (**measured**) | 871 mV, 76.9 % | 879 mV, 74.7 % | 885 mV, 70.2 % |
| Trim code, bias current | 4, 101 pA | 8, 88 pA | 10, 96 pA |
| Delay legs, `go` after FIRE | 18, 117.6 ms | 15, 121.5 ms | 15, 121.8 ms |
| Beats found, median FIRE minus model | 11 of 11, −0.6 ms | 11 of 11, −0.7 ms | 11 of 11, −1.8 ms |
| Front-end power | 12.8 to 12.9 nW | 11.4 to 11.5 nW | 12.9 to 13.0 nW |
| Classifier on transistors: answered, same class as the typical model | 11, 11 | 11, 11 | 11, 10 |
| Energy per classification, mean | 5.9 nJ | 6.9 nJ | 8.0 nJ |
| DS2 accuracy (**modelled**, measured gain and shift of the features) | 95.02 % | 95.14 % | 95.16 % |
| The same with the measured scatter | 94.93 % | 95.11 % | 95.16 % |
| Recall S / V / F, without scatter | 26.9 / 86.1 / 11.3 % | 37.7 / 87.1 / 14.4 % | 41.1 / 86.8 / 7.0 % |

The typical column of the last three rows also uses the measured gain and shift, so that the three columns can be compared. The one different decision in `fs` is a tie between S and N (0.39 µA). In `sf` the sampler step of Section 23.16 fell 0.3 ms before FIRE in most windows, which lowered F3 and F8 there; in the field this happens to one beat in ten. *Limits:* 11 beats per corner, the decision model of the typical corner, no mismatch at the same time. *Source: `FX/runcross.sh`, `RES/trig/cormodel_sf_v10.txt`, `cormodel_fs_v10.txt`, `FX/t_crossscore.py`, `RES/crossscore.txt`, `RES/clscor_v10.txt`.*

**Temperature with the trim of 37 °C.** A chip is trimmed once and then becomes warm or cold. The two hardest cases were simulated on 29 December: fast silicon at 45 °C and slow silicon at 20 °C, with the trim codes, delay legs and internal supply of their corner at 37 °C, and again the nine windows with the front end and then the classifier on transistors at the same temperature.

Table: Temperature, trim fixed at 37 °C
| | Slow, 20 °C | Slow, 37 °C | Fast, 37 °C | Fast, 45 °C |
|---|--:|--:|--:|--:|
| Beats found (**measured**) | 11 of 11 | 28 of 28 | 11 of 11 | 11 of 11 |
| `go` after FIRE | 143.4 ms | 124.8 ms | 117.4 ms | 105.9 ms |
| Gain of the P-wave feature F5 against the model | 0.34 | 1.00 | 1.06 | 1.39 |
| Front-end power | 9.5 to 9.7 nW | 11.4 to 11.5 nW | 17.1 to 17.5 nW | 19.2 to 19.7 nW |
| Classifier on transistors: answered, same class as the model of its corner | 11, 11 | 28, 28 | 11, 10 | 11, 11 |
| Energy per classification, mean | 4.7 nJ | 5.0 nJ | 13.0 nJ | 13.4 nJ |
| DS2 accuracy (**modelled**, gain and shift) | 94.75 % | 94.98 % | 95.00 % | **94.01 %** |
| The same with the measured scatter | 94.68 % | 94.92 % | 94.68 % | **92.62 %** |
| Recall S / V, without scatter | 19 / 84 % | 25 / 86 % | 58 / 89 % | 73 / 90 % |

**Reading.** Cold costs about 0.2 points, heat 1 to 2 points. The reference current rises with temperature (85 to 92 pA from 20 to 37 °C in the slow corner, 117 to 127 pA from 37 to 45 °C in the fast one, **measured**), so all delays shorten when it gets warmer. The delay between the R peak and the samples changes by −10 % at 45 °C and +15 % at 20 °C. F5 suffers most, because the P wave is picked from the ring memory by its age. In the warm case one S beat was called V by the transistors and by the model. The value with scatter is pessimistic: the scatter contains the systematic timing error of F5 and F7 as if it were random. **For a sensor on the skin the change from 37 °C is a few degrees, not 8 to 17**; the two cases are limits. A trim at the temperature of use, or a reference with less temperature dependence, would remove most of the loss (**proposed**).

*Limits:* 11 beats per case; the internal supply was held at its 37 °C value; the classifier model is that of 37 °C, which the transistors confirm on these beats. *Source: `FX/runtemp.sh`, `RES/trig/cormodel_ff_v10_t45.txt`, `cormodel_ss_v10_t20.txt`, `RES/tempscore_ff.txt`, `tempscore_ss.txt`, `RES/clscor_v10.txt`.*

The slow corner still finds no F beat. The five corners use matched trim; corners and mismatch together follow in Section 22.12. *Source: `RES/trig/cormodel_*_v10.txt`, `RES/corscore_ss_v10.txt`, `RES/corscore_ff_v10.txt`, `FX/corpairs.py`.*

**The rest of this section is the history up to 28 December, with the earlier detector.**

The front end was trimmed in each corner as a tester would do it: reference code 8 typical, 9 slow, 4 fast; 15, 13 and 24 mirror legs for the delays.

Table: Corner conditions
| | Slow (ss) | Typical (tt) | Fast (ff) |
|---|---|---|---|
| Temperature, input | 37 °C, 1.71 V | 37 °C, 1.80 V | 37 °C (converter 45 °C), 1.98 V |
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

**Reading.** The fast corner was broken before the correction and works after it. With the old detector the slow corner with its low supply lost 4 to 7 % of the beats; detector v10 solved this on 29 December (top of this section). **Accuracy holds in all five process corners tested, each with matched trim. This is still not a full proof over process, voltage and temperature**: supply was changed only together with the slow and the fast corner, temperature only in its two hardest combinations (94.0 % at 45 °C in the fast corner), and neither together with mismatch.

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

### 22.12 Corners and mismatch together (30 December)

**Front end on transistors (measured).** The chips 1 to 4 of Section 22.11, with the same threshold errors, were simulated again in the slow and in the fast corner with the trim of the corner; same normal beat of record 221.

Table: Four front ends with mismatch inside the corners, change against the same corner without mismatch
| | Typical | Slow | Fast |
|---|--:|--:|--:|
| Beat found once | 4 of 4 | 4 of 4 | 4 of 4 |
| FIRE, change | −0.07 to +0.02 ms | −0.06 to +0.02 ms | −0.06 to +0.02 ms |
| `go` after FIRE | 120.2 to 123.9 ms | 123.7 to 127.3 ms | 116.0 to 119.6 ms |
| Front-end power | 11.3 to 11.8 nW | 11.3 to 11.8 nW | 16.9 to 17.6 nW |
| F1, F2, F4, rms | 0.7, 0.8, 0.8 mV | 0.6, 0.7, 0.6 mV | 0.5, 0.6, 1.0 mV |
| F5, F6, rms | 2.4, 1.4 mV | 1.9, 1.3 mV | 2.8, 2.5 mV |
| F3, F7, F8, rms | 0.6, 4.0, 1.8 mV | 2.8, 4.7, 1.9 mV | **10.0**, 4.1, **10.7** mV |

In the slow corner only F3 grows, to 2.8 mV. In the fast corner chip 3 has F3 and F8 20 mV too low: a step of the P-wave sampler fell 0.57 ms before FIRE (Section 23.16). Without this chip the fast corner looks like the others.

**System (modelled).** The ten chips of Section 22.11 (own detector, feature errors, ReRAM spread of 3.87 µS, neuron and mirror errors) were put into the corners: gain and shift of the features and the classifier model are those of the corner. Weights frozen, DS2 only scored. The typical column repeats Section 22.11 exactly.

Table: Ten simulated chips in each corner, DS2, %
| | Slow | Typical | Fast |
|---|--:|--:|--:|
| Accuracy without mismatch | 94.98 | 95.14 | 95.00 |
| Accuracy, mean of ten chips | 94.33 | 94.48 | **93.50** |
| Worst chip | 93.69 | 93.70 | **90.39** |
| S recall, mean and range | 20, 1 to 69 | 29, 8 to 81 | 42, 7 to 86 |
| V recall, mean and range | 83, 65 to 88 | 86, 79 to 89 | 88, 78 to 93 |
| Mean of ten chips after calibration (*proposed*, below) | 94.47 | 94.62 | 94.26 |
| Worst chip after calibration | 93.67 | 93.48 | 93.30 |

**Reading.** In the slow corner the losses of corner and mismatch simply add. **In the fast corner two of ten chips fall to about 90.5 %**, because they call too many N beats S or F. The likely reason is the lower loop gain of the neurons (140 instead of 375): the same device errors move the class currents further. This was not tested separately. This is the weakest point of the design over process and mismatch. Five of the ten fast chips lie below 94 %.

**Remedy (proposed).** The calibration of Section 22.10 was applied in the model: 64 known feature voltages from DS1 beats, and the mean of each class current moved to its design value, by at most 5.8 µA. The output bias cell is idealised as a constant current. The calibration needs access to the feature nodes and class currents and is **not part of the design**. In the slow and typical corner the mean rises by only 0.14 points and the worst chip does not improve. In the fast corner it removes the two bad chips and brings the mean above 94 %; four of ten chips stay slightly below 94 %. S recall falls on average (42 to 26 %), because the uncalibrated fast chips call too many beats S.

*Limits:* four chips and one beat on transistors; the spread of the devices is the same in every corner; the F and S numbers of single chips scatter widely. *Source: `FX/runmmcor.sh`, `FX/mmcor.py`, `RES/mmcor.txt`; `FX/chipscor.py`, `RES/chipscor_ss.txt`, `chipscor_ff.txt`, `chipscal_ss.txt`, `chipscal_tt.txt`, `chipscal_ff.txt`.*

### 22.13 Second database, scored once (30 December)

All results so far come from the MIT-BIH database, whose test part had been looked at several times. The frozen design was therefore tested once on a database that had never been opened in this project: the St. Petersburg INCART database [39], 75 recordings of 30 minutes from 32 patients. The rules were written down before the first signal was read (`RES/incart_plan.txt`).

**Method (modelled).** Same weights, amplifier, detector, extractor and classifier model as for the DS2 score. Lead II and V1 take the place of MLII and V1. No gain was adapted, no recording left out, a beat without trigger counts as wrong. The signals were converted from 257 to 360 Hz. Two checks came first: the same program repeats 95.62 % on DS1 exactly, and DS1 converted to 257 Hz and back gives 95.64 %, so the lower sampling rate costs nothing.

Table: INCART against DS2, nominal chip, retrained weights
| | INCART | DS2 |
|---|--:|--:|
| Beats | 175,330 | 49,579 |
| **Accuracy** | **93.02 %** | 95.14 % |
| 95 % interval, patients drawn at random | 85.9 to 97.1 % (32 patients) | 90.9 to 97.9 % (22 records) |
| Median | 97.1 % of the patients | 98.1 % of the records |
| N, recall / precision | 94.6 / 98.2 % | 99.0 / 96.4 % |
| S, recall / precision | 59.2 / 62.6 % | 34.0 / 76.6 % |
| V, recall / precision | 85.3 / 88.6 % | 86.9 / 89.0 % |
| F, recall / precision (219 beats) | 15.1 / 5.9 % | 18.6 / 47.7 % |
| Beats without trigger | 3.51 % | 0.30 % |
| Triggers without beat | 0.90 % | 0.25 % |
| Ten simulated chips, mean (worst) | 92.55 (91.08) % | 94.48 (93.70) % |

![Left: accuracy per recording, both databases. Right: missed beats against the size of the QRS complex in INCART](../figures/incart.png)

**One patient causes most of the loss.** Recordings I03, I04 and I05 belong to one patient with an acute infarction. The QRS complex in lead II is only 0.32 mV from peak to peak, against a median of 1.56 mV over all recordings. The detector misses 5,238 of 6,507 beats there. **Without this patient the accuracy is 96.19 %** and 0.54 % of the beats are missed. This number explains the result; it does not replace it.

**Reading.**

- On average the classifier transfers to other patients and another recorder: V recall and precision are close to DS2. In 26 patients with at least 20 V beats the median V recall is 92 %; in four of them it is below 50 %.
- **The S recall of 59 % is one patient.** Patient 15 has 1,125 of the 1,957 S beats, and 91 % of them are found. In all other patients together only 16.3 % are found, and in four of the six patients with at least 20 S beats fewer than half. S detection is not better than on DS2.
- **Single patients can still fail.** In recording I62, 676 of 795 V beats are called N (accuracy 67.5 %). In I31, 299 of 1,361 V beats are called N. In I54, 206 of 2,334 N beats are called V. Outside the patient with the small QRS, 5 of 72 recordings stay below 90 %.
- **The detector has a lower limit of signal size.** With a QRS of 0.71 mV and more in lead II, at most 4.2 % of the beats of a recording are missed; with 0.32 mV, 77 to 85 % are missed. Between them there is no recording. A sensor needs a check of the amplitude when it is attached, a second position, or a higher gain (**proposed**).

Table: Published tests on INCART without INCART labels in training
| Work | Beat positions | Accuracy | Mean F1 of N, S, V | S, recall / precision | V, recall / precision |
|---|---|--:|--:|--:|--:|
| AGENet, 2026 [40], trained on DS1, software | annotated | not given | 81.2 % (five seeds) | 83.5 / 38.5 % | 91.3 / 93.7 % |
| The same with an automatic R-peak detector (Hamilton) | detected | not given | 77.6 % (five seeds) | 83.1 / 33.5 % | 89.0 / 87.5 % |
| Imtiaz and Khan, 2023 [41], no adaptation, software | not checked | 70.4 % | – | 0.3 / 1.0 % | 2.7 / 97.1 % |
| The same, adapted to INCART signals without labels | not checked | 84.6 % | 71.7 % (from their table) | 47.7 / 40.7 % | 73.0 / 87.7 % |
| **This work**, circuit model | **found by the detector** | 93.0 % | 81.4 % | 59.2 / 62.6 % | 85.3 / 88.6 % |

The values of [40] were read in Tables 3 and 6 of the paper on 31 December. Its interval over patients on INCART is 65.4 to 89.6 % with annotated beats. The conditions differ: [40] leaves out F and Q beats and the first and last 5 s of a recording; [41] trains on all of MIT-BIH, and rare beats were duplicated, apparently also in the test set. Our mean F1 leaves out F and counts missed beats as errors; without F and Q beats it is also 81.4 %. The mean F1 of this work depends on patient 15 (see above). The table supports *"comparable with recent software"*, not "better".

*Limits:* the labels of this database were set by an algorithm and corrected by hand, their positions were not; the ten chips use the triggers of the nominal detector. *Source: `FX/incart.py`, `incart_eval.py`, `incart_diag.py`, `incart_pat.py`; `RES/incart_plan.txt`, `incart_result.txt`, `incart_tables.txt`, `incart_records.txt`, `incart_patients.txt`.*

## Chapter 23. Failure analysis

**Categories.** Each failure is assigned to one of six kinds: *concept* (the idea does not work), *architecture* (limit of the chosen structure), *circuit defect*, *numerical artefact*, *dataset*, *training or generalisation*.

Table: Failures and their category
| Section | Failure | Category | Status |
|---|---|---|---|
| 23.1 | S beats of record 232 | Training, dataset, architecture | Open |
| 23.2 | F beats of record 213 | Training, dataset | Open |
| 23.3 | RR average | Architecture | Accepted |
| 23.4 | T-wave triggers | Architecture (old), solved | Solved |
| 23.5 | Short intervals, 300 ms hold | Circuit concept (old) | Solved |
| 23.6 | Negative or split QRS | Architecture | Partly solved |
| 23.7 | P-wave prediction | **Concept** | Replaced |
| 23.8 | Low feature correlation | Mostly a wrong criterion | Resolved |
| 23.9 | Close decisions; latch and time steps | Architecture; numerical artefact | Accepted; solved |
| 23.10 | Feature differences in the full system | Circuit defect | Solved, small rest |
| 23.11 | November classifier | Circuit defect | Replaced |
| 23.12 | Start-up | Circuit defect | Solved; converter and front end also started together (typical corner) |
| 23.13 | Slow and fast corners | Circuit defect, architecture | Solved for the five tested corners |
| 23.14 | Bias trim | Architecture | Open |
| 23.15 | Numerical traps | Numerical artefact | Solved |
| 23.16 | P-wave sampler disturbs the R amplitude | Circuit weakness | Accepted, cost measured |
| 23.17 | Classifier does not start in the slow corner | Circuit defect at an interface | Solved on 30 December |
| 23.18 | Delay trim assumed but not in the netlist | Missing circuit | Solved on 30 December |

### 23.1 Record 232 and S recall

1. **What happened.** 876 of 1,379 S beats of record 232 were called N. The record scores 49.97 %.
2. **Revealed by** the full DS2 run; seen in every model of the project, software included (36.4 % in an earlier version).
3. **Involved:** F1, F2 and the network.
4. **Values.** In record 232 the S beats have a median interval of 0.732 s, the N beats 1.875 s. 80 % of S beats follow another S beat (**measured**, `REF/data/theory_checks.txt`).
5. **Conceptual reason.** S beats are recognised because they are *early*. In this patient S beats are the usual rhythm: runs of S beats, interrupted by pauses. Within a run no beat is early compared with the last one.
6. **Mathematical reason.** After $n$ beats of a run, the average has moved by $1-(15/16)^n$ of the difference; after 11 beats by half. F1 shrinks in the run. F2 is near zero from the second beat on. The training set has 890 S beats, 1.8 % of all, most of them single early beats after normal ones. With plain cross entropy the border is placed where few N beats are lost.
7. **Fundamental?** No. It is a limit of these features and of the training data. S beats have a different P wave and interval pattern that a longer context would show.
8. **Investigated.** Class weighting: S recall on held-out DS1 patients rises from 8 to 13 to 16 %, accuracy falls by 0.5 to 0.8 points. Percentile scaling: S recall from about 0 to 7 to 8 %. A shorter average (1/16 instead of 0.015): slightly better.
9. **Decision.** Accuracy was the agreed goal, so no weighting.
10. **Future.** A second, slower average; the ratio of the interval to a long-term *normal* interval; training data with more S beats (Supraventricular Arrhythmia Database); per-patient calibration.

**One caution:** with 1,379 of 1,834 S beats, record 232 *is* the S class of DS2. S recall outside it is 38.2 % (174 of 455), so the weakness is not only this patient.

### 23.2 Record 213 and F beats

1. **What happened.** Of 362 F beats of record 213, 71 were found, 166 were called N and 123 V.
2. **Revealed by** the DS2 run and the complete-netlist run of one F beat.
3. **Involved:** F7, F8, F6 and the network.
4. **Values.** F7 of F beats: mean −106 mV in DS1, −234 mV in DS2. F8: 198 against 274 mV.
5. **Conceptual reason.** A fusion beat is part normal, part ventricular. Its appearance depends on the patient and on the degree of fusion.
6. **Mathematical reason.** 408 training beats, 90 % from one patient, record 208 (373 of 415 annotated). The network learned the F beats of that patient. Shuffling F7 *raises* F recall by 25 points, which proves that the learned rule for F7 is wrong for record 213.
7. **Fundamental?** A dataset limit first. With F from practically one patient in training and one in test, no method can be judged on this class.
8. **Investigated.** Class weighting raised F recall and cost accuracy.
9. **Decision.** Kept as is, reported openly.
10. **Future.** More data from other databases. Some studies report V and F together; such a figure has not been computed here and would have to be labelled clearly.

### 23.3 RR variability and the running average

1. **What happened.** In irregular rhythms F1 and F2 are large for normal beats. 206 N beats are called S.
2. **Revealed by** records 222, 219 and 202 (atrial fibrillation or flutter).
3. **Circuit:** `Xte` 30 pF, `Xt6` 2 pF.
4. **Values.** N recall 96.2 % in 222 and 95.1 % in 219, against a median near 99.8 %.
5. **Concept.** Early is defined relative to an average. When every interval is different, the average has no meaning.
6. **Mathematics.** The average has a memory of 16 beats. For random intervals with standard deviation $\sigma$, F1 has a deviation of about $\sigma\sqrt{1+1/31}$: the average removes nothing.
7. **Fundamental** for rhythm features of this kind.
8. **Investigated.** Average capacitors between 14 and 130 pF (weights 1/8 to 1/66); differences were small. The older amplifier-based average also had a wrong start value between simulation batches, which looked like a circuit fault and was not.
9. **Kept** at 30 pF: smallest capacitor within the optimum.
10. **Future.** A measure of rhythm variability as an additional feature.

### 23.4 T-wave triggers

1. **What happened.** Early detectors fired on T waves. In v8, training on DS1 only gave 1,700 false beats on record 113.
2. **Revealed by** record 113.
3. **Circuit:** squarer, threshold and peak hold.
4. **Value.** After the 4.8 Hz high-pass a T wave exceeds the QRS in only 0.1 to 0.2 % of beats.
5. **Concept.** A tall, slow T wave can carry more energy than the QRS.
6. **Physics.** Squaring exaggerates amplitude; the T wave has little energy above 5 Hz.
7. **Not fundamental.**
8. **Investigated.** Squarer, second lead, search-back: rejected (`DET/`, section 9).
9. **Decision.** Filter and rectifier, refractory time of about 210 ms, fast attack. In the final DS2 run record 113 has no missed and no false beat.
10. **Note.** The rule was prompted by a DS2 record. Without it the score is 94.99 %.

### 23.5 Short coupling intervals and the 300 ms hold

1. **What happened.** The old front end kept its values for 300 ms and was blind for a beat coming earlier than about 380 ms after the last.
2. **Revealed by** V beats that follow quickly, for example record 200.
3. **Circuit:** old hold timer.
4. **Value.** 300 ms hold plus acquisition.
5. **Concept.** A hold protects the values for a slow classifier.
6. **Reason.** The old classifier needed the hold; the new one needs 2.6 µs.
7. **Implementation issue.**
8. to 9. **Solved** by making the sequence 122 ms long. The refractory time of the detector now sets the limit: about 210 ms, or 285 beats per minute.
10. **Rest.** A beat within 122 ms of the last start cannot start a new sequence. In DS2 no answer came later than the next trigger; the shortest gap left was 101 ms.

### 23.6 Polarity and split QRS complexes

1. **What happened.** Detectors that search a maximum fire on the wrong side of a negative QRS. In records with two peaks the final detector fires twice.
2. **Revealed by** records 108, 111, 117 and 118. In record 111 the median answer comes 85 ms after the annotation instead of 125.
3. **Circuit:** slope sensor and re-trigger path.
4. **Values.** Double FIRE in 70, 68, 35 and 11 % of the beats of 111, 118, 108 and 117. In record 118 the features moved by up to 108 mV (F7) compared with a trigger at the annotated peak.
5. **Concept.** "The R peak" is not unique. Which of two peaks the annotator marked is a convention.
6. **Mathematics.** A sign change of the slope exists at both peaks.
7. **Architecture limit** of a causal detector: at the first peak it cannot know that a larger one follows.
8. **Investigated.** Polarity is solved: the rectifier treats both signs equally. For split peaks the last FIRE could be used; in held-out tests accuracy was the same (91.71 against 91.91 % at the old sample times).
9. **Decision.** First FIRE, no restart logic, later samples. Accuracy on 111 and 117 is above 99.7 % because the error is the same for every beat of the patient.
10. **Future.** Restart on the second FIRE, if a feature needs better alignment.

### 23.7 Prediction of the P wave

1. **What happened.** The November design predicted the time of the next beat from the average interval and sampled the P wave before it.
2. **Revealed by** poor correlation of F5 on records with irregular rhythm.
3. **Circuit:** predictor with timer and comparator.
4. **Value.** The prediction error equals the change of the interval: 100 ms for a beat that is 100 ms early. The P wave is about 100 ms wide.
5. **Concept fails.** The feature is needed exactly for beats that come at an unexpected time, and there the prediction is wrong.
6. **Mathematics.** Error $=RR_i-\overline{RR}=F_1$: large if and only if the beat is abnormal.
7. **Fundamental.**
8. **Investigated.** Delay lines of OTA stages (`casc` in `FX/sc.py`), ideal delay, ring memory.
9. **Decision.** Ring memory. Error is now ±12 ms, whatever the rhythm.
10. **Future.** More slots, or two P-wave samples.

### 23.8 Low correlation with the Python reference

1. **What happened.** Only F7 meets the old goal of a rank correlation of 0.97.
2. **Revealed by** the final feature comparison. The older frontend had reached the goal for most features with ideal triggers.
3. **Circuit:** all; mainly the high-pass and the new sample time.
4. **Values.** F6 0.46, F3 0.69, F4 0.68, F5 0.82.
5. **Reason.** The criterion compares the circuit with a formula that the circuit deliberately does not follow: other sample time, drift removed, shorter average.
6. **Evidence.** Applying the same high-pass to the reference raises F3 to 0.88 and F8 to 0.995. The correlation of transistors with the *model used in training* is 0.95 to 0.998.
7. **A wrong criterion**, not a failure of the circuit.
8. to 9. **Decision.** The criterion was replaced by: *is the transistor circuit equal to what the network was trained on?*
10. **Rest.** On single records correlation is lower where triggers move (108, 111, 118) or where the lead has contact noise (105).

### 23.9 Close decisions, and the latch in large time steps

**Close decisions.** 5 % of beats have margins below 3.8 µA. In these the transistor circuit agrees with the model in 80 %. The cause is the finite accuracy of currents: one output column has about 50 formed cells of 12 µS, so 1 mV of offset at its amplifier alone changes the class current by about 0.6 µA (**calculated**). It is a property of any analog classifier, and larger margins need larger currents or better matching. Accepted.

**The latch.** In beat 47144 the output changed *after* it had been stored. The strobe falls in 0.6 ns, the solver took a step of 5.5 ns across it and converged to a different solution of the latch equations. With fine steps the latch nodes move by 0.13 V of 1.8 V and keep the answer. This is a **numerical artefact**. Consequence: all close or strange cases are repeated with a small maximum step around `go`.

### 23.10 Features in the complete system

1. **What happened.** Features in the first joint simulations differed from those of the front end alone by up to 126 mV (F3).
2. **Revealed by** the joint runs of 24 December, tall R waves.
3. **Circuit:** the switch below the 1 pF capacitor.
4. **Value.** 74 to 126 mV; after the correction below 25 mV on the largest features and proportional to them.
5. **Concept.** The classifier wakes up and pulls charge out of the feature capacitor; the bottom plate must be held firmly.
6. **Physics.** At 0.5 to 0.6 V both transistors of a 0.88 V switch are nearly off: $V_{GS}-V_T$ is negative for both.
7. **Implementation defect.**
8. **Investigated.** Larger switches, boosted clocks, devices on the 1.8 V enable.
9. **Decision.** Two small NFETs driven by the enable. The remaining shift is known and trained in.
10. **Rest.** In the complete runs features differed by 5 to 18 mV rms from the model (30 mV worst). A large part was false noise of the solver option `bypass=1` (Section 23.15). With netlist v12 and without this option they differ by 6 to 8 mV rms (17 mV worst, **measured**), similar to the separate runs (1 to 8 mV). No class changed in either case. The rest has not been divided into its causes: supply ripple, real bias and trigger differences act together.

### 23.11 The November classifier

The netlist `top_level_classifier_circuit.spice` was reported with 94.70 % accuracy. The audit of 23 December simulated it: for a V beat, an F beat and zero input it gave the same five output voltages (0.143, 0.142, 0.196, 0.143, 0.143 V) and thus always class S. The published figure was a matrix product in Python. Causes: bias currents multiplied instead of divided by the scale factor, ideal behavioural sources at the input, mismatch switched off, and no test of the circuit with different inputs. **All accuracies before 23 December are withdrawn.** Lesson: a test must be able to fail. Since then every circuit test uses inputs with different expected answers.

### 23.12 Start-up and initial conditions

1. **What happened.** The converter waited at 0.52 V and did not start.
2. **Revealed by** the first run from 0 V.
3. **Circuit:** converter clock and reference depend on each other: the reference needs the output voltage, the clock needs the reference.
4. **Value.** 0.52 V.
5. to 6. **Reason.** The start-up transistor delivered less voltage than the reference needs.
7. **Implementation defect.**
8. to 9. **Solved:** a start-up follower at three fifths of the input, switched off by the reference once it runs. Starts within 1 to 3 s at 1.71 V and above.
10. **Rest.** At 1.62 V and 32 °C no start within 2 s. The front end was later started from 0 V as a whole, and on 31 December together with the converter (Section 18.3). False triggers occur in the first 3 s.

**In simulation** wrong initial conditions caused several false alarms: false FIREs at time zero, drifting nodes, and wrong averages at batch borders. All runs now start from settled states.

### 23.13 Slow and fast corners

**The wake-up defect (fast corner).**

1. **What happened.** With the netlist of 27 December the fast corner reached only 77.2 % on DS2; 23 % of the N beats were called something else.
2. **Revealed by** the corner classifier runs of 28 December.
3. **Circuit:** reference `vcm` at the classifier input, and the P-wave read switches.
4. **Value.** Some features moved by up to 120 mV (F5, slow corner) relative to the reference at wake-up.
5. **Concept.** The features are charge on small capacitors and are kicked at wake-up. The reference came from a strong follower and was not. The *difference* was therefore wrong.
6. **Physics.** The kick is proportional to gate charge, which depends on corner and supply. At the typical corner it is constant and trained in; in other corners it is different.
7. **Circuit defect.**
8. **Investigated.** Compensation constants per corner (would need calibration), stronger followers, sampling the reference.
9. **Decision.** Sample the reference on 4.7 pF as well, load it like a feature, and use low-threshold read switches. Fast: 77.2 → 95.5 %. Slow: 93.9 → 95.2 % with typical triggers.
10. **Rest.** F8 in the slow corner had a gain of only 0.53 because tall R waves ran into the supply. With the final blocks the gain is 0.91.

**The detector at low supply (slow corner).** At 830 mV the detector is late by 35 to 78 ms on five of six beats of record 111, while it is right at 879 mV with the same transistors and at 830 mV with typical ones. A model with a shifted, weaker gate comparator reproduces this and predicts 4.3 to 7.0 % missed and about 4 % late beats on DS2. Category: circuit limit of the detector at low supply. **Solved on 29 December** by detector v10 (Section 11.5): in the slow corner it finds 28 of 28 beats of 12 records, and the modelled DS2 accuracy rises from 87.8 to 90.7 % to 94.98 %.

### 23.14 Bias trimming

All times and currents follow one reference current that varies from 66 to 123 pA between corners (**measured**). Without trim the refractory time is 344 ms in the slow and 140 ms in the fast corner. Four trim bits for the current and four for the number of mirror legs behind the delays correct this (the second group became a real circuit only on 30 December, Section 23.18). The delay cells tolerate ±10 % without trim; the detector does not. What is missing: a way to *measure* the current on a tester (100 pA is hard to measure directly; a delay is easier), memory for the bits, and a procedure. The best slow code is 9 at 830 mV; the detector team's table says 6, found at 0.9 V.

### 23.15 Numerical traps

Table: Simulation artefacts found, and how to avoid them
| Artefact | Effect | Rule |
|---|---|---|
| 0.1 mΩ resistor in the PDK capacitor model | Bias nodes drift by 12 mV/s | Capacitor without resistor in simulation |
| Charge tolerance 10⁻¹⁴ C | Whole branches frozen for some ms in corner runs | 10⁻¹⁵ C and `chkrun.py` |
| Loose tolerances | Latches flip, false FIRE | Standard options, Appendix K |
| ngspice ends early and still writes a file | Looks like missed beats | Check the end time |
| Output of an old run left in place | Old results read as new | Delete or date outputs |
| Node without start value | Jump at time zero | Start values for all nodes |
| 6 pF load on the lead 2 amplifier in a bench | Gain 65 instead of 96 | Bench load as in the system |
| Solver steps over the edge of `go` (step 379 ns, start pulse 15 ns) | Classifier does not start in a complete run, although the circuit would | Fine time grid around the edge (`MARK` in `FX/mono.py`) |
| Option `bypass=1` of ngspice (reuses the old device values when voltages change little); used only in the complete-netlist runs until 30 December | False noise of up to 14 mV peak to peak on the amplifier outputs, FIRE 1.6 to 4.9 ms too early, features up to 31 mV off | Never use it. Without it, loose and strict tolerances agree to 0.01 mV (`FX/t_psr.py`) |
| Voltage sources at the electrode inputs (34 pF each) in the complete netlist, very small steps | "Timestep too small … ven1#branch", run aborted at 2 to 57 ms; rounding of the capacitor charge exceeds the current tolerance of the source | ECG as a current into 1 kΩ (`norton()` in `FX/mono.py`); same waveforms within 1 mV, the error of the input is some nV |
| Ideal 1.8 V source in the same netlist, fast corner | "Timestep too small … vin#branch" at 0.3595 s; the script then began again from zero several times without notice and used 32 GB | Input as current into 1 Ω; the script checks the time reached, saves every 10 ms and stops after an abort |
| Steps of 50 ns at the start line of the classifier, fast corner | The start pulse is stepped over, no answer | Steps of at most 8 ns around `go` |
| Ideal source in place of a small driver | Slow edge of the start line not seen | Simulate every line between blocks with real driver, wire and receiver |

### 23.16 The P-wave sampler disturbs the R amplitude

1. **What happened.** In a cross-corner run F3 and F8 were both about 30 mV too low, although only one mirror leg had been changed.
2. **Revealed by** the first extractor runs; the project notes of 27 December already listed it (up to 26 mV, cost at most 0.02 points), but this document did not. The cross-corner runs of 29 December showed it again, larger. All nine typical corner windows had a sampler step 3.4 to 22.6 ms before FIRE, by chance never shortly before it, so the corner tables of Section 22.7 do not contain it.
3. **Circuit:** the ring memory for the P wave and the hold capacitors for the R amplitude hang on the same follower `e0`.
4. **Value.** Every 23.5 ms the next 4 pF capacitor is connected. It still carries the voltage of 235 ms ago and pulls `e0` down by about 26 % of the present level. The dip fades with a time constant of about 1.2 ms (typical; faster in the fast corner, slower in the slow one). For an R wave of 150 mV this is up to 37 mV (**measured** on 740 steps).
5. **Concept.** One follower serves a clocked and a signal-driven sampler; the clock does not know when the R wave comes.
6. **Physics.** Charge sharing between 4 pF and about 11 pF on the node; then the follower has to recharge it with a bias of less than a nanoampere.
7. **Circuit weakness**, not an artefact: it is present in every corner.
8. **Investigated.** If the step falls within about 2.5 ms before FIRE, F8 is stored too low, and F3 as well; one beat later F3 is too high by the same amount.
9. **Cost (modelled, all beats, frozen weights, three random clock phases).** 10 % of the beats get an error above 5 mV, but only 0.06 % of the decisions change. DS1 stays at 95.62 to 95.64 % (95.62 without), DS2 at 95.12 to 95.14 % (95.14). **The circuit was therefore left as it is.**
10. **Remedy if the feature is ever needed more exactly (proposed).** A second follower for the ring memory, a copy of the existing one. It would add well under 1 nW and one more redraw of the extractor.

*Source: `FX/t_samp.py`, `FX/t_dip.py`, `FX/t_dipscore.py`, `RES/dip.npz`, `RES/dipscore_DS1.txt`, `RES/dipscore_DS2.txt`.*

### 23.17 The start line of the classifier

1. **What happened.** With the real driver and the wire of the drawn core, the classifier of the netlist of 29 December does not start in the slow corner: no answer for any beat.
2. **Revealed by** the complete run of the S beat. There the classifier did not start either, but for another reason: the solver took one step of 379 ns across the edge and lost the start pulse of 15 ns. While this was checked, the edge itself was measured for the first time.
3. **Circuit:** the last inverter of the extractor (PFET 1/0.5, NFET 0.42/0.5 µm), the line `go` (248 fF in the drawn classifier, 194 fF in the extractor, about 39 fF between them) and the edge detector at the input of the sequencer.
4. **Values.** Rise time 10 to 90 %: 0.3 µs fast, 1.9 µs typical, 0.7 µs `fs`, 6.1 µs `sf`, 8.8 µs slow, 17 µs slow at 20 °C. In the slow corner the start pulse reaches 0.74 V instead of 1.5 V.
5. **Concept.** The sequencer makes its start pulse from the difference between the edge and its delayed copy. If the edge is slower than the delay, both change together and the pulse becomes too small.
6. **Physics.** The driver works at 0.83 V, close to the threshold of its PFET. Its current falls by a factor of about 30 from the fast to the slow corner, while the charge of the wire stays the same.
7. **Circuit defect at an interface.** Each side was right on its own.
8. **Why no earlier test found it.** The classifier was tested with an ideal start edge, the front end without a classifier, and the complete runs were made in the typical corner only, where it starts.
9. **Correction.** Two inverters (PFET 1/0.15, NFET 0.5/0.5 µm) at the input of the sequencer. The edge behind them is fast in every corner. With 0.48 pF and with twice this load the new input starts in 14 of 14 cases (five corners, fast at 45 °C, slow at 20 °C), with a pulse of at least 1.20 V. Old and new input were also compared from 0.1 to 1.87 pF: the new one starts in 28 of 28 cases.
10. **Check with the whole classifier (**measured**).** Real driver, 0.62 pF (drawn line: 0.48 pF), held features of the corner windows: 94 of 94 beats answered in the seven cases, every one with the same class as with the ideal edge before. The old version as a control in the slow corner: 0 of 28 answered. The drawing was made again (`cls15`, `core14`) and gives the same class as the earlier drawing in 12 of 12 beats.
11. **Threshold errors (**measured**).** 25 chips each with random threshold errors in every transistor of the start input, in the slow corner, in the slow corner at 20 °C and in the typical corner, real driver and line: 75 of 75 start exactly once. The smallest start pulse was 1.28, 1.08 and 1.53 V.

**Lesson.** A test of a block with an ideal source at its input says nothing about the line that will drive it.

*Source: `FX/t_seqmm.py`, `RES/seqmm.txt`; `FX/t_seqedge.py`, `FX/t_goedge.py`, `FX/t_goload.py`, `FX/runclsgo.sh`; `RES/seqedge.txt`, `goedge.txt`, `goload_old48.txt`, `goload_new48.txt`, `goload_new.txt`, `clscor_v11.txt`.*

### 23.18 The delay trim that existed only in the test benches

1. **What happened.** All corner results use a number of mirror legs that fits the corner: 13 slow, 15 typical and `fs`, 18 `sf`, 24 fast. The system netlist and the drawing had a fixed transistor with 15 legs, no switch and no pin.
2. **Revealed by** the first simulation of the *drawn* front end in the slow corner. `go` came 141.5 ms after FIRE instead of 124.8 ms, because the drawing cannot change its legs.
3. **Circuit:** `Xb2` in the extractor, the PFET diode whose gate voltage sets the current of all delay cells.
4. **Not a wrong result but a missing part.** The corner results describe a trimmed chip. Without the switches no chip could have been trimmed.
5. **Correction.** 13 fixed legs, plus groups of 1, 2, 4 and 8 legs, each connected by one PFET (0.42/1 µm) with its own pin `dt0` to `dt3`; 0 V = on. Codes 0 to 15 give 13 to 28 legs.
6. **Check of the switches (**measured**).** All 16 codes in seven cases (five corners, slow at 20 °C, fast at 45 °C). The delay current differs from that of the same number of fixed legs by 0 % in the slow corner, +0.1 % typical, 0 % `fs`, +0.4 % fast and +1.1 % `sf` at the codes in use, and by at most 2.5 % at any code.
7. **Check of the drawing (**measured**).** The extractor and the core were drawn again (`fxcore12`, `core15`): 0 design rule errors, netlist unique, second comparison without differences. The drawn front end in the slow corner with 13 legs: `go` after 125.2 ms, against 124.8 ms in the schematic.

Table: Trim settings (codes found in simulation at 37 °C)
| Corner | Reference code | Delay code | Legs |
|---|--:|--:|--:|
| Typical | 8 | 2 | 15 |
| Slow | 9 | 0 | 13 |
| Fast | 4 | 11 | 24 |
| `sf` | 4 | 5 | 18 |
| `fs` | 10 | 2 | 15 |

**Still open.** The eight bits have a simulated memory (ReRAM pair with latch, Section 13.4), but it is not connected to the pins, and the procedure on a tester is only proposed: measure the time from FIRE to `go`, which needs no measurement of picoamperes.

**Lesson.** Every parameter that a test bench changes per corner must exist as a pin of the chip.

*Source: `FX/t_legs.py`, `RES/legs.txt`; `FX/log10/pex_ss_221.txt`; `LAY/README.md`.*

## Chapter 24. Lessons learned

### 24.1 What worked

- **One capacitor per difference.** No static current, 1 mV accuracy, and hardly any mismatch.
- **Training on the circuit's own output.** Large deviations from the ideal formulas cost nothing.
- **Chip errors in the training loop.** It brought the worst simulated chip from 53 % (first version) to within 1.5 points of the nominal one. Larger input pairs contributed.
- **Remembering instead of predicting** for the P wave.
- **Switching the classifier off** for 99.9997 % of the time.
- **Two models of everything**, transistor and mathematical, compared on random samples.
- **Running the complete netlist.** The run that failed for a numerical reason led to a real fault that no block test had shown (Section 23.17).
- **Checking a drawing by simulation.** The four most serious layout faults, a missing buffer and coupling from the enable line, the strobe line and a latch, passed the rule check and the netlist comparison (Section 28.4).

### 24.2 What failed

- Predicting beats; differential pairs for features; a linear regulator for the 0.9 V supply; correlation with Python as a quality goal; trusting a script's accuracy without simulating the netlist; comparing a drawing with a schematic written by the same script; trusting a checking tool that was never shown a wrong layout.

### 24.3 Why simpler circuits stayed

A capacitor does not drift, has no offset and needs no bias. The delay cell with one transistor as comparator is less accurate than a real comparator, but its threshold follows the same reference as its current. A single positive array in layer 2 performed as well as a differential one.

### 24.4 Improvements that were rejected

Table: Rejected improvements
| Idea | Gain | Cost | Decision |
|---|---|---|---|
| 128 hidden neurons | +0.3 points at first; +0.2 on DS1 patients, within the scatter (Section 8.4) | twice the cells and energy | no |
| 12 features | +0.4 points (software) | four more circuits | no |
| Differential second layer | none | twice the cells | no |
| Class weighting | S and F recall | −0.5 to −0.8 points of accuracy | no |
| Restart on second FIRE | none measured | new sequence logic | no |
| 130 pF average capacitor | closer to the reference | area, slightly worse on held-out patients | no |

### 24.5 What this says about analog classification hardware

1. The network is the smaller problem. Most errors and most work were in the front end and at the interfaces.
2. Analog accuracy is sufficient for eight-feature classification; the class overlap in the data limits the result more than the circuit does.
3. Overall accuracy is robust against device spread, rare-class recall is not. Evaluations of analog classifiers should always show the spread per class.
4. The idle power matters as much as the energy per inference: 63 % of the energy is spent while nothing is classified.
