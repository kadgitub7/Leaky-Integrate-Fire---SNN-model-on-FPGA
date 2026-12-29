# Part IX. Future work and fabrication readiness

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

## Chapter 29. Future research directions

### 29.1 Near term, realistic

Table: Near-term improvements
| Idea | Expected effect | Effort | Basis |
|---|---|---|---|
| Score a second database | Clean test of generalisation | Days | Data public |
| Feature choice repeated on DS1 folds | Removes the main methodological weakness | Days | Tools exist |
| Class weighting, trade-off curve | More S and F at lower accuracy | Hours to days | Tested before |
| Second rhythm feature with long memory | S beats in runs | One capacitor, retraining | Section 23.1 |
| Calibration of a few bias weights per chip | Less spread of S recall | Test time per chip | **Proposed**; in the model it recovers about half of the chip loss (22.10) |
| Measured ReRAM spread in training | Realistic margin | Days | [9] |
| Remove stuck-on cells at programming | Avoids the only strongly harmful defect | Part of verify | Section 17.3 |
| Second drawing of the extractor | Usable layout | Weeks | `LAY/README.md` |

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
- Operation from harvested energy. 23.5 nW is within the range of body heat harvesters of a few square millimetres in principle; no analysis was made.
