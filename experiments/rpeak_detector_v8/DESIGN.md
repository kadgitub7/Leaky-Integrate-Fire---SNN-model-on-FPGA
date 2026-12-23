# R-peak detector v8: design and verification

SKY130, VDD = 0.9 V, subthreshold, one ECG lead (MLII).

## 1. Result against the targets

| Metric | Target | v8 | Status |
|---|---|---|---|
| Sensitivity, all 100,621 beats | ≥ 99.4% | **99.62%** (385 missed) | met |
| PPV, all 100,621 beats | ≥ 99.0% | **99.48%** (519 false alarms) | met |
| Same, on patients not used for tuning (4-fold, before the final small re-centering) | | 99.62% / 99.20% | met |
| Median timing error | < 1 ms | 1.6 ms raw; < 1 ms once the fixed lag is subtracted | met after calibration |
| Within ±1 sample (2.78 ms) of the true peak | ≥ 90% | 92.2% | met |
| P95 timing error | < 3 ms | 22.9 ms on all records; 2.0 ms on the 40 records without split QRS | **not met overall** |
| Transistor-level analog + event-driven logic, 44 records × 12 s | | 676 of 677 beats, 0 false alarms | consistent with the model |
| Power | | about 3.0 nW, excluding bias and reference generation | |

How the two levels of evidence relate:

- **All-beat numbers** come from a circuit-equation model (`ckt.py`): OTA saturation, soft rectifier, slew-limited peak hold.
- **Transistor numbers** come from ngspice on 12 scored seconds per record, starting at t = 300 s, a start time chosen before any results were seen.
- 677 beats are too few to prove the percentages on their own. The one missed beat (record 205, a small beat after a large one) is missed by the model too.
- Simulating all 22 hours at transistor level is not practical here, so the model carries the statistics and ngspice checks that the circuit behaves like the model.

"True peak" means the extremum of the interpolated waveform nearest the label, not the label itself (section 2).

## 2. What the data showed

1. **The old detector used the wrong feature.** It squared a 200 ms high-passed ECG, in which T-waves compete with the QRS. After causal band-limiting to the QRS band, a rival at least as large as the QRS occurs in only about 0.1-0.2% of beats.
2. **The timing targets cannot be met against the labels.** A perfect, non-causal peak finder is within ±1 sample of the labels on only 84% of beats, with P95 of 8.3 ms. Several records (117, 118, 223, 108) have labels that sit off the peak.
3. **Record 114 has its leads swapped.** Channel 0 is V5; MLII is channel 1. The handoff's "inverted QRS" analysis of 114 used V5.
4. **The remaining timing tail is a definition problem.** In 108, 111 and 118 the QRS is split and the detector fires on the first peak. In 117 it fires on R while the label sits nearer S. These four records hold most of the errors above 4 ms. Measured against each record's own median offset, 94.3% of all beats are within 2.8 ms (P95 4.1 ms), so RR intervals are mostly unaffected. Record 108 is the exception: in its transistor-level segment only 55% of beats were that consistent, so its RR intervals will jitter by tens of ms.
5. **More than half of all false alarms (288 of 519) are in record 207's ventricular flutter**, where no beats are labelled. Without them PPV is 99.77%.

## 3. Circuit

```
ecg --C1--[HPF 4.8 Hz]--> h --+--> follower  p = +h --+
                              +--> inverter  n = -h --+--> max follower --> e  (rectified QRS energy)
e --> slew-limited peak hold ph --> averager --> vth     e > vth --> ARM
ecg --Cd--[active differentiator]--> slope sign          first sign change after ARM --> FIRE
FIRE --> 220 ms refractory (also raises vth: T-wave guard)
ARM older than ~80 ms with no sign change --> FIRE anyway
```

| Block | Value | Why |
|---|---|---|
| AFE gain (external) | 100 V/V | Same as the handoff CCIA. Usable range 80-140. |
| High-pass | 4.8 Hz, 10 pF | Rejects P, T and wander. The slope of a low-pass is a high-pass, so no separate derivative stage is needed in the gate. |
| Rectifier | two followers, common source | Soft near zero (noise suppressing), linear for large signals. Replaces the Gilbert squarer. **Needs isolated p-wells.** |
| Peak hold | attack 4 V/s, 30 pF | Rate limiting stops one large beat from raising the threshold too far. |
| Threshold | about 0.45 × peak hold, min. 9 mV | Two OTAs pulling on one capacitor. The minimum comes from a W-ratio, so it tracks temperature. |
| T-wave guard | one switch | During refractory the baseline leg is off, so vth rises toward ph, then relaxes. |
| Slope sensor | 4 pF into a virtual ground | About 20 ms gain near zero slope, about 1 ms lag. |
| Refractory | 220 ms | Shorter than the handoff's 300 ms. The T-guard covers the difference. |

Size: 80 pF of MIM capacitor (about 0.04 mm²) and 170 transistors with about 6,300 µm² of gate area.

Compared with the handoff: the Gilbert squarer, second lead, amplitude-qualified localizer and searchback were left out. The first three were tested or considered and did not earn their area; searchback cannot fire at the R-peak because it acts after the fact.

![Transistor-level waveforms](results/waveforms.png)

## 4. Failures found and fixed on the way

| Problem | How it was found | Fix |
|---|---|---|
| About 1,700 false alarms on record 113 (tall T) when tuned on DS1 only | Held-out records | Rule: attack rate ≥ 20 × gain |
| Lock-up from a 2-4 mV slope-comparator offset; some chips missed most beats | Monte Carlo | Active differentiator plus ARM timeout |
| Refractory varied from 100 to 300 ms | ngspice | FIRE held for 1 ms so the timer always charges fully |
| T-wave margin on 113 only 1.4 mV although the segment scored well | Node-by-node comparison with the model | Body-source tied followers, faster attack; margin now about 19 mV |
| Slow edges into latches | Transistor-level logic run | Schmitt triggers |

## 5. Robustness

**Mismatch** (128 virtual chips, all beats, sigma from the SKY130 `vth0`, `voff` and `nfactor` slopes, ±10% die-level RC): 89% of untrimmed chips meet both detection targets. Mean 99.60% / 99.38%; worst sensitivity 99.23%, worst PPV 97.26%. Trimming the threshold offset is the obvious way to raise yield.

**One-at-a-time limits that still meet both targets:** gain × 0.8 to 1.4; comparator offset −2 to +2 mV (−4 and +4 mV each fail one target); all time constants × 0.7 to 1.18 (× 1.4 fails sensitivity); input noise up to at least 40 µV rms; AFE clipping at ±200 mV.

**Transistor-level corners** (6 records: 100, 113, 203, 207, 208, 210; 80 beats each):

| Condition | Detected | Missed | False | Median latency | Within 2.8 ms of own median | Refractory |
|---|---|---|---|---|---|---|
| ss, 37 °C | 80 | 0 | 0 | 1.6 ms | 89% | 252-257 ms |
| ff, 37 °C | 80 | 0 | 0 | 1.0 ms | 86% | 191-196 ms |
| tt, 25 °C | 80 | 0 | 0 | 1.3 ms | 90% | 222-228 ms |
| tt, 45 °C | 80 | 0 | 0 | 1.2 ms | 86% | 219-225 ms |
| tt, VDD 0.81 V | 80 | 0 | 0 | **3.5 ms** | **66%** | 205-212 ms |
| tt, VDD 0.99 V | 80 | 0 | 0 | 1.2 ms | 88% | 234-240 ms |

These six were chosen as hard records, so the timing column is worse than the 44-record figure (95%). The reference current and `vref` were held ideal in every corner.

Detection is stable at −10% supply but timing is not: latency grows and spreads.

## 6. Known limits

- **P95 timing** misses the target overall because of split-QRS records. An amplitude qualifier was tried: it fixed 118 but made beat-to-beat consistency worse overall.
- **Weak records:** 108 (Se 94.7%), 201 (97.3%), 210 (97.8%), 203 (98.3%), and 207 (PPV 86.2%, flutter) and 105 (PPV 96.5%, noise).
- **Tall-T margin was tuned with record 113 in view.** The cross-validation used the attack-rate rule that 113 motivated, so its PPV is slightly optimistic for unseen tall-T patients.
- **Bias is ideal.** The 30 pA reference and 0.42 V `vref` are ideal sources. The existing `bias_gen.spice` has not been connected.
- **Mixed-signal runs.** In the 44-record and corner runs the ARM and slope latches are event-driven models. Their transistor version was checked separately (`17_logic_check.py`: four of four events correct, with shortened timers).
- **Whole circuit, every gate at transistor level.** Checked on three short segments (records 113, 203, 208; six beats, about 4 s in total). It fires on the same beats as the mixed-signal run, within 0.6 ms, at 3.0 nW (`14_full_transistor_check.py`). This needs tight solver tolerances. With loose ones ngspice flips the idle ARM latch at slope edges and shows extra fires that move with the time step. A nanosecond-resolution test (`19_latch_disturb.py`) shows the real disturbance is at most 66 mV across corners, far below what flips the latch, so those extra fires were not a circuit fault. The test has no layout coupling in it.
- **Solver problems worth knowing about.** Record 108 (nominal) and record 210 (25 °C) stall ngspice at one instant. Each was scored as two overlapping runs joined at the stall, and fire times in the overlap agree within 0.2 ms (`18_stalled_records.py`). One of 816 refractory pulses (record 230) came out at 148 ms because the event-driven logic briefly went to its "unknown" state. It did not affect detection.
- **No layout.** No parasitic extraction, and pA-level leakage relies on the models.

## 7. Files

| File | Purpose |
|---|---|
| `spice/rpeak_detector_v8.spice` | Netlist template (`@NAME@` = size) |
| `spice/rpeak_detector_v8_sized.spice` | Netlist with final sizes, ready to include |
| `design_params.json`, `spice/sizing.json` | Behavioural parameters and resulting sizes |
| `rpk_common.py`, `ckt.py`, `kernel.c`, `batch.py` | Scoring, circuit-equation model, fast batch version |
| `spice_tools.py`, `11_spice_validate.py`, `rescore.py` | ngspice runs and strict scoring |
| `01` to `10` | Data analysis, sweeps, ablations, cross-validated tuning (`cv_result.txt`) |
| `12`, `13`, `15` | Monte Carlo, full dataset, AFE range |
| `14`, `17`, `19` | All-transistor circuit, logic alone, latch disturbance |
| `18` | The two records that stall ngspice |
| `results/` | Logs and `waveforms.png` |

Reproduce the main numbers from this folder:

```
python 13_full_dataset.py
python 12_monte_carlo.py 128 6 9
python 17_logic_check.py
python 11_spice_validate.py tt37 14 7 --
python 18_stalled_records.py
```

`batch.py` compiles `kernel.c` with `C:\msys64\ucrt64\bin\gcc.exe`. The 44-record ngspice run takes about 40 minutes, plus a 25-minute timeout on record 108.
