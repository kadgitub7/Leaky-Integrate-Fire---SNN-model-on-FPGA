# Paper preparation

> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.

## Chapter 26. Scientific paper framework

### 26.1 What must change in the current draft

The file `REF/source_documents/Paper Draft.docx` describes an earlier project state.

Table: Statements in the draft that contradict the final design
| Draft | Final design | Action |
|---|---|---|
| 180 nm process | SKY130, 130 nm | Replace |
| Sub-nanowatt front end, 1.02 nJ per beat | 11.4 nW front end, 19.5 nJ per beat in total | Replace |
| OTA-C feature circuits | Switched-capacitor features | Rewrite section |
| Diode-clamp ReLU | One-sided neuron output | Replace |
| Differential second layer, 1,664 cells | Single array, 1,477 cells | Replace |
| Conductance 0.296 to 99.273 µS | 1 to 40 µS, unformed 0.1 µS | Replace |
| SMOTE, focal loss, 4-bit quantisation | None of them | Delete |
| Ideal transimpedance amplifiers, controlled sources | Transistor circuits | Delete |
| ReRAM as fixed resistor | sinh equation of the PDK | Replace |
| No clock | Converter clock about 1 kHz, memory clock 42 Hz | Correct |
| "First foundry ReRAM ECG classifier" | Not defensible | Delete |

### 26.2 Title options

1. *A 19.5-nJ/Beat ADC-Free Analog Heartbeat Classifier with Charge-Domain Features and a ReRAM Crossbar: A Transistor-Level Study in SKY130*
2. *From Electrode to Class Without Conversion: Design and Simulation of an Analog ECG Classifier in an Open 130-nm Process*
3. *Charge-Domain Feature Extraction for Analog In-Memory Arrhythmia Classification*

Each title states or implies simulation. Do not drop that word when shortening.

### 26.3 Abstract outline

Problem (one sentence) → approach (features on capacitors, ReRAM crossbar, no ADC) → method (SKY130 transistor models, model-based evaluation on DS2, transistor sample) → results: 95.14 % inter-patient, V recall 86.9 %, **S recall 34.0 %, F 18.6 %**, ten-chip mean 94.48 %, 93.02 % on a second database, 19.5 nJ per beat including bias and supply → limitation (simulation, ReRAM equation, slow corner).

### 26.4 Sections

Table: Paper plan
| Section | Content | Figures | Tables | Equations | References | Weak claims |
|---|---|---|---|---|---|---|
| I Introduction | Need for all-day monitoring, cost of conversion and memory traffic | System block | – | – | [1], [3], [6] | "ADC costs dominate": no own measurement |
| II Related work | Chips, analog networks, ReRAM | – | Short version of 25.3 | – | [8], [9], [15]–[22] | Priority |
| III System | Chain, timing, interfaces | Block, time line | Specifications | – | – | – |
| IV Data and methods | DS1/DS2, AAMI, triggers, noise, training on circuit model | Flow chart | Class counts | Loss, scaling | [1]–[3] | **Feature selection on DS2: must be disclosed** |
| V Front end | Amplifier, detector, difference capacitor, ring memory, delay | Difference capacitor, ring | Theory against simulation | Charge balance, $Cv_b/I$ | [7], [10]–[12] | tt only |
| VI Classifier | Crossbar, neuron, decision, sequence | Crossbar, neuron | Layers | Dot product, cell equation | [8], [13], [14] | Spread from another process |
| VII Verification | Layers of evidence | Evidence levels | Four accuracies | Weighted estimate | – | Four complete beats |
| VIII Results | Accuracy, classes, records, chips, corners, energy | Confusion matrix, records, chips, energy | Class table | Energy | – | Slow corner |
| IX Discussion | S and F, spread per class, comparison | Feature distributions | – | – | [3]–[5] | – |
| X Limitations | Section 26.6 | – | – | – | – | – |
| XI Conclusion | What was shown by simulation; next step silicon | – | – | – | – | – |

### 26.5 Strongest contributions

1. A complete transistor-level netlist of an ADC-free chain with ReRAM classifier, including every supply and bias circuit. (An ADC-free chain without ReRAM exists on silicon [15].)
2. Feature extraction on single capacitors, accurate to about 1 mV and insensitive to mismatch.
3. An evaluation that links a model on 49,579 beats to transistor simulations by a random sample with stated uncertainty.
4. Open description of failures, in an open process.

### 26.6 Weakest points of the evidence

1. No silicon and no measured ReRAM. Forming cannot be simulated with the PDK model.
2. S and F recall; large spread of S recall between chips.
3. DS2 was looked at several times. The frozen design was therefore scored once on a second database: 93.02 % (Section 22.13); a patient with a very small QRS is missed almost completely. The feature set was chosen with DS2 in view; a repeat on DS1 patients confirms it (Section 8.4).
4. Fast corner with mismatch: 93.5 % on average, two of ten simulated chips near 90.5 % (Section 22.12). Wiring was tested in the corners, but not together with mismatch.
5. Few beats on transistors for the complete system; the statistics rest on models.
6. Fast corner: about 38 to 39 nJ per beat, about 41 to 42 nJ with drawn wiring, above the goal.

**Work that would help most before submission:** (a) an amplitude check or automatic gain for small signals; (b) measured ReRAM statistics of SKY130 in the model; (c) the calibration of single chips as a circuit, above all for the fast corner.

### 26.7 Paper and reference

This reference holds everything. The paper should hold about eight pages: the problem, the architecture, two or three circuit ideas, the evaluation, the limits. Transistor sizes, failed designs and simulation settings stay here and can be offered as supplementary material.

## Chapter 25. Comparison with existing literature

### 25.1 How the sources were checked

Titles, authors, venues, years and DOIs were checked against publisher metadata or the primary document in December 2026. Numbers marked † come from a secondary source, such as another paper's comparison table or a search abstract, and must be verified in the original before they are printed. References that could not be confirmed are not listed. **None of the citations of the old draft was taken over without this check.**

### 25.2 Classification of heartbeats, inter-patient

Table: Algorithms evaluated on DS1/DS2 or comparable splits
| Work | Method | Split | Result | Remark |
|---|---|---|---|---|
| de Chazal et al., 2004 [3] | Linear discriminants, morphology and intervals, two leads | DS1/DS2 (origin of the split) | S: Se 75.9, P+ 38.5 %. V: Se 77.7, P+ 81.9 % | Software, non-causal features |
| de Chazal and Reilly, 2006 [4] | Adds adaptation to the patient | DS1/DS2 + local labels | Higher with patient labels | Needs an expert |
| Llamedo and Martínez, 2011 [5] | Feature selection for generalisation | DS1/DS2 and other databases | 93 % overall; Se / P+: N 95 / 98, S 77 / 39, V 81 / 87 % | Strong generalisation study |
| Luz et al., 2016 [6] | Survey | – | – | Explains why intra-patient results are not comparable |
| **This work** | 8 analog features, 8–64–5 | DS1/DS2 | 95.14 %; S: Se 34.0, P+ 76.6 %. V: Se 86.9, P+ 89.0 % | Causal, circuit model |

**An honest reading.** Overall accuracy is similar to or higher than these software methods, and V detection is better than in [3]. **S sensitivity is less than half of theirs**, with higher precision. Different operating points on the N–S border explain part of it. The comparison is not a win.

### 25.2a Are the results on the rare classes sufficient? (29 December)

The question was whether recall and precision of the rare classes are already better than most published results, so that no further work is needed. The answer differs by class.

Table: Recall / precision / F1 per class, DS1/DS2, in percent (F1 calculated here from the two other numbers)
| Work | Accuracy | S | V | F |
|---|---|---|---|---|
| de Chazal et al., 2004 [3] | 81.9 † | 75.9 / 38.5 / 51.1 | 77.7 / 81.9 / 79.7 | 89.4 / 8.0 / 14.7 † |
| Llamedo and Martínez, 2011 [5] | 93 | 77 / 39 / 51.8 | 81 / 87 / 83.9 | 95.4 / 4.2 / 8.1 † |
| Ye et al., 2012 [24] | 86.4 | 60.8 / 52.3 / 56.2 † | 81.5 / 63.1 / 71.1 † | 19.6 / 2.5 / 4.4 † |
| Zhang et al., 2014 [25] | 86.7 | 79.1 / 36.0 / 49.5 | 85.5 / 92.8 / 89.0 | 93.8 / 13.7 / 23.9 |
| Lin and Yang, 2014 [26] † | 93.0 | 81.0 / 31.0 / 44.8 | 86.0 / 73.0 / 79.0 | – |
| Herry et al., 2017 [27] † | 82.7 | 81.1 / 31.9 / 45.8 | 77.5 / 79.0 / 78.3 | 83.2 / 6.9 / 12.8 |
| Chen et al., 2017 [28] † | 93.1 | 29.5 / 38.4 / 33.4 | 70.8 / 85.1 / 77.3 | – |
| Garcia et al., 2017 [29] † | 92.4 | 62.0 / 53.0 / 57.1 | 87.3 / 59.4 / 70.7 | – |
| Tan et al., 2019 [30], one lead | 85.0 | 80.4 / 26.9 / 40.3 | 80.3 / 88.9 / 84.4 | 82.8 / 10.4 / 18.6 |
| Mousavi et al., 2018 [31], see below | 99.5 | 88.9 / 92.6 / 90.7 | 99.9 / 99.5 / 99.7 | – |
| **This work**, weights of 26 December | 95.2 | 51.7 / 72.5 / 60.4 | 88.2 / 82.7 / 85.4 | 17.5 / 38.2 / 24.0 |
| **This work**, retrained weights (adopted) | 95.1 | 34.0 / 76.6 / 47.1 | 86.9 / 89.0 / 87.9 | 18.6 / 47.7 / 26.7 |

Values with † were read from the comparison tables of [30] (de Chazal, Llamedo, Ye, Herry, Chen) and [31] (Garcia, Lin and Yang), not from the originals. On 30 December the values without † were compared with the abstracts of the original papers (de Chazal, Llamedo, Zhang; overall accuracy of Ye). For Garcia the abstract confirms P+ of S (53 %) and Se of V (87.3 %). For Llamedo the secondary source had other numbers (accuracy 78.0 %, S 76.5 / 41.3, V 82.9 / 88.0 %); the table now gives those of the original. For Lin and Yang, Herry, Chen and the F values no original could be read.

Ranges below leave out [31], for the reason given in the last point.

- **V: yes.** F1 87.9 % (retrained) and 85.4 % lie at the upper end of the listed values of 71 to 89 %.
- **S: only partly.** Precision (77 %) is far above the listed methods of 27 to 53 %. **Recall (34 %) is lower than in all of them except Chen et al. (29.5 %).** F1 is 47.1 %, inside the listed range of 33 to 57 %; the weights of 26 December reach 60.4 %. With the listed precisions, the published methods give about one to three false S alarms for each correct one; this design gives one for about three correct ones. In addition, 459 of the 623 S beats found belong to record 232.
- **F: not settled by F1.** F1 is 26.7 %, above the listed 4 to 24 %, but recall is 18.6 %. Methods with a recall above 80 % have a precision below 14 %.
- **Mousavi et al. [31]** report nearly perfect values that no other listed work approaches. The paper states that oversampling was applied to DS1 only. It does not say how the sequences of test beats were formed. The result is listed, not used as a yardstick.

**Recent works (added 30 December).** A review of 122 articles [36] finds that 37 of them (30 %) test between patients and only 5 (4 %) also follow the AAMI classes and study an embedded implementation.

Table: Works that test between patients on hardware, from [36] unless noted
| Work | Accuracy | S, recall / precision | V, recall / precision | Platform |
|---|--:|--:|--:|---|
| Yan et al., 2021 | 90 % | 67 / 46 % | 77 / 59 % | Network converted for a neuromorphic accelerator |
| Raj and Ray | 86.9 % | 72 / 52 % | 82 / 62 % | Embedded |
| Xing et al. | 92.1 % | not given | 69 / 76 % | FPGA |
| Farag, 2023 [38], two versions | 96.5 / 98.2 % | 85 / 58 and 82 / 83 % | 96 / 90 and 95 / 96 % | Raspberry Pi |
| Mao et al., 2022 [37] | 93.7 %, after learning on the patient 97.4 % | not given | not given | Processor |
| Mommen et al., 2026 [35], preprint | 94.3 % (four classes) | not given; j-kappa 68.3 % | | FPGA |
| **This work** | 95.1 %, ten chips 94.5 % | 34 / 77 % | 87 / 89 % | Circuit simulation |

The accuracy of this work lies inside the range of these recent works; [38] is clearly better in every class. S recall is the lowest in the table.

**The same rules for all (added 31 December).** Tran et al. [40] retrained four published networks and their own under one protocol: DS1 for training, DS2 for the test, five seeds, F and Q beats and record 201 left out.

Table: Software networks on DS2 under one protocol, from Tables 3 and 6 of [40]
| Work | Beat positions | Mean F1 of N, S, V | S, recall / precision | V, recall / precision | Parameters |
|---|---|--:|--:|--:|--:|
| Ahmadabadi and Sadr | annotated | 81.7 ± 4.9 % | 62.1 / 52.8 % | 96.9 / 86.0 % | 4,431,330 |
| Farag | annotated | 74.4 ± 2.1 % | 74.3 / 30.6 % | 94.8 / 76.2 % | 1,269 |
| AGENet [40] | annotated | 72.5 ± 3.3 % | 26.4 / 26.4 % | 98.1 / 91.2 % | 35,209 |
| AGENet [40] | detected (Hamilton) | 70.8 ± 3.3 % | 26.1 / 24.8 % | 94.5 / 87.2 % | 35,209 |
| Zhou and Wang | annotated | 65.1 ± 1.8 % | 17.6 / 20.5 % | 92.2 / 73.6 % | 136,323 |
| Zahid et al. | annotated | 61.4 ± 1.7 % | 15.9 / 15.4 % | 95.6 / 60.3 % | 23,619 |
| **This work**, circuit model | **found by the detector** | 77.6 % (one training) | 34.0 / 76.6 % | 86.9 / 89.0 % | 8–64–5 |

This work is inside the range of these networks. Its V recall is the lowest of the table and its S precision the highest. The rules are not identical: record 201 and the F and Q beats count here, a missed beat counts as an error, and one training is compared with means of five. The table also shows how far results fall when others repeat them: Farag reports 85 / 58 % for S (table above), the repetition gives 74 / 31 %. It supports *"close to recent software under the same split"*, not "better".

**Conclusion.** The statement "better than most published work" is supported for V and for overall accuracy. For S and F the correct wording is: high precision, low recall, F1 inside (S) or slightly above (F) the published range. A paper must print recall and precision of S and F and must not claim superiority there.

**Quick remedy tested (Measured on held-out DS1 patients, `exp5.py`).** Rare classes were given more weight in training, strength 0 to 0.5, two fold sets of four folds each.

Table: Class weighting on held-out DS1 patients (nominal chip, fold set A / fold set B)
| Strength | Accuracy, % | S recall, % | S precision, % | V recall, % | F recall, % | j-kappa, % |
|---|---|---|---|---|---|---|
| 0 (adopted) | 94.0 / 94.4 | 2.4 / 7.5 | 8.1 / 25.5 | 70.9 / 77.1 | 0.0 / 0.0 | 51.3 / 56.5 |
| 0.1 | 93.9 / 94.1 | 2.8 / 9.2 | 7.8 / 22.3 | 72.6 / 78.0 | 0.0 / 1.0 | 51.4 / 55.6 |
| 0.2 | 93.8 / 93.8 | 4.0 / 11.0 | 9.1 / 20.1 | 75.0 / 78.4 | 0.0 / 1.5 | 52.1 / 55.0 |
| 0.35 | 93.5 / 93.0 | 9.3 / 14.5 | 11.9 / 16.1 | 77.3 / 79.4 | 0.0 / 2.5 | 53.2 / 53.4 |
| 0.5 | 92.6 / 91.8 | 13.0 / 16.9 | 9.2 / 11.7 | 80.0 / 80.2 | 0.0 / 5.1 | 52.6 / 51.3 |

S recall rises by about 10 points, but nine of ten S alarms are then wrong, accuracy falls by 1.4 to 2.6 points, and the joint measure does not improve consistently. **The adopted weights stay.** DS2 was not opened for this decision. The limit is the information in the eight features and the small number of S and F patients in DS1, not the weighting.

### 25.3 ECG chips and hardware studies

Table: Hardware
| Work | Node, status | Architecture | Data and split | Classes | Accuracy | Power or energy | ADC |
|---|---|---|---|---|---|---|---|
| Haghi et al., EKGNet, 2023 [15] | 65 nm, **fabricated** | Complete chip: amplifier with gain control, R-peak detector, fully analog neural network | MIT-BIH, **intra-patient**, 800 test beats per class | 4 | 94.88 %, measured | Classifier 10.96 µW at 1.2 V; system 67.07 µW | **None** |
| Yan et al., SparrowSNN, 2024 [16] | 22 nm, **synthesised** | Digital spiking network | MIT-BIH; not DS1/DS2 | – | 98.29 % (first version), 98.61 % (second version) | 31.39 nJ per inference (first), 11.76 nJ (second); no front end | Assumed before it |
| Chen et al., 2015 [17] | 65 nm, **fabricated** | Injectable mixed-signal system | – | Arrhythmia monitoring, not beat classes | – | 64 nW in total | Yes † |
| Zhang et al., 2016 [18] | **fabricated** | Clockless wireless ECG system | – | Not a beat classifier | – | 2.89 µW | Event driven |
| Yin et al., 2019 [19] | 65 nm, **fabricated** | Digital neural network processor | Authentication and arrhythmia | – | – | 1.06 µW at 0.55 V | External |
| Güngör et al., 2023 [20] | 65 nm, **fabricated** | Analog QRS detector with stochastic resonance | MIT-BIH | Beat detection only | 99.94 % sensitivity, 99.82 % precision | 2.2 nW | No |
| Esmanhotto et al., 2022 [21] | CMOS + HfOx, **fabricated array** | Multilevel ReRAM, 32 × 32 | ECG arrhythmia | – | about 95 %, stable for two months | – | – |
| Wan et al., NeuRRAM, 2022 [8] | 130 nm, **fabricated** | ReRAM compute-in-memory, 48 cores | Images, speech | – | – | – | Yes, on chip |
| Jiang et al., MSPAN, 2021 [32] | 65 nm, **simulated** | Spiking network on memristor arrays, no ADC in the array; input is the normalised digital beat | MIT-BIH, random 4:1 split | 4 | about 92 to 94 % | 178 nJ per beat; no front end | Before it |
| Dash, 2021 [33] | RRAM model, **simulated** | Three-stage network on RRAM arrays | MIT-BIH, random 80/20 split | 5 | 98.7 % | first stage 0.56 nJ, second and third 47 nJ per beat each; no front end | Yes, on chip |
| Dong, 2023 [34] | **layout level** | Spiking network with spike encoding on chip | not read | – | 97.42 % | 57.9 nJ per beat | not read |
| Mao et al., 2022 [37] † | processor | Spiking network with learning on chip | MIT-BIH, inter-patient | – | 93.67 % | 300 nJ per beat | not read |
| Mommen et al., 2026 [35] | **FPGA estimate**, preprint | Logic gate networks | DS1/DS2 | 4 | 94.28 % | 0.05 to 0.07 nJ per inference, without preprocessing and readout | Before it |
| **This work** | 130 nm (SKY130), **simulated only** | Analog features, ReRAM crossbar, analog decision | MIT-BIH, **inter-patient** | 5 (N, S, V, F, Q) | 95.14 % model, 94.48 % over ten chips | 19.5 nJ per beat, 24.4 nW, everything from 1.8 V | **None** |

**What may be compared.** Power figures differ in what they contain (Section 19.3). Intra-patient and inter-patient accuracies must not be put in one ranking. A simulation must not be ranked against silicon without saying so. In our favour: the figure here includes front end, bias, converter and idle time. Against us: it is a simulation; the fast corner needs twice the energy.

**The energy claim that can be defended (30 December).** Energy efficiency is the main argument of this project, so its limits matter:

- **Classification step alone: not the lowest.** This design needs 7.1 nJ. Digital works report 11.8 nJ in 22 nm [16] and 0.05 to 0.07 nJ on an FPGA estimate [35]; the first stage of [33] needs 0.56 nJ. These numbers leave out the converter, filters, R-peak search and features that such a network needs in front of it.
- **Complete chain: lowest figure found.** From electrode to class, with amplifiers, R-peak detector, features, bias, power converter and idle time, this design needs 24.4 nW or 19.5 nJ per beat (about 20 nJ with drawn wiring). The only complete chain from amplifier to class found on silicon needs 67.07 µW [15]; the injectable monitor [17] needs 64 nW without classifying beats.
- **Wording for a paper:** *"In simulation, the complete chain from electrode to beat class needs 19.5 nJ per beat, evaluated between patients."* Add "the lowest among the works in our table" only together with that table. "Lowest reported" needs a systematic search first. Not allowed: "most energy-efficient ECG classifier".

### 25.4 Analog compute-in-memory and SKY130 ReRAM

- Didin et al. characterise and model analog ReRAM synapses in SKY130 [9].
- Bloomer et al. fabricated a 32 × 16 SKY130 ReRAM array and use it for optimisation problems with two states, 20 and 70 µS, each ±10 µS (preprint [22]).
- These works show that **ReRAM on SKY130 has been measured by others**. The present design uses the PDK's model only.

### 25.5 What is new and what is not

Table: Novelty assessment
| Element | Already established? | What can be claimed |
|---|---|---|
| Inter-patient evaluation | Yes, since 2004 [3] | Only that this work follows it |
| Analog neural network for ECG | Yes, EKGNet on silicon [15] | Not "the first" |
| **ADC-free chain from amplifier over R peak to class** | **Yes, EKGNet on silicon [15]** | Not new in itself |
| Nanowatt analog R-peak detection | Yes [20] | Not new; ours is less efficient but also locates the peak |
| ReRAM for ECG classification | Yes, array level [21] | Not "the first ReRAM ECG classifier" |
| ReRAM neural network in SKY130 | Measured cells and arrays exist [9], [22] | Not "the first" without a further search |
| **The combination**: ADC-free chain with a *ReRAM crossbar*, tested *between patients*, at a *simulated* 24.4 nW, in an *open PDK* | No equal found in this search | "To our knowledge", all four words are needed |
| **Charge-domain features**: one floating capacitor per difference; ring memory instead of a stored digital signal | Principles are textbook switched-capacitor technique; the combination for beat features was not found | A design contribution |
| Training on the fitted circuit model with chip errors | Hardware-aware training is established | An application of it, with a check on random beats |
| Complete accounting of energy down to the supply | – | Good practice, not novelty |

**EKGNet is the closest work** and must be discussed first in any paper. It has silicon, which this project does not have. This project differs in four points: patient-separated testing, eight explicit features instead of a convolutional network on samples, ReRAM weights, and an average power that is lower by about three orders of magnitude. The last point compares a simulation with a measured chip and must be worded that way.

**The search was limited** to public databases and open documents. Before a claim of priority is made, a systematic search in IEEE Xplore is necessary.

## Chapter 27. Reviewer questions and technical defence

Each answer has four points: *why it matters – present evidence – honest answer – what would strengthen it.*

### 27.1 Data and evaluation

**Q1. Did test data influence the design?**
- *Why:* Leakage makes results look better than they are.
- *Evidence:* Final training read DS1 only (lock test). The audit is in Section 6.3.
- *Honest answer:* Yes, in two early choices. The eight features and the size of the hidden layer were selected with DS2 accuracy in view. Weights, scaling, sample times and thresholds were not.
- *Repeat on DS1 (29 December):* The network size makes no difference between 32 and 128. A feature search on DS1 alone picks other sets, but in the final network they are not better than the circuit's eight (93.98 and 93.58 against 94.20 % on held-out DS1 patients, Section 8.4).
- *Second database:* INCART, scored once with the frozen design: 93.02 %, 96.19 % without one patient with a QRS of 0.32 mV (Section 22.13).

**Q2. Does it generalise to new patients?**
- *Why:* That is the purpose of the device.
- *Evidence:* Patient-separated test, 22 records; interval 90.9 to 97.9 %.
- *Honest answer:* Within MIT-BIH, for N and V beats, yes. For S and F, no. Nothing is known about other recorders and electrodes.
- *Also:* INCART (32 patients) gives 93.02 % (Section 22.13).
- *To strengthen:* Supraventricular Arrhythmia Database, own recordings.

**Q3. Accuracy of 95 % with 89 % normal beats: is that good?**
- *Why:* A trivial classifier gets 89 %.
- *Evidence:* Kappa 0.732, macro F1 0.648, class table.
- *Honest answer:* It is clearly better than trivial because of V beats, and weak for S and F.
- *To strengthen:* Report sensitivity and precision per class first, accuracy second.

**Q4. Why is S recall only about 50 %?**
- *Why:* S beats are clinically relevant and frequent.
- *Evidence:* Section 23.1; 38.2 % without record 232.
- *Honest answer:* The two rhythm features cannot see S beats inside runs, and training favours N. Software versions had the same problem. The final design finds 34.0 % on DS2 (36 % without record 232). On INCART it finds 59 %, but only 16.3 % without the one patient who has most S beats. The value depends strongly on the patients: the same circuit with earlier weights gave 51.7 %, almost only through record 232 (Section 22.8).
- *To strengthen:* Weighted training, a longer rhythm memory, more S data.

**Q5. Why was class imbalance not treated?**
- *Why:* It is standard practice.
- *Evidence:* Weighted runs on DS1 folds.
- *Honest answer:* A choice for accuracy. The weights can be retrained without new hardware.
- *To strengthen:* Publish the trade-off curve on DS1 folds.

### 27.2 Circuits

**Q6. Do the features measure what their names say?**
- *Why:* Interpretability and debugging.
- *Evidence:* Correlations 0.46 to 0.97 with formulas; 0.95 to 0.998 with the trained model.
- *Honest answer:* Not exactly. They are the circuit's own versions, filtered and sampled at other times. `t_wave_80ms` is not a T wave and not at 80 ms.
- *To strengthen:* Rename features in the paper.

**Q7. What happens if the R peak is found late?**
- *Why:* All samples depend on it.
- *Evidence:* −20 % delay costs 1.0 point; a constant +2 ms costs nothing; split peaks are part of DS2.
- *Honest answer:* Errors of a few milliseconds are harmless on average. The earlier detector was 35 to 78 ms late in the slow corner. Detector v10 finds 25 of 28 beats there within 5 ms; one very small beat of record 114 is still 49 ms late.
- *To strengthen:* A statistic of detector and front end on transistors over more records.

**Q8. How accurate is the analog computation?**
- *Why:* Analog networks are often assumed ideal.
- *Evidence:* 0.9 to 7.8 mV rms on ranges of 96 to 530 mV; class agreement 99.0 % weighted.
- *Honest answer:* Good for clear beats; near a boundary 20 % of decisions differ from the model.
- *To strengthen:* Noise simulation, more complete runs.

**Q9. Is it really fully analog?**
- *Why:* The central claim.
- *Evidence:* No converter to numbers in the netlist.
- *Honest answer:* The signal path is analog. Control uses latches, delays and two clocks; the output is digital.
- *To strengthen:* Use the wording of Section 1.6.

### 27.3 ReRAM

**Q10. Is the ReRAM model realistic?**
- *Why:* All weights depend on it.
- *Evidence:* PDK equation within 0.011 %; spread from a 130 nm array.
- *Honest answer:* It is a behavioural equation. Its spread is borrowed from another technology. A SKY130 array was reported with ±10 µS, which is larger than assumed. With 10 µS the model loses 2 points of accuracy on average, and V recall ranges from 25 to 96 % between chips (Section 17.2).
- *To strengthen:* Repeat ten chips with the data of Didin et al. [9].

**Q11. Which crossbar effects are missing?**
- *Why:* Wire resistance and drift are known problems.
- *Evidence:* Section 17.1.
- *Honest answer:* Random telegraph noise, retention over time and temperature of the cells. Wire resistance (at most 5.5 mV, 2 of 3,000 decisions), supply rails and uneven drift are calculated or simulated and harmless.
- *To strengthen:* Measured retention and telegraph noise of SKY130 cells.

**Q12. How are the cells programmed?**
- *Why:* Without it there is no chip.
- *Evidence:* Transistor-level switches and shift registers; write-and-verify of all 811 cells in three corners (Section 13.4).
- *Honest answer:* Simulated only. Forming is not in the PDK model and the spread is assumed. The cells of the circuit are drawn but not assembled. The tester supplies the voltages and runs the verify loop.
- *To strengthen:* Measure SKY130 test cells; assemble the drawing.

### 27.4 Robustness, energy, readiness

**Q13. Is the design robust over PVT?**
- *Why:* A nominal circuit is not a design.
- *Evidence:* Five process corners, each trimmed: 94.98 to 95.16 %. With the trim of 37 °C: 94.75 % at 20 °C (slow), 94.01 % at 45 °C (fast). All modelled from transistor runs.
- *Honest answer:* Over process, after trimming, yes. Heat costs 1 to 2 points in the fast corner, because the delays follow the temperature. Corners together with mismatch: 94.3 % on average in the slow corner, 93.5 % in the fast one, where two of ten chips fall to about 90.5 %. The fast corner misses the energy goal (about 38 to 39 nJ per beat).
- *To strengthen:* Calibration of single chips; a reference with less temperature dependence.

**Q14. What does 19.5 nJ include?**
- *Why:* Boundaries differ between papers.
- *Evidence:* Table in Section 19.3.
- *Honest answer:* Everything from the 1.8 V input for the real beat intervals; not start-up (71 nJ once, in the first 3 s), programming, radio.
- *To strengthen:* Extracted layout; silicon.

**Q15. Six beats of the complete system: is that enough?**
- *Why:* It is the only test with all blocks.
- *Evidence:* 6 of 6 as the model: four in the typical, one in the slow, one in the fast corner.
- *Honest answer:* Enough to show that the parts work together, far too few for a rate. The statistics rest on the layered evidence.
- *To strengthen:* A run of several beats of the whole netlist, from power-up and with the classifier.

**Q16. Can it be fabricated now?**
- *Why:* Claims of readiness are common.
- *Evidence:* All blocks drawn, connected and checked: design rules, netlist, antenna rule, wiring simulated.
- *Honest answer:* No. Chapter 28 lists what is missing.
- *To strengthen:* Pads, programming assembly, signoff, ReRAM test structures.

**Q17. Does the concept scale?**
- *Why:* Larger networks, more leads.
- *Evidence:* None beyond the 128-unit software sweep.
- *Honest answer:* Classifier energy grows with cells; the front end grows per lead (about 3 nA and 0.13 mm²). Offsets grow with array size. Not investigated.
- *To strengthen:* A model study.

**Q18. Is it clinically relevant?**
- *Why:* Motivation of the work.
- *Evidence:* V recall 86.8 %, precision 89.0 %.
- *Honest answer:* As a counter of ventricular beats, possibly. Not as a diagnostic device. No clinical test was made.
- *To strengthen:* Work with cardiologists; measure burden per patient instead of single beats.

## References

[1] G. B. Moody and R. G. Mark, "The impact of the MIT-BIH Arrhythmia Database," *IEEE Eng. Med. Biol. Mag.*, vol. 20, no. 3, pp. 45–50, 2001. [doi:10.1109/51.932724](https://doi.org/10.1109/51.932724)

[2] A. L. Goldberger et al., "PhysioBank, PhysioToolkit, and PhysioNet," *Circulation*, vol. 101, no. 23, pp. e215–e220, 2000. [doi:10.1161/01.CIR.101.23.e215](https://doi.org/10.1161/01.CIR.101.23.e215)

[3] P. de Chazal, M. O'Dwyer, and R. B. Reilly, "Automatic classification of heartbeats using ECG morphology and heartbeat interval features," *IEEE Trans. Biomed. Eng.*, vol. 51, no. 7, pp. 1196–1206, 2004. [doi:10.1109/TBME.2004.827359](https://doi.org/10.1109/TBME.2004.827359)

[4] P. de Chazal and R. B. Reilly, "A patient-adapting heartbeat classifier using ECG morphology and heartbeat interval features," *IEEE Trans. Biomed. Eng.*, vol. 53, no. 12, pp. 2535–2543, 2006. [doi:10.1109/TBME.2006.883802](https://doi.org/10.1109/TBME.2006.883802)

[5] M. Llamedo and J. P. Martínez, "Heartbeat classification using feature selection driven by database generalization criteria," *IEEE Trans. Biomed. Eng.*, vol. 58, no. 3, pp. 616–625, 2011. [doi:10.1109/TBME.2010.2068048](https://doi.org/10.1109/TBME.2010.2068048)

[6] E. J. S. Luz, W. R. Schwartz, G. Cámara-Chávez, and D. Menotti, "ECG-based heartbeat classification for arrhythmia detection: A survey," *Comput. Methods Programs Biomed.*, vol. 127, pp. 144–164, 2016. [doi:10.1016/j.cmpb.2015.12.008](https://doi.org/10.1016/j.cmpb.2015.12.008)

[7] J. Pan and W. J. Tompkins, "A real-time QRS detection algorithm," *IEEE Trans. Biomed. Eng.*, vol. BME-32, no. 3, pp. 230–236, 1985. [doi:10.1109/TBME.1985.325532](https://doi.org/10.1109/TBME.1985.325532)

[8] W. Wan et al., "A compute-in-memory chip based on resistive random-access memory," *Nature*, vol. 608, no. 7923, pp. 504–512, 2022. [doi:10.1038/s41586-022-04992-8](https://doi.org/10.1038/s41586-022-04992-8)

[9] I. Didin, C. Brando, C.-Y. Lin, and S. Shah, "Characterization and modeling of multilevel analog ReRAM synapses in the Sky130 process," *IEEE J. Explor. Solid-State Comput. Devices Circuits*, vol. 12, pp. 27–35, 2026. [doi:10.1109/JXCDC.2026.3670667](https://doi.org/10.1109/JXCDC.2026.3670667)

[10] C. C. Enz, F. Krummenacher, and E. A. Vittoz, "An analytical MOS transistor model valid in all regions of operation and dedicated to low-voltage and low-current applications," *Analog Integr. Circuits Signal Process.*, vol. 8, no. 1, pp. 83–114, 1995. [doi:10.1007/BF01239381](https://doi.org/10.1007/BF01239381)

[11] M. J. M. Pelgrom, A. C. J. Duinmaijer, and A. P. G. Welbers, "Matching properties of MOS transistors," *IEEE J. Solid-State Circuits*, vol. 24, no. 5, pp. 1433–1439, 1989. [doi:10.1109/JSSC.1989.572629](https://doi.org/10.1109/JSSC.1989.572629)

[12] H. J. Oguey and D. Aebischer, "CMOS current reference without resistance," *IEEE J. Solid-State Circuits*, vol. 32, no. 7, pp. 1132–1135, 1997. [doi:10.1109/4.597305](https://doi.org/10.1109/4.597305)

[13] Z. Jiang, S. Yu, Y. Wu, J. H. Engel, X. Guan, and H.-S. P. Wong, "Verilog-A compact model for oxide-based resistive random access memory (RRAM)," in *Proc. SISPAD*, 2014, pp. 41–44. [doi:10.1109/SISPAD.2014.6931558](https://doi.org/10.1109/SISPAD.2014.6931558)

[14] J. Lazzaro, S. Ryckebusch, M. A. Mahowald, and C. A. Mead, "Winner-take-all networks of O(N) complexity," in *Advances in Neural Information Processing Systems 1*, 1988, pp. 703–711. [proceedings.neurips.cc](https://proceedings.neurips.cc/paper/1988/hash/a8f15eda80c50adb0e71943adc8015cf-Abstract.html)

[15] B. Haghi, L. Ma, S. Lale, A. Anandkumar, and A. Emami, "EKGNet: A 10.96 µW fully analog neural network for intra-patient arrhythmia classification," in *Proc. IEEE BioCAS*, 2023, pp. 1–5. [doi:10.1109/BIOCAS58349.2023.10389164](https://doi.org/10.1109/BIOCAS58349.2023.10389164)

[16] Z. Yan, Z. Bai, T. Mitra, and W.-F. Wong, "SparrowSNN: A hardware/software co-design for energy efficient ECG classification," arXiv:2406.06543, 2024; second version with a changed title and author list. [arxiv.org/abs/2406.06543](https://arxiv.org/abs/2406.06543) (preprint)

[17] Y.-P. Chen et al., "An injectable 64 nW ECG mixed-signal SoC in 65 nm for arrhythmia monitoring," *IEEE J. Solid-State Circuits*, vol. 50, no. 1, pp. 375–390, 2015. [doi:10.1109/JSSC.2014.2364036](https://doi.org/10.1109/JSSC.2014.2364036)

[18] X. Zhang et al., "A 2.89 µW dry-electrode enabled clockless wireless ECG SoC for wearable applications," *IEEE J. Solid-State Circuits*, 2016 (early-access pages 1–12). [doi:10.1109/JSSC.2016.2582863](https://doi.org/10.1109/JSSC.2016.2582863)

[19] S. Yin et al., "A 1.06-µW smart ECG processor in 65-nm CMOS for real-time biometric authentication and personal cardiac monitoring," *IEEE J. Solid-State Circuits*, vol. 54, no. 8, pp. 2316–2326, 2019. [doi:10.1109/JSSC.2019.2912304](https://doi.org/10.1109/JSSC.2019.2912304)

[20] C. B. Güngör, P. P. Mercier, and H. Töreyin, "A 2.2 nW analog electrocardiogram processor based on stochastic resonance achieving a 99.94% QRS complex detection sensitivity," *IEEE Trans. Biomed. Circuits Syst.*, vol. 17, no. 1, pp. 33–44, 2023. [doi:10.1109/TBCAS.2023.3235786](https://doi.org/10.1109/TBCAS.2023.3235786)

[21] E. Esmanhotto et al., "Experimental demonstration of multilevel resistive random access memory programming for up to two months stable neural networks inference accuracy," *Adv. Intell. Syst.*, vol. 4, no. 11, 2200145, 2022. [doi:10.1002/aisy.202200145](https://doi.org/10.1002/aisy.202200145)

[22] E. Bloomer, I. Didin, C.-Y. Lin, and S. Shah, "Ising-ReRAM: A low power Ising machine ReRAM crossbar for NP problems," arXiv:2603.12415, 2026. [arxiv.org/abs/2603.12415](https://arxiv.org/abs/2603.12415) (preprint)

[23] SkyWater PDK Authors, "SKY130 ReRAM process design kit library," documentation. [sky130-fd-pr-reram.readthedocs.io](https://sky130-fd-pr-reram.readthedocs.io)

[24] C. Ye, B. V. K. Vijaya Kumar, and M. T. Coimbra, "Heartbeat classification using morphological and dynamic features of ECG signals," *IEEE Trans. Biomed. Eng.*, vol. 59, no. 10, pp. 2930–2941, 2012. (from the reference list of [30])

[25] Z. Zhang, J. Dong, X. Luo, et al., "Heartbeat classification using disease-specific feature selection," *Comput. Biol. Med.*, vol. 46, pp. 79–89, 2014. (from [30])

[26] C.-C. Lin and C.-M. Yang, "Heartbeat classification using normalized RR intervals and morphological features," *Math. Probl. Eng.*, vol. 2014, 2014. (from [31])

[27] C. Herry, M. Frasch, A. Seely, and H. Wu, "Heart beat classification from single-lead ECG using the synchrosqueezing transform," *Physiol. Meas.*, vol. 38, no. 2, p. 171, 2017. (from [30])

[28] S. Chen et al., "Heartbeat classification using projected and dynamic features of ECG signal," *Biomed. Signal Process. Control*, vol. 31, pp. 165–173, 2017. (from [30])

[29] G. Garcia, G. Moreira, D. Menotti, and E. Luz, "Inter-patient ECG heartbeat classification with temporal VCG optimized by PSO," *Sci. Rep.*, vol. 7, 10543, 2017. (from [31])

[30] C. Tan, L. Zhang, H.-T. Wu, and T. Qian, "A novel feature representation for single-channel heartbeat classification based on adaptive Fourier decomposition," arXiv:1906.07361, 2019. [arxiv.org/abs/1906.07361](https://arxiv.org/abs/1906.07361)

[31] S. Mousavi, F. Afghah, and U. R. Acharya, "Inter- and intra-patient ECG heartbeat classification for arrhythmia detection: a sequence to sequence deep learning approach," arXiv:1812.07421, 2018. [arxiv.org/abs/1812.07421](https://arxiv.org/abs/1812.07421)

[32] J. Jiang, F. Tian, J. Liang, et al., "MSPAN: A memristive spike-based computing engine with adaptive neuron for edge arrhythmia detection," *Frontiers in Neuroscience*, vol. 15, art. 761127, 2021. [doi.org/10.3389/fnins.2021.761127](https://doi.org/10.3389/fnins.2021.761127)

[33] S. Dash, "Accurate and energy-efficient ECG classification using RRAM based DNN architecture," M.Sc. thesis, Delft University of Technology, 2021. [repository.tudelft.nl](https://repository.tudelft.nl/file/File_6e23c760-b6fc-4ace-bdc7-672d04e189be)

[34] Y. Dong, "Energy-efficient spike encoding for ECG arrhythmia classification," M.Sc. thesis, Delft University of Technology, 2023. [repository.tudelft.nl](https://repository.tudelft.nl/record/uuid:c615b8b5-ffe9-46e4-8b0e-608d3b7bbc3b)

[35] W. Mommen, L. Keuninckx, P. Detterer, A. Colpaert, and P. Wambacq, "Inter-patient ECG arrhythmia classification with LGNs and LUTNs," arXiv:2601.11433, 2026. [arxiv.org/abs/2601.11433](https://arxiv.org/abs/2601.11433)

[36] G. A. L. Silva, P. H. L. Silva, G. J. P. Moreira, V. L. S. Freitas, J. C. Gertrudes, and E. J. S. Luz, "A systematic review of ECG arrhythmia classification: adherence to standards, fair evaluation, and embedded feasibility," arXiv:2503.07276, 2025. [arxiv.org/abs/2503.07276](https://arxiv.org/abs/2503.07276)

[37] R. Mao et al., "An ultra-energy-efficient and high accuracy ECG classification processor with SNN inference assisted by on-chip ANN learning," *IEEE Transactions on Biomedical Circuits and Systems*, vol. 16, no. 5, pp. 832-841, 2022 (read through [36]).

[38] M. M. Farag, "A tiny matched filter-based CNN for inter-patient ECG classification and arrhythmia detection at the edge," *Sensors*, vol. 23, no. 3, art. 1365, 2023 (read through [36]).

[39] V. Tihonenko, A. Khaustov, S. Ivanov, A. Rivin, and E. Yakushenko, "St. Petersburg INCART 12-lead arrhythmia database," version 1.0.0, PhysioNet, 2008. [doi.org/10.13026/C2V88N](https://doi.org/10.13026/C2V88N). License: Open Data Commons Attribution v1.0.

[40] Khanh Duy Tran, Hoa Duc Tong, Minh Nhat Doan, Cong The Phan, Ly Thi Khanh Vu, and Quoc Tan Huynh, "An end-to-end wearable-to-cloud ECG platform with AGENet for patient-independent heartbeat classification," *Signals*, vol. 8, no. 1, art. 3, 2027 (published 25 December 2026). [mdpi.com/2624-6120/8/1/3](https://www.mdpi.com/2624-6120/8/1/3)

[41] M. N. Imtiaz and N. Khan, "Cross-database and cross-channel ECG arrhythmia heartbeat classification based on unsupervised domain adaptation," arXiv:2306.04433, 2023. [arxiv.org/abs/2306.04433](https://arxiv.org/abs/2306.04433)
