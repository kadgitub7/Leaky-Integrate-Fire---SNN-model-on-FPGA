# Paper preparation

> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.

## Chapter 26. Scientific paper framework

### 26.1 What must change in the current draft

The file `REF/source_documents/Paper Draft.docx` describes an earlier project state.

Table: Statements in the draft that contradict the final design
| Draft | Final design | Action |
|---|---|---|
| 180 nm process | SKY130, 130 nm | Replace |
| Sub-nanowatt front end, 1.02 nJ per beat | 10.7 nW front end, 18.8 nJ per beat in total | Replace |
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

1. *An 18.8-nJ/Beat ADC-Free Analog Heartbeat Classifier with Charge-Domain Features and a ReRAM Crossbar: A Transistor-Level Study in SKY130*
2. *From Electrode to Class Without Conversion: Design and Simulation of an Analog ECG Classifier in an Open 130-nm Process*
3. *Charge-Domain Feature Extraction for Analog In-Memory Arrhythmia Classification*

Each title states or implies simulation. Do not drop that word when shortening.

### 26.3 Abstract outline

Problem (one sentence) → approach (features on capacitors, ReRAM crossbar, no ADC) → method (SKY130 transistor models, model-based evaluation on DS2, transistor sample) → results: 95.17 % inter-patient, V recall 88.2 %, **S recall 51.7 %, F 17.5 %**, ten-chip mean 93.93 % (weights of 26 December; use the numbers of Section 22.9 instead if the retrained weights are the design), 18.8 nJ per beat including bias and supply → limitation (simulation, ReRAM equation, slow corner).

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

1. No silicon, no complete layout, no measured ReRAM.
2. S and F recall; large spread of S recall between chips.
3. Feature set and network size chosen with DS2 in view.
4. Slow corner with low supply unsolved.
5. Four complete-system beats at one corner.
6. Only one database.

**Work that would help most before submission:** (a) test on a second database, never looked at; (b) repeat the feature choice on DS1 folds only; (c) mismatch and corners together; (d) measured ReRAM statistics of SKY130 in the model.

### 26.7 Paper and reference

This reference holds everything. The paper should hold about eight pages: the problem, the architecture, two or three circuit ideas, the evaluation, the limits. Transistor sizes, failed designs and simulation settings stay here and can be offered as supplementary material.

## Chapter 25. Comparison with existing literature

### 25.1 How the sources were checked

Titles, authors, venues, years and DOIs were checked against publisher metadata or the primary document in December 2026. Numbers marked † come from a secondary source, such as another paper's comparison table or a search abstract, and must be verified in the original before they are printed. References that could not be confirmed are not listed. **None of the citations of the old draft was taken over without this check.**

### 25.2 Classification of heartbeats, inter-patient

Table: Algorithms evaluated on DS1/DS2 or comparable splits
| Work | Method | Split | Result | Remark |
|---|---|---|---|---|
| de Chazal et al., 2004 [3] | Linear discriminants, morphology and intervals, two leads | DS1/DS2 (origin of the split) | S: Se 75.9, P+ 38.5 %. V: Se 77.7, P+ 81.9 % † | Software, non-causal features |
| de Chazal and Reilly, 2006 [4] | Adds adaptation to the patient | DS1/DS2 + local labels | Higher with patient labels | Needs an expert |
| Llamedo and Martínez, 2011 [5] | Feature selection for generalisation | DS1/DS2 and other databases | 93 % overall †; Se N 95, S 77, V 81 % † | Strong generalisation study |
| Luz et al., 2016 [6] | Survey | – | – | Explains why intra-patient results are not comparable |
| **This work** | 8 analog features, 8–64–5 | DS1/DS2 | 95.17 %; S: Se 51.7, P+ 72.5 %. V: Se 88.2, P+ 82.7 %. Retrained weights 95.14 %; S: 34.0, 76.6 %; V: 86.9, 89.0 % | Causal, circuit model |

**An honest reading.** Overall accuracy is similar to or higher than these software methods, and V detection is better than in [3]. **S sensitivity is less than half of theirs**, with higher precision. Different operating points on the N–S border explain part of it. The comparison is not a win.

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
| **This work** | 130 nm (SKY130), **simulated only** | Analog features, ReRAM crossbar, analog decision | MIT-BIH, **inter-patient** | 5 (N, S, V, F, Q) | 95.17 % model, 93.93 % over ten chips (retrained weights 95.14 and 94.48 %) | 18.8 nJ per beat, 23.5 nW, everything from 1.8 V | **None** |

**What may be compared.** Power figures differ in what they contain (Section 19.3). Intra-patient and inter-patient accuracies must not be put in one ranking. A simulation must not be ranked against silicon without saying so. In our favour: the figure here includes front end, bias, converter and idle time. Against us: it is a simulation at one corner.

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
| **The combination**: ADC-free chain with a *ReRAM crossbar*, tested *between patients*, at a *simulated* 23.5 nW, in an *open PDK* | No equal found in this search | "To our knowledge", all four words are needed |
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
- *To strengthen:* Repeat the selection on DS1 folds; score a second database once.

**Q2. Does it generalise to new patients?**
- *Why:* That is the purpose of the device.
- *Evidence:* Patient-separated test, 22 records; interval 91.1 to 97.9 %.
- *Honest answer:* Within MIT-BIH, for N and V beats, yes. For S and F, no. Nothing is known about other recorders and electrodes.
- *To strengthen:* INCART, Supraventricular Arrhythmia Database, own recordings.

**Q3. Accuracy of 95 % with 89 % normal beats: is that good?**
- *Why:* A trivial classifier gets 89 %.
- *Evidence:* Kappa 0.735, macro F1 0.654, class table.
- *Honest answer:* It is clearly better than trivial because of V beats, and weak for S and F.
- *To strengthen:* Report sensitivity and precision per class first, accuracy second.

**Q4. Why is S recall only about 50 %?**
- *Why:* S beats are clinically relevant and frequent.
- *Evidence:* Section 23.1; 38.2 % without record 232.
- *Honest answer:* The two rhythm features cannot see S beats inside runs, and training favours N. Software versions had the same problem. The first model gave 36.4 %; the model refitted to the transistors gives 51.7 % (Section 22.8). Most of the difference is record 232: outside it only 188 of 440 S beats are found (42.7 %). It comes from a better description of the circuit, not from a better design.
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
- *Evidence:* −20 % delay costs 1.0 point; split peaks are part of DS2.
- *Honest answer:* Errors of a few milliseconds are harmless on average. In the slow corner with low supply, errors of 35 to 78 ms occur, and accuracy falls to 87 to 90 %.
- *To strengthen:* Fix the comparator, or tighten the supply.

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
- *Honest answer:* Random telegraph noise, retention over time and temperature of the cells. Wire resistance (at most 5.5 mV, 2 of 3,000 decisions) and uneven drift are calculated and harmless; the wires between the blocks are not routed yet.
- *To strengthen:* Measured retention and telegraph noise of SKY130 cells.

**Q12. How are the cells programmed?**
- *Why:* Without it there is no chip.
- *Evidence:* Single-cell set and reset simulated.
- *Honest answer:* The drivers and the verify loop do not exist.
- *To strengthen:* Design them.

### 27.4 Robustness, energy, readiness

**Q13. Is the design robust over PVT?**
- *Why:* A nominal circuit is not a design.
- *Evidence:* Three corner conditions, each trimmed: 95.2 % typical, 95.5 % fast, 87 to 90 % slow with its own detector.
- *Honest answer:* No. It works at typical and fast after a correction, and loses beats in the slow corner at low supply. Cross corners and combined mismatch were not tested.
- *To strengthen:* Corners × mismatch, −5 to +5 % supply, 20 to 45 °C.

**Q14. What does 18.8 nJ include?**
- *Why:* Boundaries differ between papers.
- *Evidence:* Table in Section 19.3.
- *Honest answer:* Everything from the 1.8 V input for the real beat intervals; not start-up, programming, radio.
- *To strengthen:* Extracted layout; silicon.

**Q15. Four beats of the complete system: is that enough?**
- *Why:* It is the only test with all blocks.
- *Evidence:* 4 of 4 as the model.
- *Honest answer:* Enough to show that the parts work together, far too few for a rate. The statistics rest on the layered evidence.
- *To strengthen:* A run of several beats, start-up, other corners.

**Q16. Can it be fabricated now?**
- *Why:* Claims of readiness are common.
- *Evidence:* Blocks drawn and checked, no complete layout.
- *Honest answer:* No. Chapter 28 lists what is missing.
- *To strengthen:* Complete layout with extraction.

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
