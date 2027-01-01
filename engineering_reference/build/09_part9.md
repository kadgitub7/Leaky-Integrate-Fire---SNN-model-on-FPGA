# Part IX. Future work and fabrication readiness

## Chapter 28. Remaining engineering work

**Status: not ready for fabrication.**

### 28.1 Priorities by technical risk

Table: Remaining work, highest risk first
| Priority | Topic | State today | Why it is a risk | What must be done |
|--:|---|---|---|---|
| 1 | ReRAM device statistics | PDK equation; spread borrowed from another process | If the real spread is 10 µS instead of 3.9, the mean chip loses 2 points and V recall varies widely (Section 17.2) | Measured SKY130 data in training and in the chip model; own test structures |
| 2 | ReRAM forming and writing | Circuit and procedure simulated in three corners (Section 13.4), cells drawn | Forming is not in the PDK model | Test structures for forming, spread, endurance; assembly of the drawing |
| 3 | S and F beats | 34 and 19 % recall | Not usable for these classes; not better than most published work | Longer rhythm memory, more patients (Section 29.1) |
| 4 | Small signals | Second database scored once: 93.02 % (Section 22.13); one patient with a QRS of 0.32 mV is missed | The detector fails below a QRS size between 0.32 and 0.71 mV | Amplitude check at attachment, selectable gain |
| 5 | Pads, protection, density, signoff | Pad diodes simulated; rest missing | No tape-out without them | Standard work with the foundry deck |
| 6 | Trim | Four pins for the current, four for the delays, both drawn; codes found per corner; storage in ReRAM simulated | The way to find the code on a tester is only proposed | Measurement method, connection of the memory to the pins |
| 7 | Mismatch and corners together | Four front ends per corner on transistors, ten chips per corner in the model (Section 22.12) | Fast corner: mean 93.5 %, two of ten chips near 90.5 % | Calibration of five bias cells per chip as a circuit; higher loop gain of the neurons in the fast corner |
| 8 | Fast corner | 13.1 nJ per classification, about 38 to 39 nJ per beat | Goal of 30 nJ missed at 1.98 V, about 41 to 42 nJ with drawn wiring | Slower converter clock, faster edges in the delay cells and a tighter supply together (Section 19.5) |
| 9 | Electrode interface | Third electrode for the body potential not designed | Common level undefined without it | Bias electrode; short wires or a shield |
| 10 | Long-term stability | – | Drift of ReRAM, bias stress | Retention data; recalibration plan |

### 28.2 What is done for each topic of the brief

Table: Topic status
| Topic | Status |
|---|---|
| Slow and fast corner end to end | Front end with the final blocks: 25 windows slow, 9 typical, 9 fast, all beats found; classifier in the corners; DS2 in the corner model |
| Bias trimming | Codes per corner; storage simulated; procedure on the tester proposed |
| Monte Carlo mismatch | Classifier 8 chips, extractor 8, complete front end 6 typical, 4 slow, 4 fast (transistors); detector 100, system 10 in each of three corners (model) |
| Layout | All blocks drawn and connected, rules and netlist checked |
| Parasitic extraction | Capacitance of all blocks, simulated in the slow, typical and fast corner (Section 28.4); resistance of the classifier lines and rails |
| Power distribution | Rails drawn and simulated; 20 Ω allowed outside the chip |
| Programming circuitry | Designed, simulated, cells drawn, not assembled |
| Device characterisation | Not started (needs silicon) |
| Startup robustness | Front end from 0 V in three corners; converter and front end together from 0 V in the typical corner, classifier not included (Section 18.3) |
| Temperature | Front end and classifier on transistors at 20 °C (slow) and 45 °C (fast) with the trim of 37 °C; detector 25 to 45 °C, converter 20 to 45 °C |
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

**Every block of the system netlist is drawn, and the blocks are wired to one core of 1173 × 2797 µm (3.28 mm²).** The core has 0 design rule errors (Magic, full rule set), its netlist matches uniquely (netgen), and no antenna violation remains inside it. With pads and the programming circuit the chip would measure about 1.43 × 3.06 mm (4.4 mm², **estimated**).

![Connected core as drawn; hatched parts are estimates](../figures/floorplan.png)

Table: Drawn blocks, 30 December (**measured** on the drawing)
| Block | Size, µm | Area, mm² | Devices |
|---|---|--:|--:|
| Classifier with both arrays (`cls15`) | 758 × 1444 | 1.094 | 4,089 |
| Feature extractor (`fxcore12`) | 491 × 1306 | 0.641 | 592 |
| R-peak detector (`rpeak_detector_v10`) | 613 × 732 | 0.449 | 389 |
| Amplifier lead 1 (`fe9_10`) | 328 × 535 | 0.175 | – |
| Amplifier lead 2 (`fe2_10`) | 321 × 506 | 0.162 | – |
| Converter (`c_halver`) | 193 × 754 | 0.146 | – |
| Bias reference, bias cell, three unit diodes | 272 × 199, 182 × 143, 46 × 7 | 0.080 | – |

**How the drawing is checked.** The netlist comparison only proves that the drawing equals the schematic that the *drawing script* wrote. This was not enough (first fault below). There are now five checks:

1. Magic: design rules.
2. netgen: drawing against the script's schematic.
3. `complete.py`: the script's schematic against the system netlist, read by separate code. For the core: 2,050 transistor groups, 185 capacitors, 9.9 mm of resistors and all 1,477 ReRAM cells with their row and column agree. Two capacitors are extra and several are drawn smaller, all on purpose, to make up for wiring.
4. Simulation of the drawing with its wiring capacitance, and for the classifier with the resistance of the long lines.
5. `antenna.py`: metal area on every gate before a diffusion is connected.

Table: Faults that only these checks found
| Fault | Found by | Effect | Correction |
|---|---|---|---|
| Two parts with the same name; the drawing script dropped a buffer from the drawing and from its schematic | Simulation of the drawing | Drawn classifier did not work, although the netlist comparison passed | Unique names; `complete.py` |
| Groups with ground only through the substrate | Review | Undefined ground resistance | Metal ground to every group |
| **No switches for the delay trim** | Simulation of the drawn front end in the slow corner | The drawing had 15 fixed mirror legs; `go` 17 ms late in the slow corner | Four switched groups of legs with pins, netlist and drawing (Section 23.18) |
| Supply rails of the classifier 1.6 µm wide over 1.4 mm | Calculation | About 42 Ω | 5 µm on two metals on both sides: 12 to 27 Ω |
| **Feature lines beside the enable line inside four groups** | Simulation of the drawing | Held features moved by up to 19 mV and the reference by 10 mV at the wake-up; 1 of 4 beats decided differently (the strobe fault below was present too) | Empty and grounded tracks on both sides of every held node: coupling 18 fF → 1.4 to 3.2 fF |
| **Strobe line beside the bias line of the decision circuit** (109 fF) | Simulation of the drawing, 8 beats | The right class was found, but the strobe edge disturbed the bias and the latch stored V: 2 of 8 beats wrong, one of them with a margin of 2.5 µA | Strobe and start line moved to the other side of the wiring channel, between grounded lines |
| **Latch of class N beside the mirror of class V's current input** (11 fF) | Simulation of the corrected drawing, 8 beats | When N won, its latch pushed the current of V from 42 to 53 µA while the strobe was still open, and V was stored: 2 of 8 beats wrong | Latches in a block of their own; the ten class lines between grounded lines; `couple.py` lists every remaining coupling from switching to quiet lines |
| **Start line `go` of 0.48 pF behind a small driver** | Simulation of driver, drawn wire and sequencer together | In the slow corner the classifier did not start | Two inverters at the input of the sequencer, netlist and drawing (Section 23.17) |
| 17 gates with too much metal (antenna rule) | `antenna.py` | Gate damage during manufacture possible | A small n+ tie-down with substrate contact at each; all on logic nets, none on a femtoampere node |

Magic's own antenna command reported no violation even for a layout that was made wrong on purpose. The check was therefore written new and tested on that layout. The four pins of the current trim still exceed the limit; the diodes of their pads will take care of them.

**What the wiring does to the front end** (two DS1 or DS2 windows, all blocks extracted, plus 0.15 fF/µm for the wires between the blocks, **measured** in simulation):

- Every beat is found. FIRE comes 2.3 and 3.1 ms later than without wiring.
- The features change by −4.0 (F1), −2.8 (F4), −3.3 (F2), −1.5 (F5), +0.5 (F6), +1.4 (F3), −8.1 (F7) and +2.7 mV (F8) on average.
- Power rises from 11.4 to 12.1 and 12.6 nW.
- **In the corners (30 December, `fxcore12` with its own trim switches, measured).** Every beat is found once.

Table: Drawn front end against the schematic in the corners, same window
| Corner, record | FIRE later by | `go` after FIRE, schematic and drawn | Features, rms difference | Power, schematic and drawn |
|---|--:|--:|--:|--:|
| Slow, 221 | 2.1 ms | 124.8, 125.2 ms | 6.5 mV | 11.4, 11.7 nW |
| Slow, 213 | 2.5 ms | 124.8, 125.4 ms | 26.6 mV | 11.5, 11.8 nW |
| Typical, 221 | 2.3 ms | 121.5, 121.8 ms | 7.5 mV | 11.4, 12.6 nW |
| Typical, 213 | 3.1 ms | 121.5, 122.0 ms | 10.5 mV | 11.4, 12.1 nW |
| Fast, 213 | 2.8 ms | 117.4, 117.3 ms | 5.0 mV | **17.3, 21.2 nW** |

- The 26.6 mV in the slow corner are not a wiring fault. A step of the P-wave sampler fell 0.5 ms before FIRE and lowered F3 and F8 by 47 mV (the known effect of Section 23.16, issue O31); in the schematic run the same step came 12 ms earlier.
- **Extra power in the fast corner: 3.9 nW, of which 3.1 nW in the extractor.** The resting current is the same with and without wiring. The difference flows in short pulses at the falling edge of the sampling clock: about 100 pC per period in the drawing, 16 pC in the schematic. In each delay cell (`fdly`) a picoampere current moves the node in front of the trigger stage; the wiring makes this slow ramp slower, and the trigger stage conducts while it crosses. Typical corner: 0.5 nW, slow: 0.2 nW. *Proposed remedy, not designed:* a current limit in the first stage of the trigger, or a shorter wire at this node (issue O35).
- In the model with frozen weights this costs nothing: DS1 95.73 % (95.62 without), DS2 95.28 % (95.14). **Modelled**, from two windows; DS2 was only scored, nothing was chosen with it.

**What the wiring does to the classifier** (`cls14`; repeated with the final drawing `cls15` and the real start driver, extracted capacitance and the resistance of the long lines, 12 beats of DS1 training patients, chosen before with many close decisions, **measured** in simulation):

Table: Drawn classifier against the schematic, same held voltages, typical corner
| Quantity | Schematic | Drawn |
|---|--:|--:|
| Stored class is the one with the largest current | 12 of 12 | 12 of 12 |
| Same class as the schematic | – | 10 of 12 |
| Class currents | 13 to 74 µA | 7 to 12 % lower, all classes together |
| Change of the margin after taking out the common part, rms | – | 1.09 µA |
| Energy per classification, mean | 7.21 nJ | 7.20 nJ |
| Answer after `go` | 2.56 µs | 2.63 µs |

The final drawing gives the same class as `cls14` in all 12 beats; its currents differ by at most 0.52 µA and its energies by 0.01 nJ. With the real start driver the answer comes 4.63 µs after the start of the edge.

**In the corners (30 December, `cls15`, real start driver, six beats each, measured).** Slow: 6 of 6 answered, all with the class of the schematic, 4.8 to 5.8 nJ, answer 12.3 instead of 10.4 µs after the start of the edge, currents 1 to 13 % lower. Fast: 6 of 6 answered, 5 of 6 with the class of the schematic, 13.1 to 13.6 nJ (0.1 to 1.9 % more), answer after 2.72 instead of 2.62 µs, currents 1 to 15 % lower. The one other class is a tie: the schematic separates V and F by 0.2 µA, the drawing decides for F with 1.3 µA. The solver needs steps of at most 8 ns in the fast corner (Section 23.15).

The two beats with another class in the table are close calls: the schematic separates the two best classes by 0.42 and 0.58 µA, less than the wiring changes a margin. Most of the lower current is common to all classes and does not matter. What remains is a small shift between the classes: the wiring takes 12.3 % from N, 11.5 % from V, 9.8 % from F, 8.5 % from S and 6.8 % from Q.

This shift was put into the classifier model with frozen weights: accuracy on DS1 95.72 % (95.62 without) and on DS2 95.32 % (95.14), and 0.7 % of the DS2 decisions change. S recall rises from 34.0 to 43.8 % and F recall from 18.6 to 26.0 %, N recall falls from 99.0 to 98.7 %. **This is modelled from 12 beats and is not claimed as an improvement**; it shows that the wiring does no harm. DS2 was only scored. The headline values of this document stay those of the schematic.

**Rails.** With the resistance of the drawn supply rail in every group, 6 of 6 decisions stay the same (3 of them close); the largest change of a class current is 0.08 µA. With 50 Ω and 5 nH in the 1.8 V line outside the chip the 6 decisions also stay, but the currents move by up to 1.28 µA and use up to 0.56 µA of a margin. **Specification: at most 20 Ω in the supply path** (0.46 µA).

**Not done:** pads with protection, assembly of the programming circuit (its cells are drawn, Section 13.4), metal density fill, common-centroid pairs, dummy cells at the array edge, a signoff check with a second tool and the foundry deck, extraction of resistance everywhere. **The layout is not ready for fabrication.**

*Source: `LAY/README.md`, `LAY/assemble_core.py`, `LAY/assemble_cls.py`, `LAY/complete.py`, `LAY/antenna.py`; `FX/pexcmp.py`, `FX/results/pexcor.txt`, `FX/log10/clspexcor_ss_0.txt`, `clspexcor_ss_1.txt`, `clspexcor_ff_0.txt`, `clspexcor_ff_1.txt`; `FX/log10/pex_tt_221.txt`, `pex_tt_213.txt`, `rails.txt`, `rsup_50.txt`; `FX/results/delay.txt`, `delay_pex.txt`, `drawnscore.txt`; `FX/log10/clspex15_0.txt` to `clspex15_2.txt` (final drawing), `clspex_0.txt` to `clspex_2.txt` (`cls14`), `clspex12_*`, `clspex13_*` (faulty ones).*

### 28.5 Missing before any tape-out decision

1. ReRAM test structures measured: forming, spread, read current.
2. Programming circuit assembled and connected to the arrays.
3. Pads with protection, test modes, density fill, signoff with the foundry deck.
4. Trim procedure on the tester.
5. A complete chip simulated from extraction in one run. Today the front end and the classifier are simulated as drawn separately.
6. A test plan: how does one check 10 pA circuits on a wafer prober?

A reasonable first silicon would **not** be the complete system but a test chip with amplifier, detector, extractor, one small ReRAM array and accessible nodes.

## Chapter 29. Future research directions

### 29.1 Near term, realistic

Table: Near-term improvements
| Idea | Expected effect | Effort | Basis |
|---|---|---|---|
| Amplitude check or selectable gain for a small QRS | Recovers patients like I03 to I05 of INCART (Section 22.13) | Days to weeks | Found in the test on the second database |
| Class weighting, trade-off curve | More S and F at lower accuracy | Hours to days | Tested before |
| Second rhythm feature with long memory | S beats in runs | One capacitor, retraining | Section 23.1 |
| Calibration of a few bias weights per chip | Less spread of S recall | Test time per chip | **Proposed**; in the model it recovers about half of the chip loss (22.10) |
| Measured ReRAM spread in training | Realistic margin | Days | [9] |
| Remove stuck-on cells at programming | Avoids the only strongly harmful defect | Part of verify | Section 17.3 |
| Slower converter clock in the fast corner | About 5 nJ less per beat there | Days | Section 19.5 |

### 29.2 Medium term

- **Better timing on split QRS**: restart on the second FIRE, or a confidence signal.
- **Adaptive F1**: faster average after a rhythm change.
- **Lower front-end power**: the converter loses 3.9 nW. Its clock and bias use a large part; a slower clock with a larger external capacitor may help. *Proposed.*
- **Smaller second layer**: cells carry a common current that costs energy without information.
- **A test chip** and characterisation.

### 29.3 Speculative

- On-chip learning or adaptation to the patient with ReRAM updates. Endurance and update accuracy are open.
- Further leads for ischaemia, or other signals such as photoplethysmography and respiration. The difference capacitor and the ring memory could serve them, but no study exists.
- Sequence processing over several beats, for example with charge memories of class currents, to recognise rhythms instead of beats.
- Operation from harvested energy. 24.4 nW is within the range of body heat harvesters of a few square millimetres in principle; no analysis was made.
