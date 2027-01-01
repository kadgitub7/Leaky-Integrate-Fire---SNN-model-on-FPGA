# Part IV. Individual feature implementation reference

**How to read the cards.** Each feature has the same structure: circuit, equation and timing, class statistics, comparison of model and transistors, connection to the classifier, failures.

- *Class statistics* are the voltages at the feature pin relative to `vcm` for all triggered DS2 beats (**modelled**, `REF/data/feature_facts.json`). *Separation d* is the difference of the means divided by the pooled standard deviation. *AUC* is the probability that a random beat of the class can be told from a random N beat by this feature alone: 0.5 is useless, 1 is perfect.
- *Transistors against model* uses all 49 beats whose front end was simulated with transistors (Section 22.2), with the same FIRE time in both (**measured**, `RES/trig/cmp_sys_*.npz`).
- *Correlation with the Python reference* is a rank correlation over all DS1 beats that had a trigger (`RES/trig/rho_new.txt`).

![Feature voltages in a complete-netlist run: ramp, hold and difference nodes, record 232](../figures/wave_interval.png)

Table: Transistors against model, 49 beats, mV
| | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Mean difference | −0.1 | −1.0 | 6.2 | 4.9 | −0.6 | 0.1 | −2.1 | 2.2 |
| rms difference | 0.9 | 1.4 | 7.8 | 6.3 | 2.5 | 1.6 | 3.4 | 4.4 |
| Worst | 2.6 | 3.7 | 20.7 | 16.8 | 12.1 | 5.6 | 9.4 | 15.5 |
| Range used (99 % of DS1) | 167 | 222 | 520 | 252 | 96 | 160 | 530 | 508 |
| rms / range | 0.5 % | 0.6 % | 1.5 % | 2.5 % | 2.6 % | 1.0 % | 0.6 % | 0.9 % |
| Rank correlation | 0.998 | 0.998 | 0.970 | 0.952 | 0.984 | 0.995 | 0.997 | 0.998 |

The model reproduces the circuit within 0.5 to 2.6 % of the range. This table is the basis for using the model for statistics.

## F1: RR deviation

**Circuit.** Section 9.7, figure "RR timer, F1 and F2". Netlist `NET`, `fxcore`:

```
Xt6 f0 b1 cap_mim w=31.62 l=31.62     * 2 pF, the difference capacitor
Xt7 f0 idle vcm frs                   * top plate to vcm between beats
Xt8 b1 rr bd bdb vdd fswb             * bottom plate to the new interval
Xt9 b1 em bdb bd vcm vdd ftsw         * bottom plate to the average
Xte em 0  cap_mim w=122.47 l=122.47   * 30 pF, holds the average
```

$$ F_1=v_{new}-E,\qquad E\leftarrow E+\tfrac{1}{16}\left(v_{new}-E\right) $$

**Timing.** Formed a few microseconds after FIRE, held for 122 ms. The average is updated when the sequence ends.

**Input and output waveform.** See the figure above: the ramp `rm`, the hold node `rr`, the average `em` and pin `f0`.

Table: F1, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | 4.0 | 28.7 | −5.3 to 6.5 | −33.0 to 66.9 | – | – | 3.1 |
| S | 1,816 | −48.9 | 20.8 | −59.0 to −39.2 | −93.0 to −10.3 | 2.11 | 0.98 | −33.6 |
| V | 3,161 | −34.1 | 21.2 | −46.5 to −23.2 | −72.8 to −0.2 | 1.51 | 0.94 | −34.7 |
| F | 382 | −0.1 | 12.2 | −2.4 to 0.9 | −7.2 to 7.3 | 0.19 | 0.54 | −2.6 |

*1.4 % of the DS2 beats lie beyond the input range and are clipped (0.7 % on DS1).*

**Correlation with the Python reference:** 0.946. It is below the old goal of 0.97 on purpose: the reference averages over about 67 beats, the circuit over 16. On held-out patients the shorter memory was slightly better.

**Robustness.** Trigger jitter of 1 ms changes F1 by 0.18 mV of 167 mV range. The slope of the ramp changes with the corner, but the input range of the classifier does not follow; this is one of the reasons for the bias trim.

**Failures and limits.** In a run of S beats the average moves towards the short interval, so later beats of the run look less early. Record 232 shows this (Section 23.1). A pause of several seconds saturates the ramp; the value is limited, not wrong in sign.

**To the classifier.** Pin `f0` → input channel 0, row pair `rp0`/`rn0`. Centre 6.2 mV, half range 91.7 mV.

## F2: RR difference

**Circuit.**

```
Xt3 rm rr ps psb vcm vdd ftsw         * ramp shared with the hold capacitor
Xth rr 0  cap_mim w=63.25 l=63.25     * 8 pF
Xt4 f2 rr cap_mim w=22.36 l=22.36     * 1 pF
Xt5 f2 idle vcm frs
```

$$ F_2=v_{new}-H,\qquad v_{new}=\frac{60\,v+8\,H}{68} $$

The hold node still carries the last interval when the top plate of `Xt4` is released. Then the pulse `ps` shares the ramp with the hold node. The step of the node is the feature. **The old charge stays as 12 % of the new value**, so F2 contains a little of the beat before the last.

Table: F2, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | 4.9 | 32.3 | −4.6 to 5.9 | −34.6 to 82.0 | – | – | 4.5 |
| S | 1,816 | −41.6 | 48.1 | −64.1 to −10.6 | −151.7 to −0.6 | 1.14 | 0.90 | −26.9 |
| V | 3,161 | −38.9 | 25.0 | −52.8 to −27.8 | −83.2 to 2.7 | 1.52 | 0.93 | −42.2 |
| F | 382 | 0.5 | 12.9 | −2.6 to 2.0 | −11.8 to 17.1 | 0.18 | 0.53 | −12.2 |

*1.5 % of the DS2 beats lie beyond the input range and are clipped (0.5 % on DS1).*

**Correlation with the reference:** 0.935.

**Failures and limits.** Only the first beat of a run stands out. During atrial fibrillation (records 202, 210, 219, 221, 222) intervals change at every beat and F2 is noise. In record 222 this contributes to the 61 N beats called S.

**To the classifier.** Pin `f2` → channel 2. Centre 8.5 mV, half range 122 mV.

## F3: change of the R amplitude, lead 1

**Circuit.** Section 9.8.

```
Xl02 f7 0  cap_mim w=54.77 l=54.77    * 6 pF hold, this node is F8
Xl03 f7 m0 upd updb vcm vdd ftsw      * after the beat: store
Xl04 m0 0  cap_mim w=22.36 l=22.36    * 1 pF, last beat
Xl05 f5 b2 cap_mim w=22.36 l=22.36    * 1 pF, difference
Xen0 b2 en f7 0 nfet w=0.42 l=0.5     * strong switch while the classifier is awake
```

$$ F_3=s_i-m,\qquad m\leftarrow \tfrac34 s_i+\tfrac14 m $$

Table: F3, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | 12.2 | 49.6 | −3.0 to 13.1 | −30.6 to 218.8 | – | – | 7.9 |
| S | 1,816 | 2.6 | 20.5 | −5.5 to 10.6 | −37.5 to 48.1 | 0.25 | 0.56 | 5.8 |
| V | 3,161 | −118.4 | 168.6 | −247.5 to −2.2 | −391.9 to 172.4 | 1.05 | 0.77 | −53.6 |
| F | 382 | 18.6 | 52.9 | 10.5 to 38.3 | −90.9 to 58.1 | 0.12 | 0.74 | 32.8 |

*2.1 % of the DS2 beats lie beyond the input range and are clipped (0.6 % on DS1).*

**Correlation with the reference:** 0.691 raw, 0.882 when the reference gets the same high-pass. The raw reference contains baseline drift, which the circuit removes.

**Failures and limits.** Large steps up to several hundred millivolts occur with electrode motion. After a V beat the *next* N beat also shows a large F3 with opposite sign; the network has to learn this together with F8. The mean difference of +6 mV between transistors and model comes from switch charge at high node voltages and is small against the range.

**To the classifier.** Pin `f5` → channel 5. Centre −17.7 mV, half range 286 mV.

## F4: change of the R amplitude, lead 2

**Circuit.** Same as F3 on lead 2 (`Xl11`–`Xl18`, `Xen1`). The classifier's input stage takes the magnitude (`rect`, `NET:1090`), because a change in either direction is suspicious.

$$ x_4=2\min\left(\frac{4|F_4|}{h_4},4\right)-4 $$

Table: F4, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | −2.9 | 27.5 | −5.7 to 5.5 | −77.5 to 33.6 | – | – | 2.5 |
| S | 1,816 | 1.6 | 11.7 | −2.4 to 5.0 | −16.9 to 23.5 | 0.34 | 0.61 | 4.9 |
| V | 3,161 | 52.3 | 87.3 | −6.6 to 115.2 | −89.2 to 218.4 | 1.44 | 0.88 | −18.9 |
| F | 382 | −11.1 | 50.0 | −30.9 to −8.3 | −49.0 to 154.7 | 0.54 | 0.81 | −26.5 |

*2.0 % of the DS2 beats lie beyond the input range and are clipped (0.8 % on DS1).*

**Correlation with the reference:** 0.683 raw, 0.815 with high-pass.

**Failures and limits.** Lead 2 is not the same electrode position in all records (V5 in 100 and 123, V2 in 103 and 117, V4 in 124, MLII in 114). The sign of the change therefore has no fixed meaning. The mean of the V class is −19 mV in DS1 and +52 mV in DS2. The rectifier makes this harmless.

**To the classifier.** Pin `f1` → channel 1 through the rectifier. Half range 136 mV, range starts at zero.

## F5: P wave

**Circuit.** Section 9.10. The feature capacitor is 2 pF:

```
X55 f3 b5 cap_mim w=31.62 l=31.62
X56 f3 idle vcm frs
X57 b5 lb bdb bd vdd fsw              * baseline slot, p-9
X58 b5 la bd bdb vdd fswl             * P-wave slot, p-6 (low threshold since 28 December)
```

$$ F_5=s(R-131\,\text{ms}\pm12)-\overline{s}(R-201\,\text{ms}\pm12) $$

Table: F5, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | 3.7 | 14.6 | −5.1 to 12.4 | −25.3 to 32.8 | – | – | −0.0 |
| S | 1,816 | −1.3 | 12.9 | −2.1 to 2.7 | −26.1 to 16.0 | 0.37 | 0.60 | −10.8 |
| V | 3,161 | 6.4 | 29.1 | −10.1 to 23.9 | −55.1 to 60.1 | 0.12 | 0.52 | −7.8 |
| F | 382 | 22.1 | 13.4 | 15.0 to 31.0 | −3.8 to 45.6 | 1.31 | 0.84 | 15.4 |

*1.5 % of the DS2 beats lie beyond the input range and are clipped (0.8 % on DS1).*

**Correlation with the reference:** 0.821 raw, 0.866 with high-pass.

**Robustness.** The age of the slots depends on the phase of the free-running clock. In transistor runs shifting the phase changed F5 by 2 to 20 mV, depending on how steep the ECG is at that moment (`RES/cmp_final.txt`). This is part of the training data.

**Failures and limits.** The sample time is fixed. A P wave that comes earlier (long PR interval) or that is hidden in the T wave of an early beat is missed. At short intervals the "baseline" sample lies on the last T wave. F5 changes accuracy by only 0.14 points but the F recall by 16.

**To the classifier.** Pin `f3` → channel 3. Centre −7.2 mV, half range 53 mV. It is the feature with the smallest signal and therefore the largest relative error.

## F6: level after the QRS

**Circuit.** One switch and one capacitor:

```
X61 e0 f4 q83b q83d vdd fsw           * follows until +120 ms (net names still say 83)
X62 f4 0  cap_mim w=31.62 l=31.62     * 2 pF
```

$$ F_6=s(R+120\ \text{ms}) $$

Table: F6, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | −13.3 | 17.0 | −24.3 to −3.0 | −45.0 to 19.5 | – | – | −8.4 |
| S | 1,816 | 0.1 | 10.1 | −0.1 to 5.2 | −24.4 to 9.4 | 0.96 | 0.77 | 0.3 |
| V | 3,161 | 0.1 | 74.0 | −69.3 to 71.1 | −159.7 to 89.7 | 0.25 | 0.57 | −38.4 |
| F | 382 | −67.7 | 32.9 | −89.0 to −48.9 | −131.5 to 6.0 | 2.08 | 0.95 | −40.8 |

*2.7 % of the DS2 beats lie beyond the input range and are clipped (0.6 % on DS1).*

**Correlation with the reference:** 0.462 raw, 0.805 with high-pass. The reference samples at 80 ms, so a low value is expected. It was 0.97 with the old sample time.

**Why 120 ms.** With the real detector, triggers move by milliseconds and sometimes to a second peak. At 80 ms the ECG of a wide beat is still steep. On held-out DS1 patients the later sample recovered nearly all of the loss: 91.71 → 93.25 %.

**Failures and limits.** V beats have a wide spread with both signs. The mean of the V class is −38 mV in DS1 and 0 mV in DS2. F6 is still the most important feature for V, because the network combines it with F7 and F8.

**To the classifier.** Pin `f4` → channel 4. Centre −24 mV, half range 88 mV.

## F7: slope after the peak

**Circuit.**

```
X71 e0 h7 q69b q69d vdd fsw           * bottom plate follows until +60 ms
X72 h7 0  cap_mim w=31.62 l=31.62     * 2 pF
X73 f6 h7 cap_mim w=22.36 l=22.36     * 1 pF
X74 f6 q14b vcm frs                   * top plate released at +14 ms
```

$$ F_7=s(R+60\ \text{ms})-s(R+14\ \text{ms}) $$

The top plate is released at +14 ms, while the bottom plate follows the signal. From then on the pin shows the change since +14 ms, until the bottom plate is frozen at +60 ms. One capacitor thus makes a difference in time without a second sample.

Table: F7, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | −48.3 | 54.3 | −92.1 to −1.2 | −148.6 to 33.5 | – | – | −53.6 |
| S | 1,816 | 10.3 | 34.4 | 13.2 to 28.2 | −95.6 to 36.3 | 1.29 | 0.85 | 3.8 |
| V | 3,161 | −34.1 | 173.6 | −156.6 to 132.9 | −382.1 to 180.7 | 0.11 | 0.53 | −102.4 |
| F | 382 | −234.5 | 85.5 | −289.8 to −186.5 | −366.2 to −18.1 | 2.60 | 0.95 | −106.0 |

*0.7 % of the DS2 beats lie beyond the input range and are clipped (0.5 % on DS1).*

**Correlation with the reference:** 0.965.

**Failures and limits.** The first sample lies on the falling edge of the R wave: a FIRE pulse 5 ms early changed F7 by 68 mV in a complete run of record 213 (27 December; the early pulse itself was a simulation artefact, Section 23.15). F beats of DS1 have a mean of −106 mV, those of DS2 −234 mV. The network learned the first and meets the second (Section 23.2).

**To the classifier.** Pin `f6` → channel 6. Centre −132 mV, half range 291 mV.

## F8: R amplitude

**Circuit.** The hold node `f7` of Section 9.8. No additional device.

$$ F_8=s(R) $$

Table: F8, voltage relative to vcm by class, DS2 (DS1 mean in the last column), mV
| Class | Beats | Mean | SD | Middle half | 95 % of beats | d to N | AUC | DS1 mean |
|---|--:|--:|--:|---|---|--:|--:|--:|
| N | 44,067 | 159.4 | 63.3 | 110.2 to 206.6 | 46.1 to 268.9 | – | – | 147.5 |
| S | 1,816 | 88.3 | 39.2 | 68.7 to 94.5 | 45.4 to 200.5 | 1.35 | 0.83 | 118.2 |
| V | 3,161 | 26.9 | 169.2 | −155.9 to 172.6 | −175.9 to 281.8 | 1.04 | 0.69 | 93.3 |
| F | 382 | 273.9 | 64.4 | 271.7 to 300.6 | 62.2 to 324.5 | 1.79 | 0.94 | 198.2 |

*0.4 % of the DS2 beats lie beyond the input range and are clipped (0.3 % on DS1).*

**Correlation with the reference:** 0.884 raw, 0.995 with high-pass: this is the reference value, filtered.

**Failures and limits.** Amplitude depends on the patient and the electrode more than on the class. The slow corner at 830 mV compresses tall beats, because the follower runs out of voltage: gain falls to 0.53 of the typical value and the mean shifts by +34 mV (**measured**, Section 23.13).

**To the classifier.** Pin `f7` → channel 7. Centre 110 mV, half range 279 mV. The input stage takes little charge from the 6 pF node, so this channel has the smallest wake-up gain (0.043).

## From feature to classifier input

Table: Why each feature is scaled as it is
| Step | Circuit | Reason |
|---|---|---|
| Centre | Resistor string from the 0.45 V reference makes a level per channel | The network's inputs should be symmetric |
| Gain | Ratio of resistors in the inverting row drivers | Each feature should use ±150 mV |
| Limits | Row driver output swing | Outliers must not dominate |
| Two rows per feature | Second inverting driver | Weights of both signs (Chapter 14) |
| Rectifier, F4 only | One-sided buffer | Sign carries no information |

The resistor values follow from `RES/iface.npz` when the netlist is exported. **Changing the calibration means changing resistors, not firmware.**
