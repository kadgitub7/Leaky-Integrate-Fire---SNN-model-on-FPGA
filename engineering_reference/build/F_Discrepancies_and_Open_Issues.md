# Discrepancies and open issues

> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.

## 1. How to use this register

Part 2 lists statements that contradict each other and how the contradiction was settled. The more favourable number was never chosen without evidence. Part 3 lists what is missing, unverified or unsolved, with the risk it carries.

**The three entries that matter most for a publication are D19/O5 (features chosen with the test set in view), O6 (S and F recall) and O1 (ReRAM statistics).**

## 2. Discrepancies

### D1. Accuracy

- **Historical statement:** 96.12, 96.04, 94.93, 94.70 % and others in older reports
- **Latest evidence:** 95.17 % on 49,579 DS2 beats
- **Final interpretation:** Older values came from idealised calculations, best seeds, missing record 123 or a netlist that always answers S. Withdrawn
- **Source:** RES/ds2_full_report.txt; MASTER_ISSUE_LOG, AUDIT-2026-12-23
- **State:** Resolved

### D2. Number of DS2 beats

- **Historical statement:** 48,139; 48,181; 49,654
- **Latest evidence:** 49,579 scored of 49,712 annotated
- **Final interpretation:** 48,139 and 48,181 lack record 123; 49,654 excluded fewer edge beats; 49,579 excludes the first 3 s and first and last beats
- **Source:** REF/data/dataset_facts.json
- **State:** Resolved

### D3. Feature validation

- **Historical statement:** All features must reach rank correlation 0.97, 225 mV range
- **Latest evidence:** Correlations 0.46 to 0.97 with the Python formulas
- **Final interpretation:** Criterion replaced: transistors against the trained model give 0.95 to 0.998
- **Source:** RES/trig/rho_new.txt; RES/trig/cmp_sys_*.npz
- **State:** Resolved

### D4. Sample times

- **Historical statement:** R + 14/69/83 ms; +28/69/300 ms; P wave predicted at R − 206/−131 ms
- **Latest evidence:** FIRE + 14.3/60/120 ms; stored slots at mean ages 201 and 131 ms
- **Final interpretation:** Final times chosen on DS1 folds with the real detector
- **Source:** FX/exp3.py; NET fxcore
- **State:** Resolved

### D5. Activation function

- **Historical statement:** Diode-clamp ReLU, current mode; spiking neurons in the first network
- **Latest evidence:** ReLU made by a one-sided neuron output, 40 kΩ
- **Final interpretation:** ReLU is right, the circuit is different
- **Source:** NET 836; CL/net.py
- **State:** Resolved

### D6. Network

- **Historical statement:** 8→64→5 with two differential layers, 1,664 cells, 4-bit weights
- **Latest evidence:** 8→64→5 plus bias; layer 1 differential, layer 2 single; 1,477 cells; no quantisation
- **Final interpretation:** Structure confirmed, representation changed
- **Source:** CL/net.py; netlist count
- **State:** Resolved

### D7. ReRAM

- **Historical statement:** "Transistor-level ReRAM", "first foundry ReRAM classifier"
- **Latest evidence:** Behavioural source with the PDK read equation; real access transistors
- **Final interpretation:** Must be called behavioural
- **Source:** NET 800; CL/results/reram.txt
- **State:** Resolved

### D8. What was simulated together

- **Historical statement:** "Full analog" validated in November
- **Latest evidence:** Complete netlist including converter, bias, detector and all cells: four beats on 27 December
- **Final interpretation:** November claim withdrawn
- **Source:** RES/mono_final.txt
- **State:** Resolved

### D9. Energy

- **Historical statement:** 1.02 nJ, 42.9 nJ, 23 nJ per beat in older texts
- **Latest evidence:** 18.76 nJ per beat, 23.5 nW from 1.8 V
- **Final interpretation:** Includes bias, converter, idle; excludes start-up and programming
- **Source:** RES/ds2_full_report.txt
- **State:** Resolved

### D10. Same data for all results

- **Historical statement:** Assumed
- **Latest evidence:** Same split, exclusions and mapping since 24 December; the 47 front-end beats and the November results used other subsets
- **Final interpretation:** Compare only results since 24 December
- **Source:** REF Chapter 6
- **State:** Resolved

### D11. 49 or 47 front-end beats

- **Historical statement:** "49-beat validation"
- **Latest evidence:** 49 beats simulated, two from DS1 record 208
- **Final interpretation:** 47 DS2 beats in the report
- **Source:** RES/trig/cmp_sys_*.npz
- **State:** Resolved

### D12. Gain of lead 2

- **Historical statement:** 95; 88; 64.6
- **Latest evidence:** 96 at 10 Hz with real load; 88 in the fitted model; 64.6 only with a 6 pF bench load
- **Final interpretation:** 96 at low frequency, bandwidth about 50 Hz
- **Source:** REF 9.4
- **State:** Resolved

### D13. High-pass comment

- **Historical statement:** Netlist comment: 10 pF, 0.5 Hz
- **Latest evidence:** 6 pF, 1.4 Hz
- **Final interpretation:** Comment is outdated, devices are right
- **Source:** NET 427
- **State:** Resolved, comment not changed

### D14. Name of F6

- **Historical statement:** `t_wave_80ms`
- **Latest evidence:** Sampled at 120 ms
- **Final interpretation:** Rename in publications
- **Source:** NET fxcore X61
- **State:** Resolved

### D15. Clock

- **Historical statement:** "No clock"
- **Latest evidence:** Converter clock about 1 kHz, memory clock 42 Hz
- **Final interpretation:** State both clocks
- **Source:** NET halver, fxcore
- **State:** Resolved

### D16. Slow-corner trim code

- **Historical statement:** 6 (detector team, 0.9 V)
- **Latest evidence:** 9 at 830 mV
- **Final interpretation:** Depends on supply
- **Source:** RES/trig/code_ss.txt
- **State:** Resolved

### D17. Delay legs, fast corner

- **Historical statement:** 19
- **Latest evidence:** 24
- **Final interpretation:** 24 with the real reference
- **Source:** FX/corner.py
- **State:** Resolved

### D18. Process

- **Historical statement:** 180 nm in the paper draft
- **Latest evidence:** SKY130, 130 nm
- **Final interpretation:** Draft wrong
- **Source:** NET
- **State:** Resolved

### D19. Feature selection

- **Historical statement:** Presented as unbiased
- **Latest evidence:** Candidates ranked on DS2
- **Final interpretation:** Possible optimistic bias
- **Source:** frontend_optimization.py
- **State:** **Unresolved**

### D20. DS1 class counts

- **Historical statement:** N 45,854, F 414 in an early log
- **Latest evidence:** N 45,866, F 415 in the files
- **Final interpretation:** Early log excluded edge beats (assumed)
- **Source:** REF/data/dataset_facts.json
- **State:** Unverified cause

### D21. Repository README

- **Historical statement:** Describes a digital integrate-and-fire neuron
- **Latest evidence:** Project is the analog classifier
- **Final interpretation:** README extended by a pointer to the analog project; the old text stays
- **Source:** README.md
- **State:** Solved 28 December

### D22. Netlist of the headline results

- **Historical statement:** One netlist assumed
- **Latest evidence:** 27 December for all headline numbers; corrected on 28 December
- **Final interpretation:** State the version with each number
- **Source:** FX/spice/
- **State:** Resolved; 286 beats repeated (95.17 %), four complete runs repeated with the same answers

### D23. S recall: model against transistors

- **Historical statement:** 36.4 % (36.7 % of triggered beats)
- **Latest evidence:** 46.7 % old, 52.9 % corrected netlist, estimated from 286 beats
- **Final interpretation:** Transistors give class N 2.3 to 3.3 µA less current than the model. The refitted model gives 51.69 % on all beats and agrees with the transistors in 108 instead of 73 of 110 close decisions
- **Source:** RES/ds2_transistor_class_fix.txt, RES/refit_DS2.txt
- **State:** Resolved: use the refitted model

### D24. Ten simulated chips

- **Historical statement:** 94.42 % mean, 93.63 % worst
- **Latest evidence:** 93.93 % mean, 92.98 % worst with the refitted model
- **Final interpretation:** The old model overstated the cell current at high row voltage and understated neuron offsets. Use the lower numbers for these weights; the retrained weights give 94.48 and 93.69 %
- **Source:** RES/ds2_chips_refit.txt, RES/ds2_chips_v2.txt
- **State:** Resolved

### D25. Fast corner accuracy

- **Historical statement:** 95.49 % (old classifier model)
- **Latest evidence:** 94.56 % with the refitted corner model, same weights; 95.53 % retrained
- **Final interpretation:** The old model was wrong in the cell and input stage in this corner too. Use the refitted values and name the weights
- **Source:** RES/corscore_ff.txt
- **State:** Resolved

## 3. Open issues

Table: Open issues, risk high
| No | Kind | Issue | Consequence | Needed |
|---|---|---|---|---|
| O1 | Missing evidence | No measured ReRAM statistics of SKY130 used; spread from another process | Calculated: harmless up to about 6 µS; at 10 µS the mean chip loses 2 points and V recall varies from 25 to 96 % | Data of Didin et al. or own test structures; repeat ten chips |
| O2 | Not designed | Programming drivers, selection, verify loop | Weights cannot be written | Circuit design |
| O3 | Circuit | Detector misses or delays small beats at 830 mV in the slow corner | 4 to 7 % of beats lost, DS2 87 to 90 % | Comparator change, higher supply, or narrower specification |
| O4 | Layout | Extractor drawing loses 10 to 19 % of small features, delays off | Not usable | Second drawing from compact cells |
| O5 | Method | Feature set and network size chosen with DS2 in view | Possible optimistic bias | Repeat on DS1 folds; second database |
| O6 | Performance | S recall 51.7 % (42.7 % without record 232), with the retrained weights 34.0 % (37.3 %); F recall 17.5 and 18.6 % | Not usable for these classes | Class weighting chosen on DS1; new rhythm feature; more data |

Table: Open issues, risk medium
| No | Kind | Issue | Consequence | Needed |
|---|---|---|---|---|
| O7 | Performance | S recall between 7 and 86 % over ten chips (retrained 9 to 79 %); mean accuracy 93.93 %, retrained 94.48 %, worst 93.69 % | Chips behave differently | Calibration of five bias cells per chip: recovers about half of the loss in the model (Section 22.10); needs test access and programming |
| O8 | Not designed | Storage and measurement of trim codes | Detector needs trim in corners | Tester procedure, fuses or ReRAM bits |
| O9 | Missing evidence | Complete netlist never started from 0 V | Start-up of the whole chip unproven | Start-up run in corners |
| O10 | Missing evidence | Complete netlist: only single beats, typical corner | No statistics, no sequence of beats | Several beats, corners |
| O11 | Missing evidence | Noise of front-end followers, timers and of the decision circuit not simulated (classifier blocks done, harmless, Section 17.5) | Unknown extra errors at close decisions | Noise analysis |
| O12 | Missing evidence | No mismatch in the complete front end | Offsets may add | Monte Carlo of the front end |
| O13 | Missing evidence | Resistance of the supply and of the wires between blocks (arrays calculated, harmless, Section 17.4) | Voltage drop at 1.4 mA pulses unknown | Routing, then extraction with resistance |
| O14 | Missing evidence | Electrode impedance, protection diodes, motion | Input behaviour unknown | Electrode model, ESD design |
| O18 | Unverified | Numbers marked † in the literature tables | Secondary sources | Read the originals |
| O22 | Claim | Priority ("first") claims; EKGNet [15] already has an ADC-free chain on silicon | Not defensible | Systematic search before any claim |

Table: Open issues, risk low
| No | Kind | Issue | Consequence | Needed |
|---|---|---|---|---|
| O15 | Circuit | R amplitude (F8) compressed in the slow corner, gain 0.53 | Changes F8, small effect on accuracy | More headroom in the follower |
| O16 | Circuit | Fast corner: about 36 nJ per beat, classifier 13 nJ | Energy goals missed there | Lower classifier bias in fast corner |
| O19 | Unverified | Volume and pages of reference [18]; the Crossref record also has only the early-access pages 1 to 12 | Incomplete citation | Check at the publisher |
| O20 | Missing file | Scripts of two early detector studies were in a temporary folder and are lost | Results cannot be reproduced | None; do not cite them |
| O21 | Unverified | Why complete runs differ from the model by up to 30 mV | Unknown error source | Runs with one condition changed at a time |
| O23 | Documentation | F6 name and high-pass comment outdated (the repository README now points to this reference) | Confusion | Edit |
| O26 | Modelling | The refitted model holds inputs constant outside the range of its 16 calibration beats (3.2 % of DS2 beats) | Current errors of several µA on unusual beats; at most 0.14 points of accuracy | Calibration beats at the ends of the input range (DS1) |
| O27 | Circuit | Slow corner: F5 jumps by 40 to 230 mV at the wake-up when the stored P-wave level is above about 400 mV | Fewer than 0.1 % of beats | Higher gate voltage or a complementary read switch |


## Chapter 28. Remaining engineering work

**Status: not ready for fabrication.**

### 28.1 Priorities by technical risk

Table: Remaining work, highest risk first
| Priority | Topic | State today | Why it is a risk | What must be done |
|--:|---|---|---|---|
| 1 | ReRAM device statistics | PDK equation; spread borrowed | If the real spread is 10 µS instead of 3.9, the mean chip loses 2 points and V recall varies from 25 to 96 % (Section 17.2) | Measured SKY130 data in training and chips; own test structures |
| 2 | ReRAM programming | One cell simulated | No weights without it | Drivers for 2.4 to 3.3 V, selection, verify loop, isolation from the 1.8 V circuits |
| 3 | Slow corner, low supply | Detector late or blind on small beats | 4 to 7 % of beats lost | New comparator, higher internal supply, or ±3 % input specification |
| 4 | Extractor layout | First drawing loses 10 to 19 % of small features and changes delays | Not usable as drawn | Second drawing from compact cells (28.4) |
| 5 | Trim | Pins set by hand | Detector needs it in every corner | Measurement method on the tester, storage, procedure |
| 6 | Start-up of the complete chip | Blocks only | Mutual dependence of clock, reference and supply | Simulation from 0 V in all corners |
| 7 | Mismatch of the whole system | Parts only | Errors may add | Monte Carlo of the front end with the detector; statistics in the model |
| 8 | Electrodes and input protection | Ideal voltage sources | Impedance, polarisation, ESD diodes with leakage above the femtoampere level of the amplifier | Electrode model; protection design; leakage test |
| 9 | Noise | Amplifier input and classifier blocks simulated; classifier noise is harmless (17.5) | Small currents in the front end mean slow, noisy nodes | Noise simulation of followers, timers, comparators |
| 10 | Supply routing, wire resistance | Arrays calculated and harmless (17.4); supply not analysed | 1.4 mA pulses on the classifier supply | Power grid, voltage drop, decoupling |
| 11 | Temperature | 37 and 45 °C mostly | Storage and skin range 20 to 45 °C | Sweep with fixed trim |
| 12 | Long-term stability | – | Drift of ReRAM, bias stress | Retention data; recalibration plan |
| 13 | Full-system test | 4 beats | – | Several beats, artefacts, power cycles |

### 28.2 What is done for each topic of the brief

Table: Topic status
| Topic | Status |
|---|---|
| Slow and fast corner end to end | Front end and classifier on transistors, DS2 in the corner model; **not** the complete netlist in one run |
| Bias trimming | Codes found per corner; mechanism missing |
| Monte Carlo mismatch | Classifier 8 chips on transistors; extractor 8; detector 100 (model); system 10 (model) |
| Layout | 0.88 V blocks, arrays and decision circuit drawn; no assembly |
| Parasitic extraction | Capacitance of drawn blocks; no resistance |
| Power distribution | Not started |
| Crossbar layout | Drawn, rule-checked |
| Programming circuitry | Not started |
| Device characterisation | Not started |
| Startup robustness | Converter and reference alone |
| Temperature | Detector 25 to 45 °C, converter 20 to 45 °C, classifier 0 to 50 °C (earlier weights) |
| Supply variation | ±5 % together with corners; detector 0.81 to 0.99 V |
| Noise | 11 µV at the input; classifier blocks simulated |
| Long-term stability | Read disturb only |
| Input interface | Assumed ideal |

### 28.3 Input assumptions

The simulations assume two differential leads with 0.3 V common level and negligible source impedance. Dry electrodes have impedances of 0.1 to several MΩ (**theoretical**, typical textbook range). With 34 pF input capacitance the corner is far above 150 Hz (4.7 kHz at 1 MΩ, **calculated**), so attenuation is small, but noise and motion are not modelled. Mains hum of 50 µV reduces the share of triggers within 1 ms to 62.6 % (**modelled**).

### 28.4 Layout status

![Floor plan with the areas of the drawn blocks](../figures/floorplan.png)

Table: Drawn blocks
| Block | Area | Rule check | Schematic match | Effect of wiring |
|---|--:|---|---|---|
| `fe9` | 0.163 mm² | clean | yes | Gain 112.7 → 99.4 → **112.4** after redrawing with shields |
| `fe2` | 0.133 mm² | clean | yes | −2.8 % gain |
| `fxcore` | 0.645 mm² | clean | yes | **Loses 10 to 19 % of features; delays +43 % on the smallest capacitor. Must be redrawn** |
| Detector | 0.298 mm² | clean | yes | not evaluated end to end |
| `iref9`, `bias9` | 0.054, 0.026 mm² | clean | yes | – |
| Crossbars | 0.005 + 0.002 mm² | clean | yes | 52 to 55 fF per row, 14 to 49 fF per column (500 and 100 to 300 assumed) |
| `wta` | 0.012 mm² | clean | yes | same decision in 16 of 16 beats |
| Converter, classifier amplifiers | – | not drawn | – | – |

Drawn so far: 1.34 mm². Estimated chip: 2.66 mm² (**estimated**, `LAY/README.md`). "Clean" refers to the Magic rule deck, "match" to Netgen. A foundry sign-off deck was not used.

### 28.5 Missing before any tape-out decision

1. All blocks drawn, assembled, extracted with resistance and simulated.
2. Corners with mismatch at the level of the complete front end.
3. ReRAM test structures measured.
4. Programming path.
5. Pads, protection, trim, test modes.
6. A test plan: how does one check 10 pA circuits on a wafer prober?

A reasonable first silicon would **not** be the complete system but a test chip with amplifier, detector, extractor, one small ReRAM array and accessible nodes.