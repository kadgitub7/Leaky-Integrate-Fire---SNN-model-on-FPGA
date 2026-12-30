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
- **Source:** NET 1070; CL/net.py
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
- **Source:** NET 1034; CL/results/reram.txt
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
- **Source:** NET 661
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

### D26. Fast corner, converter and total

- **Historical statement:** 57 % efficiency, about 36 nJ per beat
- **Latest evidence:** 63.3 % at 23.2 nW load, about 57 % at the real load; about 37 nJ per beat
- **Final interpretation:** The earlier run used the untrimmed bias code (clock 2,155 instead of 1,945 Hz); front-end power is now that of the final blocks
- **Source:** FX/log10/conv10_ff.txt
- **State:** Resolved

### D27. Programming circuit attached to the classifier

- **Historical statement:** 6 beats, 0.08 µA
- **Latest evidence:** 12 beats, 0.10 µA
- **Final interpretation:** A second set of six beats was run later
- **Source:** experiments/Complete_imp/programming/log
- **State:** Resolved

### D28. Drawn classifier equals the netlist

- **Historical statement:** netgen: match unique
- **Latest evidence:** A buffer was missing in the drawing and in the schematic the script wrote
- **Final interpretation:** Both sides came from the same script; an independent comparison was added
- **Source:** LAY/complete.py
- **State:** Resolved

### D29. Antenna rule

- **Historical statement:** Magic: no violation
- **Latest evidence:** 17 gates above the limit, 4 trim pins
- **Final interpretation:** Magic's command reported nothing even for a wrong test layout; own check used
- **Source:** LAY/antenna.py
- **State:** Resolved

## 3. Open issues

Table: Open issues, risk high
| No | Kind | Issue | Consequence | Needed |
|---|---|---|---|---|
| O1 | Missing evidence | No measured ReRAM statistics of SKY130 used; spread from another process | Calculated: harmless up to about 6 µS; at 10 µS the mean chip loses 2 points and V recall varies from 25 to 96 % | Data of Didin et al. or own test structures; if the real spread is 8 µS or more, retrain with it (tested on DS1: recovers 1 to 4 points, S recall falls to zero) |
| O6 | Performance | S recall 51.7 % (42.7 % without record 232), with the retrained weights 34.0 % (37.3 %); F recall 17.5 and 18.6 % | Not usable for these classes | Class weighting tested on held-out DS1 on 29 December: no useful gain (Section 25.2a of A). Needs a new rhythm feature or more patients |
| O29 | Missing work | Pads with protection, assembly of the programming circuit, density fill, signoff with the foundry deck | No tape-out | Standard work |

Table: Open issues, risk medium
| No | Kind | Issue | Consequence | Needed |
|---|---|---|---|---|
| O2 | Partly closed 29 December | Programming circuit and procedure designed and simulated (Section 13.4 of A); forming is not in the PDK model, spread assumed; cells drawn, not assembled | Yield of forming and writing unknown | Test structures; layout |
| O5 | Mostly closed 29 December | Feature set and network size chosen with DS2 in view | Repeated on DS1 patients only: network size irrelevant between 32 and 128; the sets found there are not better in the network (Section 8.4 of A). DS2 was still looked at several times | One test on a second database |
| O7 | Performance | S recall between 7 and 86 % over ten chips (retrained 9 to 79 %); mean accuracy 93.93 %, retrained 94.48 %, worst 93.69 % | Chips behave differently | Calibration of five bias cells per chip: recovers about half of the loss in the model (Section 22.10); needs test access and programming |
| O8 | Partly closed 29 December | Trim codes can be stored in ReRAM pairs with a latch (160 of 160 bits correct with mismatch, three corners); the measurement of the right code is still a proposal | Detector needs trim in corners | Tester procedure; connection to the trim pins |
| O9 | Missing evidence | Complete netlist never started from 0 V | Start-up of the whole chip unproven | Start-up run in corners |
| O10 | Partly closed 29 December | Complete netlist in one run: only single beats, typical corner | Front end: 45 windows in three corners with the final blocks; classifier in the corners. Not in one run | Several beats of the whole netlist |
| O14 | Mostly closed 29 December | Electrode impedance, protection diodes, motion | Electrode models and pad diodes simulated, harmless with short wires (Section 28.3 of A). The third electrode for the body potential is not designed; motion not tested | Bias electrode circuit |
| O18 | Unverified | Numbers marked † in the literature tables | Secondary sources | Read the originals |
| O22 | Claim | Priority ("first") claims; EKGNet [15] already has an ADC-free chain on silicon | Not defensible | Systematic search before any claim |

Table: Open issues, risk low
| No | Kind | Issue | Consequence | Needed |
|---|---|---|---|---|
| O16 | Decision needed | Fast corner (45 °C, 1.98 V): classifier 13.1 nJ, complete system about 37 nJ per beat with the final blocks | The project owner accepted 13.1 nJ on condition that the total stays within 20 to 30 nJ. In this corner it does not | Owner accepts, or slower converter clock for fast chips |
| O19 | Unverified | Volume and pages of reference [18]; the Crossref record also has only the early-access pages 1 to 12 | Incomplete citation | Check at the publisher |
| O20 | Missing file | Scripts of two early detector studies were in a temporary folder and are lost | Results cannot be reproduced | None; do not cite them |
| O21 | Unverified | Why complete runs differ from the model by up to 30 mV | Unknown error source | Runs with one condition changed at a time |
| O26 | Modelling | The refitted model holds inputs constant outside the range of its 16 calibration beats (3.2 % of DS2 beats) | Current errors of several µA on unusual beats; at most 0.14 points of accuracy | Calibration beats at the ends of the input range (DS1) |
| O27 | Circuit | Slow corner: F5 jumps by 40 to 230 mV at the wake-up when the stored P-wave level is above about 400 mV | Fewer than 0.1 % of beats | Higher gate voltage or a complementary read switch |


## Chapter 28. Remaining engineering work

**Status: not ready for fabrication.**

### 28.1 Priorities by technical risk

Table: Remaining work, highest risk first
| Priority | Topic | State today | Why it is a risk | What must be done |
|--:|---|---|---|---|
| 1 | ReRAM device statistics | PDK equation; spread borrowed from another process | If the real spread is 10 µS instead of 3.9, the mean chip loses 2 points and V recall varies widely (Section 17.2) | Measured SKY130 data in training and in the chip model; own test structures |
| 2 | ReRAM forming and writing | Circuit and procedure simulated in three corners (Section 13.4), cells drawn | Forming is not in the PDK model | Test structures for forming, spread, endurance; assembly of the drawing |
| 3 | S and F beats | 34 and 19 % recall | Not usable for these classes; not better than most published work | Longer rhythm memory, more patients (Section 29.1) |
| 4 | Generalisation | One database, looked at several times | DS2 results may be slightly optimistic | One single test on a second database |
| 5 | Pads, protection, density, signoff | Pad diodes simulated; rest missing | No tape-out without them | Standard work with the foundry deck |
| 6 | Trim | Codes found per corner; storage in ReRAM simulated | The way to find the code on a tester is only proposed | Measurement method, connection to the pins |
| 7 | Mismatch and corners together | Mismatch of front end, classifier and detector is in the ten-chip model, typical corner only | Errors may add in the slow corner | Mismatch runs in the corners |
| 8 | Fast corner | 13.1 nJ per classification, about 38 nJ per beat | Goal of 30 nJ missed at 1.98 V and 45 °C | Slower converter clock in this corner |
| 9 | Electrode interface | Third electrode for the body potential not designed | Common level undefined without it | Bias electrode; short wires or a shield |
| 10 | Long-term stability | – | Drift of ReRAM, bias stress | Retention data; recalibration plan |

### 28.2 What is done for each topic of the brief

Table: Topic status
| Topic | Status |
|---|---|
| Slow and fast corner end to end | Front end with the final blocks: 25 windows slow, 9 typical, 9 fast, all beats found; classifier in the corners; DS2 in the corner model |
| Bias trimming | Codes per corner; storage simulated; procedure on the tester proposed |
| Monte Carlo mismatch | Classifier 8 chips, extractor 8, complete front end 6 (transistors); detector 100, system 10 (model) |
| Layout | All blocks drawn and connected, rules and netlist checked |
| Parasitic extraction | Capacitance of all blocks, simulated; resistance of the classifier lines and rails |
| Power distribution | Rails drawn and simulated; 20 Ω allowed outside the chip |
| Programming circuitry | Designed, simulated, cells drawn, not assembled |
| Device characterisation | Not started (needs silicon) |
| Startup robustness | Converter and reference alone; front end from 0 V (Section 18.3) |
| Temperature | Detector 25 to 45 °C, converter 20 to 45 °C, classifier 0 to 50 °C (earlier weights) |
| Supply variation | ±5 % together with corners |
| Noise | Input, amplifiers, extractor, timers, classifier and decision circuit simulated |
| Long-term stability | Read disturb only |
| Input interface | Electrode models, pad diodes simulated; body electrode not designed |

### 28.3 Input: electrodes, protection, body potential

The DS2 scores assume two differential leads with 0.3 V common level and negligible source impedance. On 29 December the drawn amplifiers (with extracted wiring) were simulated behind electrode models. Every input also has 5 pF for pad and protection.

Table: Amplifiers behind electrodes (**measured** in simulation, typical corner)
| Electrodes | Lead 1: gain, rejection of 60 Hz | Lead 2: gain, rejection of 60 Hz |
|---|---|---|
| Ideal sources | 112.1, 60.7 dB | 60.7, 79.1 dB |
| Gel, 51 kΩ with 47 nF, both sides equal | 112.1, 60.7 dB | 60.7, 79.1 dB |
| Dry, 1 MΩ with 10 nF, both sides equal | 112.1, 60.7 dB | 60.7, 79.1 dB |
| 0.62 MΩ with 4.7 nF in one side only | 112.1, 56.3 dB | 60.7, 71.8 dB |
| The same with 100 pF of cable per lead | 112.1, **36.1 dB** | 60.7, 49.2 dB |
| Unequal, with 300 mV electrode offset | 112.1, 56.3 dB | 60.7, 71.8 dB |

*Lead 2 has a 6 pF load in this bench; see Section 9.4 for its gain in the system.*

- **The signal is not attenuated** and an electrode offset of 300 mV does nothing, because the input is a capacitor.
- **Mains hum is rejected by the amplifier only if the wires are short.** With 100 pF of cable and unequal electrodes the rejection falls to 36 dB. This is the usual consequence of unequal impedance into a finite input capacitance, not a fault of this amplifier. A patch has wires of a few centimetres; a design with cables needs a shield or a driven third electrode.
- **Body potential.** The chip needs the body at about 0.3 V. A third electrode, tied to a 0.3 V level through a resistor, must provide it. This circuit is **not designed**; for a recorder of two leads it is the usual solution.
- **Pad protection (proposed).** One diode to ground and one to 1.8 V, 200 µm² each. With the PDK diode models the pair leaks 1.1 pA at 37 °C, 2.4 pA at 45 °C and 9 pA at 60 °C and has 0.34 pF (**measured** in simulation, `LAY/t_esd.py`). At 1 MΩ this makes less than 10 µV of constant voltage, which the input capacitor blocks. The femtoampere nodes of the amplifier lie behind this capacitor and never see the pad. Whether diodes of this size survive a discharge test cannot be simulated with the PDK.
- **Motion** is contained only in so far as the recordings contain it. Mains hum of 50 µV at the input reduces the share of triggers within 1 ms to 62.6 % (**modelled**).

*Source: `LAY/t_elec.py`, `LAY/log_elec.txt`.*

### 28.4 Layout status

**Every block of the system netlist is drawn, and the blocks are wired to one core of 1173 × 2798 µm (3.28 mm²).** The core has 0 design rule errors (Magic, full rule set), its netlist matches uniquely (netgen), and no antenna violation remains inside it. With pads and the programming circuit the chip would measure about 1.43 × 3.06 mm (4.4 mm², **estimated**).

![Connected core as drawn; hatched parts are estimates](../figures/floorplan.png)

Table: Drawn blocks, 29 December (**measured** on the drawing)
| Block | Size, µm | Area, mm² | Devices |
|---|---|--:|--:|
| Classifier with both arrays (`cls14`) | 758 × 1444 | 1.094 | 4,085 |
| Feature extractor (`fxcore11`) | 488 × 1307 | 0.637 | 584 |
| R-peak detector (`rpeak_detector_v10`) | 613 × 732 | 0.449 | 389 |
| Amplifier lead 1 (`fe9_10`) | 328 × 535 | 0.175 | – |
| Amplifier lead 2 (`fe2_10`) | 321 × 506 | 0.162 | – |
| Converter (`c_halver`) | 193 × 754 | 0.146 | – |
| Bias reference, bias cell, three unit diodes | 272 × 199, 182 × 143, 46 × 7 | 0.080 | – |

**How the drawing is checked.** The netlist comparison only proves that the drawing equals the schematic that the *drawing script* wrote. This was not enough (first fault below). There are now four checks:

1. Magic: design rules.
2. netgen: drawing against the script's schematic.
3. `complete.py`: the script's schematic against the system netlist, read by separate code. For the core: 2,038 transistor groups, 185 capacitors, 9.9 mm of resistors and all 1,477 ReRAM cells with their row and column agree. Two capacitors are extra and several are drawn smaller, all on purpose, to make up for wiring.
4. Simulation of the drawing with its wiring capacitance, and for the classifier with the resistance of the long lines.

Table: Faults that only these checks found
| Fault | Found by | Effect | Correction |
|---|---|---|---|
| Two parts with the same name; the drawing script dropped a buffer from the drawing and from its schematic | Simulation of the drawing | Drawn classifier did not work, although the netlist comparison passed | Unique names; `complete.py` |
| Groups with ground only through the substrate | Review | Undefined ground resistance | Metal ground to every group |
| Supply rails of the classifier 1.6 µm wide over 1.4 mm | Calculation | About 42 Ω | 5 µm on two metals on both sides: 12 to 27 Ω |
| **Feature lines beside the enable line inside four groups** | Simulation of the drawing | Held features moved by up to 19 mV and the reference by 10 mV at the wake-up; 1 of 4 beats decided differently (the strobe fault below was present too) | Empty and grounded tracks on both sides of every held node: coupling 18 fF → 1.4 to 3.2 fF |
| **Strobe line beside the bias line of the decision circuit** (109 fF) | Simulation of the drawing, 8 beats | The right class was found, but the strobe edge disturbed the bias and the latch stored V: 2 of 8 beats wrong, one of them with a margin of 2.5 µA | Strobe and start line moved to the other side of the wiring channel, between grounded lines |
| **Latch of class N beside the mirror of class V's current input** (11 fF) | Simulation of the corrected drawing, 8 beats | When N won, its latch pushed the current of V from 42 to 53 µA while the strobe was still open, and V was stored: 2 of 8 beats wrong | Latches in a block of their own; the ten class lines between grounded lines; `couple.py` lists every remaining coupling from switching to quiet lines |
| 17 gates with too much metal (antenna rule) | `antenna.py` | Gate damage during manufacture possible | A small n+ tie-down with substrate contact at each; all on logic nets, none on a femtoampere node |

Magic's own antenna command reported no violation even for a layout that was made wrong on purpose. The check was therefore written new and tested on that layout. The four trim pins still exceed the limit; the diodes of their pads will take care of them.

**What the wiring does to the front end** (two DS1 or DS2 windows, all blocks extracted, plus 0.15 fF/µm for the wires between the blocks, **measured** in simulation):

- Every beat is found. FIRE comes 2.3 and 3.1 ms later than without wiring.
- The features change by −4.0 (F1), −2.8 (F4), −3.3 (F2), −1.5 (F5), +0.5 (F6), +1.4 (F3), −8.1 (F7) and +2.7 mV (F8) on average.
- Power rises from 11.4 to 12.1 and 12.6 nW.
- In the model with frozen weights this costs nothing: DS1 95.73 % (95.62 without), DS2 95.28 % (95.14). **Modelled**, from two windows; DS2 was only scored, nothing was chosen with it.

**What the wiring does to the classifier** (`cls14`, extracted capacitance and the resistance of the long lines, 12 beats of DS1 training patients, chosen before with many close decisions, **measured** in simulation):

Table: Drawn classifier against the schematic, same held voltages, typical corner
| Quantity | Schematic | Drawn |
|---|--:|--:|
| Stored class is the one with the largest current | 12 of 12 | 12 of 12 |
| Same class as the schematic | – | 10 of 12 |
| Class currents | 13 to 74 µA | 7 to 12 % lower, all classes together |
| Change of the margin after taking out the common part, rms | – | 1.09 µA |
| Energy per classification, mean | 7.21 nJ | 7.20 nJ |
| Answer after `go` | 2.56 µs | 2.63 µs |

The two beats with another class are close calls: the schematic separates the two best classes by 0.42 and 0.58 µA, less than the wiring changes a margin. Most of the lower current is common to all classes and does not matter. What remains is a small shift between the classes: the wiring takes 12.3 % from N, 11.5 % from V, 9.8 % from F, 8.5 % from S and 6.8 % from Q.

This shift was put into the classifier model with frozen weights: accuracy on DS1 95.72 % (95.62 without) and on DS2 95.32 % (95.14), and 0.7 % of the DS2 decisions change. S recall rises from 34.0 to 43.8 % and F recall from 18.6 to 26.0 %, N recall falls from 99.0 to 98.7 %. **This is modelled from 12 beats and is not claimed as an improvement**; it shows that the wiring does no harm. DS2 was only scored. The headline values of this document stay those of the schematic.

**Rails.** With the resistance of the drawn supply rail in every group, 6 of 6 decisions stay the same (3 of them close); the largest change of a class current is 0.08 µA. With 50 Ω and 5 nH in the 1.8 V line outside the chip the 6 decisions also stay, but the currents move by up to 1.28 µA and use up to 0.56 µA of a margin. **Specification: at most 20 Ω in the supply path** (0.46 µA).

**Not done:** pads with protection, assembly of the programming circuit (its cells are drawn, Section 13.4), metal density fill, common-centroid pairs, dummy cells at the array edge, a signoff check with a second tool and the foundry deck, extraction of resistance everywhere. **The layout is not ready for fabrication.**

*Source: `LAY/README.md`, `LAY/assemble_core.py`, `LAY/assemble_cls.py`, `LAY/complete.py`, `LAY/antenna.py`; `FX/log10/pex_tt_221.txt`, `pex_tt_213.txt`, `rails.txt`, `rsup_50.txt`; `FX/results/delay.txt`, `delay_pex.txt`, `drawnscore.txt`; `FX/log10/clspex_0.txt` to `clspex_2.txt` (final drawing), `clspex12_*`, `clspex13_*` (faulty ones).*

### 28.5 Missing before any tape-out decision

1. ReRAM test structures measured: forming, spread, read current.
2. Programming circuit assembled and connected to the arrays.
3. Pads with protection, test modes, density fill, signoff with the foundry deck.
4. Trim procedure on the tester.
5. A complete chip simulated from extraction in one run. Today the front end and the classifier are simulated as drawn separately.
6. A test plan: how does one check 10 pA circuits on a wafer prober?

A reasonable first silicon would **not** be the complete system but a test chip with amplifier, detector, extractor, one small ReRAM array and accessible nodes.