# About this document

## How to read it

This is the engineering reference of a fully integrated analog heartbeat classifier. The circuit takes 1.8 V and two ECG leads, and returns one of five beat classes for every heartbeat. The document describes what was built and tested up to **28 December 2026**. It does not describe plans as if they were results.

**There is no chip.** Every number comes from simulation or calculation. When this document says "measured", it means read from a simulation output, never from silicon.

### Labels for evidence

Table: Meaning of the evidence labels
| Label | Meaning here |
|---|---|
| **Measured** | Read directly from an explicit simulation or from the data files |
| **Calculated** | Derived by arithmetic from measured or configured values |
| **Estimated** | Inferred statistically from a sample |
| **Modelled** | Produced by the mathematical model of the circuit, not by a transistor simulation |
| **Theoretical** | Predicted by a textbook equation |
| **Proposed** | Not built and not tested |

### Short names for places

Table: Abbreviated paths used in source notes
| Short name | Path, from the repository root |
|---|---|
| `FX/` | `experiments/Complete_imp/feature_extractor/` |
| `RES/` | `experiments/Complete_imp/feature_extractor/results/` |
| `NET` | `experiments/Complete_imp/feature_extractor/spice/ecg_system.spice` |
| `CL/` | `experiments/Complete_imp/classifier_v2/` |
| `LAY/` | `experiments/Complete_imp/layout/` |
| `DET/` | `experiments/rpeak_detector_v9/` |
| `REF/` | `engineering_reference/` (this document, its scripts and data) |

Netlist lines are quoted as `NET:416`. They refer to the netlist of 28 December unless stated otherwise. Literature is quoted as [1], [2] and so on; the list is Appendix N.

### Companion documents

Table: The six deliverables
| File | Content |
|---|---|
| A, this document | Complete engineering reference |
| B, `B_System_Architecture` | Short architecture reference |
| C, `C_Circuit_and_Netlist` with `C_netlist_inventory.xlsx` | Every circuit, pin and device |
| D, `D_Verification_and_Results` | Test catalogue and results |
| E, `E_Paper_Guide` | Paper outline and defensible claims |
| F, `F_Discrepancies_and_Open_Issues` | Contradictions, missing evidence, open work |
| `Source_of_Truth.xlsx` | One line per subsystem: implementation, verification, status |

## The system in one page

Table: Headline results, typical corner, 37 °C, 1.8 V; weights of 26 December unless a row says otherwise (accuracy, recalls and chips also with the refitted model of 28 December, Section 22.8)
| Quantity | Value | Label | Source |
|---|---|---|---|
| DS2 accuracy, nominal chip, every beat | 95.17 % of 49,579 beats | Modelled | `RES/ds2_full_report.txt` |
| 95 % interval if other patients were drawn | 91.1 to 97.9 % | Estimated | same |
| Accuracy with the classifier on transistors | 95.17 % (94.67 to 95.67); netlist of 27 December 95.26 % | Estimated from 286 beats | `RES/ds2_transistor_sample_fix.txt` |
| Ten simulated chips | 93.93 % mean, worst 92.98 % (old model 94.42 and 93.63 %) | Modelled | `RES/ds2_chips_refit.txt` |
| **Retrained weights:** nominal chip / ten chips, mean and worst | 95.14 % / 94.48 % and 93.69 % | Modelled | `RES/scorev2_DS2.txt`, `RES/ds2_chips_v2.txt` |
| Retrained weights, classifier on transistors | 95.19 % (95.00 to 95.37) | Estimated from 286 beats | `RES/ds2_transistor_sample_v2.txt` |
| Retrained weights: recall N / S / V / F | 98.97 / 33.97 / 86.87 / 18.56 % | Modelled | same, Section 22.9 |
| Complete netlist in one run | 4 beats, 3 match the annotation, all 4 match the model; the same with both netlists | Measured | `RES/mono_final.txt`, `RES/mono_fix.txt` |
| Recall N / S / V / F, refitted model | 98.18 / 51.69 / 88.24 / 17.53 % | Modelled | `RES/refit_DS2.txt` |
| Recall N / S / V / F, model of 27 December | 98.91 / 36.37 / 86.80 / 18.81 % | Modelled | `RES/ds2_full_report.txt` |
| Energy per beat from 1.8 V | 18.76 nJ mean, 17.96 median | Calculated from measured power | same |
| Average power | 23.5 nW | Calculated | same |
| Answer after the annotated R peak | 125.1 ms median | Modelled | same |
| Drawn devices | 3,408 transistors, 1,477 ReRAM cells | Measured (counted) | `REF/data/netlist_inventory.json` |

**Three facts a reader must know before quoting the accuracy:**

1. A system that always answers N would score 89.02 % on the same beats. Accuracy alone hides the rare classes.
2. **Half to two thirds of the supraventricular beats and four of five fusion beats are missed** (48 % of the supraventricular beats with the weights of 26 December, 66 % with the retrained ones). Outside record 232 it is 57 and 63 %. Sections 22.8, 23.1 and 23.2 explain why.
3. The eight features and the network size were chosen early in the project with the test set in view (Chapter 6). The final weights and calibration use DS1 only, but the evaluation is not a perfectly clean one.

## Source of truth

Table: Final design configuration
| Item | Final value | Where |
|---|---|---|
| Architecture | Two amplifiers, R-peak detector, switched-capacitor feature extractor, 8–64–5 ReRAM crossbar classifier, winner-take-all, sequencer, 1.8 to 0.88 V converter, current reference | `NET`, subcircuit `ecg_system` |
| Process | SkyWater SKY130, BSIM4 transistor models; ReRAM as the PDK's read equation in a behavioural source | `NET:800` |
| Supplies | One external supply, 1.8 V. Internal 879 mV (measured, typical) | `RES/conv_tt.txt` |
| Conditions | Typical corner, 37 °C. Corners: slow 1.71 V in / 830 mV; fast 45 °C, 1.98 V in / 974 mV | `FX/corner.py` |
| Bias | One reference current, 95 pA into three unit diodes (32 pA per unit, `vb` = 297 mV) | `iref9`, `NET:702` |
| Input | Two leads, AC coupled, millivolt range. Lead 1 = MLII, lead 2 = the second channel (mostly V1) | `CL/../validation/generate_circuit_feature_cache.py` |
| Features | F1 RR deviation, F2 RR change, F3 and F4 beat-to-beat R amplitude change, F5 P wave, F6 level at R + 120 ms, F7 slope after R, F8 R amplitude | Part IV |
| Classifier | 9 × 64 signed weights (1,152 cells), 65 × 5 non-negative weights (325 cells), ReLU, no quantisation of weights | `CL/net.py`, `RES/weights.npz` |
| Training | DS1 only, 16 epochs, Adam 0.003, batch 512, plain cross entropy, seed 42, chip errors injected | `FX/train.py`, `CL/net.py` |
| Test | DS2, 22 records, 49,579 beats, frozen weights, 11 µV rms electrode noise | `FX/report_all.py` |
| Netlist of the headline results | `ecg_system_2026-12-27.spice`, SHA-256 `35332a625b2a…` | `FX/spice/` |
| Current netlist | `ecg_system.spice`, SHA-256 `445c0bc4a642…`; adds a matched reference for the classifier | `FX/spice/` |
| Netlist with the retrained weights | `ecg_system_weights_v2.spice`, SHA-256 `451951f862e3…`; same circuit, only the programmed filament values differ | `FX/spice/` |
| Weights, input ranges | `weights.npz` `bc3c52d1…`, `iface.npz` `4418cf30…` | `RES/` |
| Retrained weights, 28 December | `weights_v2.npz` `22902d58…`, same input ranges. Adopted by the rule set on DS1; confirmed on transistors with DS1 and DS2 beats | `RES/`, Section 22.9 |
| Simulator | ngspice 43, BSIM4, settings in Appendix K | `FX/fx.py` |
| Repository state | commit `e1cf78f`, plus uncommitted work of 28 December | git |

### Two netlist versions

On 28 December the corner tests exposed a weakness: when the classifier wakes up, its reference voltage and its feature voltages are kicked by different amounts (Section 23.13). The netlist was corrected the same day. The correction adds a small hold capacitor to the reference and stronger read switches in the P-wave memory.

- **Results of 27 December:** 95.17 % with the first classifier model, energy 18.8 nJ, four complete runs, the tables per record and per class of Chapter 21.
- **Results with the netlist of 28 December:** the repeated 286 beats, the refitted classifier model and the ten chips calculated with it (Section 22.8).
- **Retraining and further checks of 28 December:** Section 22.9 (retraining), 17.2 to 17.5 (ReRAM spread, damaged cells, wire resistance, noise) and 22.10 (calibration per chip, proposed). They use DS1 only, except for the one DS2 score of the retrained weights in Section 22.9.
- **Corner results** in Section 22.7 are given for both.
- At the typical corner the correction changes the modelled DS2 accuracy from 95.18 to 95.19 %. The 286 sampled beats were repeated with the corrected netlist: the estimate is 95.17 % (94.67 to 95.67) instead of 95.26 %, and more S beats are found than the model predicts (Section 22.3). The four complete-circuit runs were repeated with the same four answers (Section 22.5).

### What kind of model is each result based on?

Table: Implementation status of every part
| Part | Representation in the netlist | Status |
|---|---|---|
| Amplifiers, detector, extractor, classifier circuits, sequencer, reference, converter | SKY130 transistors, MIM capacitors, poly resistors | Final implementation, transistor level |
| ReRAM cells | Equation of the PDK's Verilog-A model at fixed filament thickness | Behavioural. **Not** transistor level, no measured device data |
| Wiring | 152 plain capacitors as estimates; extracted values for the drawn blocks were tested separately | Estimated |
| Programming of the cells | Not in the netlist | Proposed |
| Bias trim setting | Pins tied by hand | Proposed (storage not designed) |
| Statistics over all beats | Mathematical model of the circuit, fitted to transistor runs | Modelled |

![What each level of evidence covers and what it can show](../figures/evidence_levels.png)

## Project history

![Main steps of the project. Accuracies are on DS2 and are not comparable with each other, because features, triggers and beat lists differ](../figures/project_history.png)

The project began on 30 August 2026 as a spiking neural network for an FPGA. In November it became an analog front end with a ReRAM classifier. An audit on 23 December showed that the November classifier netlist did not classify: it always answered S, and its reported accuracies came from idealised calculations. Everything downstream of the amplifier was then redesigned between 23 and 28 December. Chapter 23 and Deliverable F keep the full record.
