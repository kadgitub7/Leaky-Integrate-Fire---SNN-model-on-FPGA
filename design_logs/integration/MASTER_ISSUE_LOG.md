# Master Issue Log — Full Analog ECG Classifier Integration
**Created:** 2026-11-14
**Status:** Active remediation
**Current (2026-12-28):** corners simulated, netlist corrected (section CORNERS-LAYOUT-2026-12-28); blocks laid out; the complete reference is in `engineering_reference/`. Not ready for fabrication.
**Headline results (netlist of 2026-12-27):** final version, trained and calibrated on DS1 only: DS2 95.17% nominal (model, all beats), 95.26% with the classifier on transistors (random sample), 94.42% mean of 10 simulated chips, 18.8 nJ per beat. The complete netlist ran in one simulation for one beat each of N, S, V and F. See FINAL-TEST-2026-12-27.
**Baseline (2026-12-23):** classifier_v2, `experiments/Complete_imp/classifier_v2/README.md`. DS2 with Python features: 92.53% nominal chip, 92.8% mean over 40 simulated chips (worst 89.4%). The 93% target is narrowly missed.
**Withdrawn:** every earlier accuracy for the analog classifier (94.93%, 94.25%, 94.71%, 94.70%). See AUDIT-2026-12-23 below.

---

## CORNERS-LAYOUT-2026-12-28: slow and fast corners, netlist correction, first layout

Accounts: `experiments/Complete_imp/feature_extractor/README.md` (corners), `experiments/Complete_imp/layout/README.md` (layout), `engineering_reference/` (everything).

| ID | Problem | Status |
|---|---|---|
| CL-01 | Fast corner: DS2 falls to 77.2% (model with measured corner effects). The classifier's switch-on kicks its reference and the floating feature nodes by different amounts | FIXED: matched hold path for the reference (4.7 pF). Fast 95.49%, slow 95.17% with typical triggers, typical 95.19%. With the refitted corner models: fast 94.56% (retrained weights 95.53), slow 95.24% (95.00) |
| CL-02 | Slow corner: P-wave memory read through switches that hardly conduct at 830 mV (21 MOhm); feature 5 moves by up to 135 mV, S recall 0% | FIXED: low-threshold NFET read switches (`fswl`) |
| CL-03 | Slow corner with 830 mV: the R-peak detector finds small beats 35 to 78 ms late or not at all; 2,268 to 3,603 of 49,579 beats missed in the model, DS2 90.5 to 87.2% | OPEN, detector team's block. Their trim code 6 was found at 0.9 V; at 830 mV the best code is 9 |
| CL-04 | Fast corner energy: about 36 nJ per beat, classifier 12.8 to 13.8 nJ | OPEN: both energy goals missed in this corner |
| CL-05 | Solver artefact: charge tolerance 1e-14 froze whole branches in corner runs | FIXED: 1e-15, every run checked with `chkrun.py` |
| CL-06 | First drawing of the extractor loses 10 to 19% of the small features to wiring and lengthens the delays | OPEN: second drawing from compact cells |
| CL-07 | Amplifier `fe9` lost gain in the first drawing (113 to 99) | FIXED: shields and smaller drawn feedback capacitor, 112.4 extracted |
| CL-08 | Headline results belong to the netlist before the correction | DONE: 286 DS2 beats repeated: 95.17% (94.67 to 95.67; before 95.26), ordinary beats 176 of 176 as the model, close ones 73 of 110 (before 88), 6.92 nJ. DS1 47 of 48 unchanged. Complete runs: all four beats give the same answers as before (N, S, V, V; 3 of 4 as annotated), 6.82 to 7.79 nJ |
| CL-09 | Literature check: EKGNet (BioCAS 2023, 65 nm) is a fabricated ADC-free chain from amplifier to class | NOTED: "first fully analog ECG classifier" and similar claims must not be used |
| CL-10 | The transistors give class N 2.3 uA (corrected netlist 3.3 uA) less current than the model, so close decisions move from N to S, V or F. S recall about 53% instead of 37%, V precision 81 instead of 87% (estimated from 286 beats); accuracy unchanged | FIXED in the model (`clsmodel.py`): bias level 144 instead of 150 mV, measured input curves, measured cell current (the access transistor weakens above 250 mV), loop gain. Fitted on 16 DS1 beats and a cell sweep. Same class as the transistors in 284 of 286 DS2 beats (before 249) and 48 of 48 DS1 beats |
| CL-11 | With the refitted model and the same weights DS2 is 95.17% again, S recall 51.7% (36.4), V precision 82.7% (89.0), F recall 17.5%. The S gain is mostly record 232; without it accuracy falls from 97.14 to 96.58%. Ten chips: 93.93% mean, 92.98% worst (94.42, 93.63) | DONE: retrained on DS1 with the refitted model (`train2.py`, `results/weights_v2.npz`); held-out DS1 patients, chips: +0.27 points accuracy, V recall -5.4, V precision +4.7. DS1 beats on transistors: 47 of 48 as the model, 7.09 nJ. DS2 scored once: 95.14% nominal (95.17 before), ten chips 94.48% mean, 93.69% worst (93.93, 92.98), all ten better. S recall 34.0% (51.7), nearly all in record 232; V precision 89.0% (82.7). 286 DS2 beats on transistors: 95.19% (95.00 to 95.37), ordinary 176 of 176 and close 104 of 110 as the model, 7.00 nJ. Netlist `spice/ecg_system_weights_v2.spice` |
| CL-12 | `net.py` gives a neuron's offset the gain RF*G-1; the circuit has 1+RF*G (`t_neuoff.py`) | FIXED in `chips2.py` (0.05 points); fixed in the new training (`train2.py`) |
| CL-13 | Wire resistance of the drawn arrays never checked | CHECKED (`t_wirer.py`): at most 5.5 mV, in the long columns of layer 2; 2 of 3,000 decisions change. Make those columns wider in the next layout |
| CL-14 | Noise of the classifier never simulated | CHECKED (`t_noise.py`): neuron outputs 0.6 to 0.9 mV, class current 0.26 uA; 0.12% of the decisions flip, accuracy unchanged |
| CL-15 | A SKY130 ReRAM array was reported with +-10 uS, the design assumes 3.87 uS | OPEN RISK (`t_spread.py`): fine up to about 6 uS; at 10 uS the mean chip loses 2 points and V recall ranges from 25 to 96% |
| CL-16 | Chips differ from each other | PROPOSED (`t_calib.py`): reprogramming the five output bias cells after 8 test inputs recovers about half of the loss in the model; needs test access |
| CL-17 | Classifier model fitted only in the typical corner; first corner runs with coarse time steps stopped or put a row in a wrong state, and the corner sample had an impossible starting state (F8 and `z_b2` apart) | FIXED: fine steps in `probecls.py`, consistent sample in `cornersmp.py`; corner models agree with the transistors on 28 of 28 windows in both corners (`corscore.py`). The faulty first results are kept in `results/coarse_corner/` |
| CL-18 | Slow corner: feature 5 still jumps at wake-up when the stored P-wave level is above about 400 mV (42 mV at 415, 226 mV at 442) | OPEN, small: fewer than 0.1% of beats |

---

## FINAL-TEST-2026-12-27: complete system in one run, all of DS2, DS1-only calibration (`experiments/Complete_imp/feature_extractor/`)

Full account: README there. Reports: `results/ds2_full_report.txt` (every beat, per record), `results/ds2_transistor_sample.txt`, `results/mono_final.txt`, `results/mono_final.png`.

**Result.** DS2 95.17% (49,579 beats, model, one score with frozen weights; 91.1 to 97.9% if patients are drawn again); recall N 98.9, S 36.4, V 86.8, F 18.8%. 95.26% (94.90 to 95.62) with the classifier on transistors, from 286 random beats. 94.42% mean of 10 simulated chips (worst 93.63). 18.8 nJ per beat from 1.8 V, 7.0 nJ of it for the classification, 23.5 nW average; answer 125 ms after the R peak.

| ID | Problem | Status |
|---|---|---|
| FT-01 | Two model constants had been fitted to DS2 waveforms (not labels) | FIXED: refitted on 15 DS1 windows, classifier retrained with DS2 files locked, scored once: 95.26 to 95.17%. Fifth use of DS2, disclosed |
| FT-02 | Complete netlist never simulated in one run | DONE: `mono.py`, four beats, 0.19 s each, 9 to 11 hours each. Answers N S V V for N S V F, the model's answer in all four; 14.7 nW and 6.8 to 7.6 nJ |
| FT-03 | Transistor checks covered few records | DONE: front end on one random window of every DS2 record; 47 beats of 22 records from electrodes to class, all with the model's class; 286 random beats through the transistor classifier: 176 of 176 ordinary beats and 88 of 110 closest decisions agree |
| FT-04 | One clear N beat (47144) answered Q | NOT A CIRCUIT FAULT: the solver crossed the strobe's 0.6 ns fall in one 5.5 ns step and changed two latches. Resolved, they move 0.13 V of 1.8 V. `recheck.py` repeats every doubtful beat with fine steps, whatever its annotation |
| FT-05 | In the complete runs features differ by 5 to 18 mV rms from the model (worst 30 mV), more than in the separate front-end runs | OPEN, small: no class changed; four beats only |
| FT-06 | One rule of the detector (attack rate at least 20 x gain) was prompted by DS2 record 113; records 201 and 202 are one person | DISCLOSED: without 113 94.99%, without 202 95.06% |
| INT-05, INT-07, INT-10, INT-15 | corners and trim, S recall, trim codes, power-up pulses | still OPEN, see below |

---

## INTEGRATION-2026-12-26: real R-peak detector connected (`experiments/Complete_imp/feature_extractor/`)

Full account: README there. Netlist: `spice/ecg_system.spice`, inputs now only 1.8 V and the two ECG leads.

**Result.** DS2 95.26% nominal (all 49,579 beats, the 147 without a trigger counted as wrong, 11 uV electrode noise, one score with frozen weights); 94.46% mean over 10 simulated chips, each with its own detector, worst 93.78%. S recall 39% nominal, 31% +- 23 over chips. 26 beats on transistors from electrodes to class: 25 same decision as the model, one tie. Classifier 7.1 nJ per beat, detector 2.7 nW. Whole system about 19 nJ per 0.8 s beat from 1.8 V (14.6 nW without the classifier). The netlist without the classifier ran two windows (records 221, 222) from 1.8 V on its own converter; the transistor classifier then gave the annotated class in all 4 beats. This is the fourth use of DS2; every choice was made on held-out DS1 patients.

| ID | Problem | Status |
|---|---|---|
| INT-06 | Real R-peak trigger | DONE: `rpeak_detector_v9` unchanged, its FIRE starts the extractor; first FIRE counts, a second one within the beat is ignored; retrained on DS1 with its trigger times |
| INT-11 | Two amplifier gains (97 and 114) | DONE: 114 on lead 1, model checked against joint runs; no difference in accuracy |
| INT-12 | With the real trigger the old sample times lost 1.8 points on held-out DS1 | FIXED: F7 ends at 60 ms, F6 at 120 ms after FIRE (two delay capacitors); 0.24 points below the ideal-trigger design remain |
| INT-13 | False FIRE at the start of simulations | FIXED, test bench only: nodes without a start value jumped at time zero |
| INT-14 | One false FIRE in the first run from 1.8 V, envelope 28 mV below the threshold | NOT A CIRCUIT FAULT as far as simulation can show: loose solver tolerances. Three stricter settings of the same window and the detector alone with 5x the converter ripple give no false FIRE. `full.py` now uses reltol 3e-4 |
| INT-15 | False pulses of the detector in the first 3 s after power-up; its bias trim per chip in the corners | OPEN: ignore results for 3 s; storage of the trim setting not designed |
| INT-05 | Corners move all delays by -17 to +19% | LESS CRITICAL: -20% now costs 1.1 points (was 3.2), +20% costs 0.1 |
| INT-07 | S recall low and very different from chip to chip | OPEN |
| INT-10 | `iref9` trim codes out of order | OPEN, detector team |

---

## INTEGRATION-2026-12-24: waveform in, class out (`experiments/Complete_imp/feature_extractor/`)

Full account: README there. Netlist: `spice/ecg_system.spice`. The R-peak trigger was ideal in this version; replaced by INTEGRATION-2026-12-26 above.

**Result.** DS2 95.14% nominal (one score with frozen weights), 94.47% mean over 10 simulated chips, worst 94.09%; ideal trigger; model of the analog chain calibrated to transistor runs. S recall 36% nominal, 28% +- 27 over chips. DS2 had been looked at twice before with earlier classifiers.

| ID | Problem | Status |
|---|---|---|
| MAJOR-007 | Front end and classifier never simulated together | DONE beat by beat with an ideal trigger: 18 beats, two overlapping stages. Front end also run from 1.8 V on its own converter, one beat, correct class. One single run with everything is too slow (many hours per beat) and was not completed |
| DR-04, DR-05 | Supply converter | DONE: starts by itself, 879 mV, 74.7% typical. The linear regulator is removed: the classifier logic runs from the converter |
| DR-06 | Test benches scale each record by its own maximum | DONE: one fixed gain everywhere in the new folder |
| DR-07 | Feature transfer curves assumed | DONE: new passive switched-capacitor extractor, linear; classifier retrained on it |
| DR-08 | Second lead's front end | DONE: `fe2.py`, 2.6 nW |
| INT-01 | F3 jumped 74-126 mV when the classifier woke up | FIXED: two NFETs on the classifier's enable |
| INT-02 | F5 wrong by up to 13 mV: memory capacitors joined for a moment | FIXED: read gates |
| INT-03 | On-chip delays spread 9.6% between chips | FIXED: larger bias mirror, 1.9% |
| INT-04 | First version of INT-03 used stacked transistors; stacks do not scale with length in the model, so the interval timer was 13% off and F1, F2 off by 8 mV | FIXED: long devices in parallel, no stacks; found by repeating end-to-end beats |
| INT-05 | Corners move all delays by -17 to +19%; -20% costs 3 points | OPEN: mirror trim works in simulation (13-20 legs), storage of the setting not designed |
| INT-06 | Real R-peak trigger | DONE 2026-12-26, see above |
| INT-07 | S recall low and very different from chip to chip | OPEN |
| INT-11 | Detector team raised the gain of `fe9` from 97 to 114 | DONE 2026-12-26, see above |
| INT-09 | Test benches used an ideal 95 pA bias; the real reference `iref9` gives 297 instead of 300 mV on the bias line, 8% less current | FIXED in the exported netlist: 15 instead of 16 mirror legs in the extractor |
| INT-10 | Trim codes of `iref9` are not in order in the model: the smallest leg (b0) adds the most current, b1 more than b2 (`feature_extractor/results/refcodes.txt`) | OPEN, detector team: build the legs from equal unit transistors |
| INT-08 | Detector team changed `fe9` while it was being read | Handled: frozen copy; any further change needs a refit and retraining |

---

## DESIGN-REVIEW-2026-12-23: framework, accuracy, energy, reviewer questions (classifier_v2, second version)

Full tables: `experiments/Complete_imp/classifier_v2/README.md`. Raw outputs: `classifier_v2/results/`. First version kept in `results/v2_sd_scaling/`.

**Accuracy.** DS2 94.34% nominal (first version 92.53%), 40 simulated chips mean 93.70%, worst 90.87%. Seeds 43 and 44: 94.63%, 94.88%. Perfect frontend assumed. DS2 was used to diagnose the first version, so this is a second look at DS2, not an untouched test.

**Where the 96% came from** (`classifier_crossbar/CLASSIFIER_REPORT.md`): 96.04% was the best of five seeds, picked on DS2 (mean 95.76%), with software features that the circuits do not compute, record 123 missing, 0% F recall, and one feature that used the next beat. The same network on the features the circuits do compute gives about 94.3%. Restoring the magnitude in F4 gives 95.3% in software, 94.3-94.9% with the chip model.

**Open problems found in this review**

| ID | Problem | Owner | Status |
|---|---|---|---|
| DR-01 | F1 and F2 ranges stretched tenfold by a 99 s gap in record 207 | classifier | FIXED, new interface table in FRONTEND_HANDOFF.md |
| DR-02 | F4 lost its absolute value when it became a circuit | classifier | FIXED, rectifier in the input stage (`rect.txt`) |
| DR-03 | Decision circuit raised two outputs on near-ties | classifier | FIXED (`wta_offset.txt`), 62 of 62 beats one-hot |
| DR-04 | Linear regulator from 1.8 V doubles the frontend's energy: system about 40 nJ per beat | classifier/system | OPEN, see DR-05 |
| DR-05 | Switched-capacitor converter (`sc.py`) to replace the regulator | classifier/system | IN PROGRESS: typical efficiency about 78%, system about 23 nJ per beat (`converter.txt`). Start-up, ripple and the 1.62 V case (0.77 V out) still open |
| DR-06 | Frontend test benches scale each record by its own maximum (`full_accuracy_test.py:68`, `integration_test.py:124`); the chip cannot | frontend | OPEN |
| DR-07 | Transfer curves of the feature circuits are assumed; older cached data show F1 and F2 saturating | frontend | OPEN, blocks the end-to-end accuracy |
| DR-08 | Second lead's front end does not exist yet; its energy is an estimate | frontend | OPEN |
| DR-09 | ReRAM spread comes from another process (NeuRRAM). Measured SKY130 data: Didin et al., IEEE JxCDC 2026, DOI 10.1109/JXCDC.2026.3670667 | user to get the paper | OPEN |
| DR-10 | Stuck-on cells: 1% costs 1 point, 2.5% costs 7 | programming procedure | OPEN: verify and cut off bad cells |
| DR-11 | DS2 has been looked at twice; no untouched data set | user decision | OPEN |
| DR-12 | Layer 2 is one positive array, the block diagram shows a differential one | user decision | tested both, no clear difference (`diff_a.txt`, `diff_b.txt`) |
| DR-13 | Novelty: "first foundry ReRAM ECG classifier" is not safe (Esmanhotto et al. 2022, DOI 10.1002/aisy.202200145: fabricated 130 nm HfO2 array, ECG arrhythmia, about 95%) | paper | reword the claim |

**Journal review of November (19 findings), state now**

| Finding | State |
|---|---|
| JR-001 WTA/netlist not working, JR-002 ideal elements, JR-003 ReRAM as resistors, JR-006 start-up, JR-007 record 123, JR-012 best seed, JR-015 energy by hand, JR-019 cell yield | answered for the classifier |
| JR-004 corners, JR-005 mismatch, JR-014 PFET mismatch | answered for the classifier; frontend open |
| JR-008 V recall | 86.6% nominal, 86.8% chip mean (80.4% was accepted) |
| JR-009 F and Q | F 62%, Q 0 of 7 beats; macro F1 0.65; report openly |
| JR-010 frontend noise, JR-011 frontend and classifier together, JR-013 hold capacitors | open, frontend |
| JR-016 drift | uniform loss up to 30% tolerated; no time-dependent drift data |
| JR-017 precision | not a concern: circuit noise is far larger |
| JR-018 comparison table | numbers collected, table to be written |

---

## AUDIT-2026-12-23: the November classifier does not work, and the entries that said it did were wrong

Checked by running `classifier_crossbar/top_level_classifier_circuit.spice` in ngspice on real beats and reading the scripts that produced the numbers.

| Claim in this log | What was found |
|---|---|
| 94.70% analog accuracy, circuit functional | A Python matrix product (`W * D`), never a circuit result. In ngspice the netlist gives the same outputs (0.143, 0.142, 0.196, 0.143, 0.143 V) for a V beat, an F beat and zero input: it always decides S. |
| Seed problem fixed, single DS2 evaluation (MAJOR-005) | The training epoch was still picked by its DS2 accuracy, so the test set leaked into the result. |
| 72 bias mirrors calibrated (MAJOR-003) | Bias currents were multiplied by the scale factor instead of divided, asking for about 1e11 uA; the 69 mirrors sit at the 100 um limit. The 4-sigma input offset is missing from the bias. |
| Zero ideal elements (MAJOR-003, MAJOR-008) | The 8 input conditioners are ideal behavioural sources. |
| ReRAM fixed (FATAL-001) | The PDK current equation was used, but there was no device-to-device spread, no programming check and no read-disturb check, and the 1.8 V access transistors would not survive forming or RESET (2.4-3.3 V). |
| Matching of PFETs (MAJOR-002) | Mismatch was set to zero. |

The classifier was redesigned and retrained as `classifier_v2`. The old netlist is kept only for reference.

| Issue | Status 2026-12-23 | Evidence (classifier_v2/results) |
|---|---|---|
| FATAL-001 ReRAM | FIXED in v2 | `reram.txt`: read model within 0.011% of the PDK equation; programming and read disturb simulated with the full PDK dynamics. Spread sigma 3.87 uS is from a published 130 nm HfOx array (NeuRRAM), because the PDK gives none |
| FATAL-002 WTA | FIXED in v2 | `blocks.txt`: 5% current difference decided at 6 corners, 0.05 us |
| MAJOR-001 corners | Classifier, regulator and sequencer DONE at selected corners; frontend open | `full_*.txt`, `ldo.txt`, `seq.txt` |
| MAJOR-002 mismatch | Classifier DONE (40 simulated chips in the behavioural model, 8 chips at transistor level); frontend and regulator open | `ds2.txt`, `full_mc*.txt` |
| MAJOR-003 ideal elements | FIXED in v2 | `chip.py`: only SKY130 devices and the ReRAM equation |
| MAJOR-005 test leakage | Fixed for the first version; the second version was diagnosed on DS2 and scored again, see DR-11 | README |
| MAJOR-006 energy | FIXED: simulated supply energy: 7.2-7.6 nJ per beat typical, 15.3 nJ worst corner (first version 8.0-8.5 and 19.5) | `system.txt` |
| MAJOR-007 integration | Classifier side ready; waits for the frontend | interface table in FRONTEND_HANDOFF.md |
| MAJOR-008 start-up, 0.9 V | Classifier, sequencer and regulator start from zero without `.ic`; frontend open | `system.txt`, `ldo.txt` |

---

## Issue Tracker

### FATAL-001: ReRAM Modeled as Ideal Resistors
- **Severity:** FATAL
- **Origin:** `L1_crossbar_8x64_circuit.spice`, `L2_crossbar_64x5_circuit.spice`, `top_level_classifier_circuit.spice`
- **Description:** All 1664 ReRAM cells (1024 L1 + 640 L2) use plain SPICE `R` elements (e.g., `Rrp0_0 mp0_0 cp0 3378378.3784`). The sky130_fd_pr_reram Verilog-A compact model exists in the repository at `experiments/Complete_imp/skywater-pdk-libs-sky130_fd_pr_reram/` but is never instantiated. This invalidates the core novelty claim "first ECG classifier on foundry ReRAM PDK."
- **Impact on metrics:** The ohmic approximation at V_READ=0.15V has ~2.3% I-V error (sinh vs linear). Actual impact on classification accuracy depends on device variability and nonlinearity under different input voltages. Weight mapping may need adjustment.
- **Fix plan:**
  1. Map each target conductance G to a filament thickness via `tfilament_for_conductance()`
  2. Instantiate `sky130_fd_pr_reram__reram_cell` subcircuits with NMOS access transistors (1T1R)
  3. Re-run unit-input characterization (72 ngspice sims) to extract new effective weights
  4. Re-evaluate accuracy with new effective weights
  5. If accuracy drops >1%, retrain MLP on characterization-aware features
- **Files to modify:** `retrain_circuit_features.py` (weight mapping), crossbar generator scripts, `top_level_classifier_circuit.spice`
- **Risk:** Accuracy may change by 0.5-2% due to nonlinearity; variability adds noise
- **Status in November (not correct, see AUDIT-2026-12-23):** FIXED (characterized + validated)
  - **Approach:** Since OpenVAF is not available on this system, used ngspice behavioral source (B element) implementing the identical steady-state sinh I-V equation from the sky130_fd_pr_reram compact model: `I = I_k1 * exp(-(Tox-Tf0)/(Tox-Tf_ref)) * sinh(V/V_ref)`. Each cell is a 1T1R subcircuit (sky130 NFET access transistor + behavioral ReRAM).
  - **ReRAM parameters (from PDK):** I_k1=6.14e-5, Tox=5.0nm, Tf_ref=4.7249nm, V_ref=0.430V, Tf range=[3.3nm, 4.9nm], G range=[0.296, 99.273] uS
  - **Validation:** 8-point conductance mapping validated in ngspice (0.33% mean error vs ideal R). Behavioral model matches PDK compact model at V_READ=0.15V.
  - **Characterization:** 72 ngspice .op simulations (8 L1 + 64 L2) extracted effective weights through differential 1T1R crossbar
  - **L1 weight error:** mean=1.52%, max=56.91% (max on single cell at conductance boundary — clipped Tf0)
  - **L2 weight error:** mean=1.65%, max=7.33%
  - **Accuracy results:**
    - SW MLP (ideal weights): 94.75% (seed 47)
    - Full analog (ReRAM crossbars): 94.93% (+0.18% vs ideal — no degradation)
    - SW vs analog agreement: 99.52%
    - V recall: 80.4%, S recall: 82.7%
  - **Cell count:** 1664 cells converted (1024 L1 + 640 L2), all verified
  - **Files modified:** `retrain_circuit_features.py` (ReRAM subckt + mapping), `top_level_classifier_circuit.spice` (1664 cells + subckt def), `L1_crossbar_8x64_circuit.spice`, `L2_crossbar_64x5_circuit.spice`
  - **Files produced:** `circuit_analog_weights.npz`, `circuit_retrain_results.json`

### FATAL-002: WTA Circuit Non-Functional
- **Severity:** FATAL
- **Origin:** `top_level_classifier_circuit.spice` lines 4355-4392, verified by `verify_circuit_classifier.py`
- **Description:** All 5 WTA outputs read 1.788V (near VDD=1.8V) with zero discrimination. The Lazzaro WTA receives input from CCCS elements → interstage bias/ReLU → L2 crossbar → L2 bias injection → WTA. The entire chain fails to produce differentiated currents at the WTA inputs.
- **Root cause hypothesis:** The .op analysis may not find correct operating point for the positive-feedback WTA. The CCCS elements may create current loops without stable DC solution. The interstage chain may not be properly biased.
- **Fix plan:**
  1. Design and test a standalone WTA circuit (Lazzaro topology) with known input currents
  2. Verify it discriminates correctly in isolation (.tran analysis)
  3. Debug the interstage chain: apply known L1 output currents, verify ReLU output
  4. Debug L2 chain: apply known interstage outputs, verify WTA input currents
  5. Integrate working WTA back into top-level
  6. Switch from .op to .tran with proper startup sequence
- **Files to modify:** `WTA_5class.spice`, `top_level_classifier_circuit.spice`, `verify_circuit_classifier.py`
- **Status in November (not correct, see AUDIT-2026-12-23):** FIXED (isolation-tested + integrated into top-level)
  - **Fix applied:** Replaced broken Lazzaro NFET-input WTA with PFET-input shared-source max detector
  - **New topology:** 5 PFET inputs (shared source + tail current) + 5 NFET diode loads = 11 transistors
  - **Root cause:** Original had Xin source=GND (no shared inhibition) and no current source on comm nodes
  - **Output polarity:** Winner = LOWEST voltage (argmin). Verified 6/6 scenarios including 20mV close margin
  - **Isolation test:** 500/500 beats correct (100% match rate) using real classifier Z2 scores
  - **Integration test:** WTA outputs now differentiated [0.157V–0.879V] (was all 1.788V). Upstream chain systematic bias toward class F persists — pre-existing issue related to ideal elements (MAJOR-003) and .op analysis
  - **Files:** `wta_5class_fixed.spice` (subcircuit), `wta_fixed_test.spice` (testbench), `verify_circuit_classifier.py` (argmax→argmin), `top_level_classifier_circuit.spice` (WTA section replaced)

### MAJOR-001: No PVT Corner Analysis
- **Severity:** MAJOR
- **Origin:** All simulation files use only `__tt.corner.spice` (typical-typical)
- **Description:** Process-Voltage-Temperature (PVT) corner analysis simulates the circuit under worst-case manufacturing and operating conditions. This means running at:
  - **Process:** ss (slow-slow), tt (typical-typical), ff (fast-fast)
  - **Voltage:** VDD ± 10% (0.81V/0.9V/0.99V frontend, 1.62V/1.8V/1.98V classifier)
  - **Temperature:** -10°C, 27°C, 50°C (wearable device range)
  This gives 27 corner combinations (3×3×3). Subthreshold circuits are exponentially sensitive — bias currents shift ~2× per 18°C.
- **Fix plan:**
  1. Create corner simulation scripts for frontend blocks
  2. Run key blocks (bias_gen, diff pairs, timer) at ss/tt/ff corners
  3. Report accuracy at worst-case corner
  4. Identify blocks that fail at corners → redesign with wider margins
- **Status:** see AUDIT-2026-12-23 (was: NOT STARTED)

### MAJOR-002: All PFET Mismatch Parameters Zeroed
- **Severity:** MAJOR
- **Origin:** `top_level_classifier_circuit.spice` lines 32-66
- **Description:** 35 PFET mismatch parameters explicitly set to 0, disabling device mismatch for all PMOS current mirrors, WTA loads, and bias generators. In subthreshold, 10mV Vth mismatch → ~50% current error.
- **Fix plan:**
  1. Remove all `_diff = 0` parameter overrides
  2. Run Monte Carlo (200+ iterations) on WTA, interstage mirrors, bias_gen
  3. Report yield vs accuracy curve
- **Status:** see AUDIT-2026-12-23 (was: NOT STARTED) (depends on FATAL-002 fix)

### MAJOR-003: 216 Ideal SPICE Elements in Classifier
- **Severity:** MAJOR
- **Origin:** `top_level_classifier_circuit.spice`
- **Description:** The classifier contains:
  - 8 VCVS (Econd0-7): Input conditioning (analog normalization)
  - 138 CCCS (Fmac elements): Crossbar-to-interstage current transfer
  - ~70 ideal current sources (Ibr1_*, Ibr2_*, Ibias_wta): Bias injection
  All must be replaced with real SKY130 transistor circuits.
- **Fix plan:**
  - **VCVS → B-source followers:** B-source with same gain/offset formula + V_COL_OFFSET
  - **CCCS → col_readout subcircuit:** 6-transistor differential current mirror (NFET diode+mirror for G+, NFET diode+mirror→PFET conversion for G-)
  - **Ideal I sources → Current mirrors from master bias:** Pending — BSIM4 mirror scaling is nonlinear (W^1.21 NFET, sublinear PFET), need ngspice-calibrated W values
- **Status in November (not correct, see AUDIT-2026-12-23):** COMPLETE — all 216 ideal elements replaced with real SKY130 transistors
  - **V_COL_OFFSET calibration:** Measured V_col for W=50u L=1u NFET diode at 0.5-15uA currents. V_col ranges 0.431-0.574V. Optimal V_COL_OFFSET=0.52V. Changed from 0.60→0.52.
  - **col_readout subcircuit:** 6-transistor differential readout validated in isolation test (<2% error). Replaces 0V Vsource + CCCS per column.
  - **Bias mirrors:** ngspice-calibrated W values for all 72 bias sources. Sweep 19 W values [0.5u-60u], interpolate for each target. NFET W range [11.24, 100.00]u, PFET W range [30.91, 100.00]u. 1uA master NFET + 1uA master PFET references (only 2 ideal elements remaining).
  - **Distortion-aware weight retraining (key accuracy recovery):**
    - Crossbar V_col nonlinearity causes ~24% mean weight error (systematic, column-dependent)
    - Computed per-element distortion D = W_eff / W from characterization
    - Retrained full weights + biases using Adam optimizer, forward pass uses W*D
    - Baseline analog: 93.85% → Predicted analog: **94.71%** (+0.87%)
    - V-class recall: 81.3% → 88.9% (+7.6%), N: 97.1% → 97.6%
    - Trade-off: F-class dropped 51.8% → 39.4% (only 388 test samples)
  - **ReRAM sinh overflow fix:** Clamped B-source argument to [-30,30] to prevent ngspice convergence failure during .op iteration
  - **Elements replaced:** 8 VCVS→B-sources, 69 col_readout instances (414 transistors), 72 bias mirrors (144 transistors). Total: ~558 real transistors + 1664 1T1R ReRAM cells.
  - **Remaining ideal:** 2 master bias references (1uA NFET + 1uA PFET). These can be replaced with bandgap + resistor in MAJOR-008.
  - **Top-level:** 2445 lines, auto-generated by `generate_top_level_classifier()`
  - **Files modified:** `retrain_circuit_features.py` (distortion_aware_retrain, sinh fix, mirror cal, top-level gen), `top_level_classifier_circuit.spice`
  - **Validation:** ngspice .op converged (dynamic gmin stepping). WTA outputs show discrimination: out2=0.196V (winner), others≈0.143V. Circuit functional.

### MAJOR-004: DS2 Missing Record 123
- **Severity:** MAJOR
- **Origin:** `generate_circuit_feature_cache.py` line 34
- **Description:** Circuit features cache has 21 DS2 records instead of 22. Record 123 (~1515 beats) excluded.
- **Fix plan:** Add '123' to DS2 list, regenerate cache, retrain, re-evaluate
- **Status:** FIXED
  - Added '123' to DS2 list in `generate_circuit_feature_cache.py` (21 → 22 records)
  - Test set grew from 48,139 → 49,654 beats (+1,515 from Record 123)
  - Cache regenerated, pipeline re-run with corrected dataset

### MAJOR-005: Seed Selection Methodology
- **Severity:** MAJOR
- **Origin:** `retrain_circuit_features.py` lines 241-259
- **Description:** Best seed selected by evaluating all 10 on DS2 test set. Should be: train on DS1 with fixed seed (or cross-validate within DS1 for hyperparameters), then single evaluation on DS2. Final reported number = single DS2 evaluation.
- **Fix plan:**
  1. Use a single seed (e.g., 42) for final deployment
  2. Report mean±std from 10 seeds for statistical context only
  3. Final headline number = accuracy with deployed seed on full DS2
- **Status in November (not correct, see AUDIT-2026-12-23):** FIXED
  - Deploy seed fixed to 42 (no cherry-picking on test set)
  - 10-seed stats still reported for context: mean=94.48% ± 0.32%
  - **Honest headline numbers (seed 42, full DS2 with Record 123):**
    - SW MLP (ideal weights): 94.18%
    - Full analog (ReRAM crossbars): 94.25% (+0.07% vs ideal — no degradation)
    - SW vs analog agreement: 99.73%
    - V recall: 88.9%, S recall: 55.5%, N recall: 96.7%
    - L1 weight error: mean=1.61%, max=55.00%
    - L2 weight error: mean=1.45%, max=34.71%
  - Files: `retrain_circuit_features.py` (DEPLOY_SEED=42), `generate_circuit_feature_cache.py` (DS2 +123), `circuit_retrain_results.json`

### MAJOR-006: Energy Computed for Wrong Architecture
- **Severity:** MAJOR
- **Origin:** `crossbar_energy_validation.py` line 143
- **Description:** Uses MLP_48_24 (2168 MACs) but actual design is 8→64→5 (832 MACs).
- **Fix plan:** Add correct architecture config and recompute. Trivial fix.
- **Status:** see AUDIT-2026-12-23 (was: NOT STARTED)

### MAJOR-007: Frontend + Classifier Never Simulated Together
- **Severity:** MAJOR
- **Origin:** No combined testbench exists
- **Description:** Frontend operates at 0.9V, classifier at 1.8V. They have never been simulated as one SPICE netlist. Interface effects (loading, settling, noise coupling) are uncharacterized.
- **Fix plan:**
  1. Design voltage supply circuit: single 1.8V input → 0.9V regulated for frontend
  2. Create combined netlist: frontend_top.spice → level shifter → top_level_classifier.spice
  3. Run transient simulation with ECG input for 3+ beats
  4. Verify classification matches standalone results
- **Status:** IN PROGRESS
  - **2026-11-17 Analysis:** Thorough investigation of SPICE-Python correlation completed
  - **Feature extraction circuits VERIFIED:** With ideal triggers, rho > 0.90 for all 8 features (6-record cache: F1=0.998-1.000, F2=0.995-1.000)
  - **Trigger timing issues identified:** See VER-TRIGGER-TIMING-ANALYSIS.md
    - F6 delay timer miscalibrated: R+28ms instead of design-specified R+83ms
    - F5 pwave predictor has analog trigger timing errors (rho drops 0.994→0.467)
    - F2 rr_capture prev_node has charge retention issues (rho drops 0.988→0.732)
  - **Classifier retrain:** Running on corrected Python features (differences, alpha=0.015, WIDTH_OFF=30). MLP 94.48% ± 0.32% (10 seeds). Crossbar weight extraction in progress.
  - **Decision:** Train classifier on Python features matching DESIGN INTENT (not broken trigger data). Trigger circuit fixes are separate follow-up work.
  - **2026-11-17 Trigger Calibration:** All 8 trigger thresholds calibrated with propagation-delay compensation. See VER-TRIGGER-FIX-RESULTS.md.
    - Delay timer (5 triggers): ALL PASS <0.5% error at RR=800ms
    - Pwave predictor (3 triggers): PASS at steady state but ±9ms EWMA drift
    - Calibrated values: vth_14=0.3953V, vth_69=0.4524V, vth_83=0.4451V, vth_300=0.3340V, vth_10=0.4449V
    - Pwave offsets (EWMA-relative): PW_base=+45.4mV, PW_peak=+37.0mV, RR_cap=+22.0mV
  - **2026-11-17 Three-Way Validation (record 100):** Comprehensive test comparing Python features vs SPICE ideal triggers vs SPICE analog triggers. Spearman rho results (ideal-vs-analog):

    | Feature | Py-Ideal | Id-Analog | Status | Root Cause |
    |---------|----------|-----------|--------|------------|
    | F1:rr_ratio | 0.993 | **1.000** | PASS | -- |
    | F2:rr_asym | 0.729 | 0.873 | FAIL | EWMA convergence + prev_node retention |
    | F3:bi_L0 | 0.311 | 0.104 | FAIL | rpeak fires on QRS slope, not peak |
    | F4:bi_L1 | 0.889 | 0.414 | FAIL | Same as F3 |
    | F5:pwave | 0.982 | 0.236 | FAIL | EWMA too slow for RR adaptation |
    | F6:width | 0.891 | 0.589 | FAIL | rpeak offset variation ±2ms/beat |
    | F7:slope | 0.925 | 0.736 | FAIL | Same as F6 |
    | F8:symmetry | 0.265 | 0.139 | FAIL | rpeak fires on QRS slope, not peak |

    **Bug found in test:** EWMA IC was using SF lookup (0.391V) instead of converged EWMA value (~0.371V). The 20mV gap is from SF output impedance + charge-sharing losses. Fix: `ic_ewma = interp_sf(rr_t, rr_v, avg_rr) - 0.020`. After fix, F1 improved from 0.986 to 1.000.

    **Three distinct failure categories identified:**

    **Category A: EWMA convergence too slow (F2, F5)**
    - Alpha=0.015 (Cesamp=5pF, Cewma=330pF), tau=67 beats
    - Pwave thresholds are EWMA-relative but EWMA barely moves over 20 beats
    - Timer value at target time varies with RR interval, but threshold stays fixed
    - Result: pwave triggers fire ±50ms from target (confirmed in diagnostics)
    - Fix: Reduce Cewma to 100pF → alpha=0.048, tau=21 beats
    - Risk: Noisier EWMA; must verify F1 rho remains >= 0.97

    **Category B: rpeak captures QRS slope, not peak (F3, F4, F8)**
    - Analog rpeak_detector fires at ECG threshold crossing (QRS upslope)
    - At threshold crossing, ECG ≈ rpeak_threshold (constant by definition)
    - S&H in F3/F4 captures ~same voltage every beat → feature has zero dynamic range
    - Diagnostic confirmed: analog F3 sd=0.0009V (vs ideal sd=0.015V), analog F8 sd=0.002V (vs ideal sd=0.018V)
    - ECG at rpeak pulse time varies only 0.025V (threshold crossing region) vs 0.072V at true peak
    - Fix options:
      1. Use delayed rpeak (trig_rpk_del from delay timer) for capture — BUT pipeline delay (7.8ms) > avg rpeak offset (5ms), can't reach true peak time
      2. Use S14 trigger (R+14ms) for capture — changes feature definition, captures post-QRS morphology instead of peak amplitude
      3. Add peak-hold circuit: diode-cap peak tracker → S&H captures held peak voltage
      4. Remove F3/F4/F8 from feature set and retrain classifier on remaining 5 features

    **Category C: rpeak offset variation (F6, F7)**
    - Delay timer thresholds calibrated for fixed rpeak offset (5ms avg)
    - Actual offset varies 3-7ms beat-to-beat (from diagnostic: sd ≈ 1.1ms)
    - Timer discharge rate: fast=12.5mV/ms, main=0.52mV/ms
    - At main timer rate, ±2ms offset variation → ±1mV timer error → ~2ms trigger error
    - F6/F7 rho=0.59/0.74 — moderate but not passing
    - Fix: These improve naturally when rpeak detector is more consistent, or when features are measured with wider capture windows

  - **2026-11-18 Corrected Three-Way Validation (record 100):** Rebuilt testbench matching integration_test.py exactly: T_WID=28ms (R+28ms, not R+83ms), rpeak_pulse for F3/F4/F8 capture (sample 88, not sample 90), correct 11-pin pwave_predictor mapping, RPEAK_SAMPLE_OFFSET=2 for Python reference alignment.

    | Feature | Py-Ideal | Py-Analog | Id-Analog | n | Status |
    |---------|----------|-----------|-----------|---|--------|
    | F1:rr_ratio | 0.959 | 0.952 | 0.962 | 20 | WARN |
    | F2:rr_asym | 0.787 | **0.981** | 0.737 | 19 | FAIL (ideal testbench) |
    | F3:bi_L0 | **0.973** | 0.051 | 0.111 | 30 | **FAIL** (rpeak jitter) |
    | F4:bi_L1 | 0.924 | **0.966** | 0.923 | 30 | WARN (near-pass) |
    | F5:pwave | **0.968** | 0.267 | 0.214 | 30 | **FAIL** (slow EWMA) |
    | F6:width | 0.958 | **0.970** | **0.982** | 30 | **PASS** |
    | F7:slope | 0.964 | 0.710 | 0.698 | 30 | **FAIL** (s14 jitter) |
    | F8:symmetry | **0.981** | 0.022 | 0.143 | 30 | **FAIL** (rpeak jitter) |

    **Updated root cause analysis (4 categories):**

    **Category 1: Rpeak detector jitter on steep QRS portions (F3, F7, F8)**
    - The analog rpeak detector fires on the QRS upslope threshold crossing.
    - Beat-to-beat jitter: 3.5ms range (-3.3 to -6.8ms before annotation), ±1.3 samples at 360Hz.
    - **F3/F8 (beat instability):** On the steep QRS upslope (~108mV/ms in SPICE domain), 1.3-sample jitter → ±45mV capture error. The curr-prev signal range collapses from [-47mV, +37mV] (Python) to [-0.4mV, +6.8mV] (analog). The diff pair output has only 3.7mV variation vs Python's ~85mV range. Result: rho ≈ 0.05-0.14.
    - **F7 (slope = ECG at R+14ms minus R+69ms):** At R+14ms the QRS downslope has ~16.5mV/ms slope in SPICE. 3.5ms jitter → 58mV jitter in s14 capture, overwhelming the ~200mV signal range. Result: rho ≈ 0.70.
    - **F4 (bi_L1, lead 1):** Near-pass at 0.966 because lead 1 has gentler QRS slope, reducing jitter impact.
    - **F6 (width at R+28ms):** PASSES at 0.982 because the ECG at R+28ms changes slowly (~5mV/ms), making 3.5ms jitter only ~17mV — small vs the signal range.
    - **Fundamental limitation:** Cannot be fixed without circuit redesign (peak-hold circuit, or higher-gain rpeak comparator with hysteresis for sharper triggering). Alternative: retrain classifier to tolerate jitter or drop affected features.

    **Category 2: Fundamental RR-prediction limitation (F5)**
    - Diagnostic confirmed: pwave base comparator fires at ~618ms after CURRENT rpeak regardless of NEXT RR interval. Timing before next R-peak = RR_next - 618ms. Varies from 55ms to 408ms (target: 206ms).
    - Root cause is NOT EWMA convergence: fast EWMA (tau=11, run6) vs slow EWMA (tau=67, run5) produced nearly identical threshold values (0.391-0.393V). Both EWMAs converge correctly to the average RR timer value.
    - Root cause IS RR variability: Record 100 has RR intervals ~673ms to ~1026ms (353ms range). This creates ±180ms trigger timing error — the timer-based predictor simply cannot predict when the next R-peak will be.
    - Bimodal F5 output (~0.87V or ~0.33V) results from S&H capturing ECG at wildly different cardiac cycle phases depending on whether RR_next > or < RR_avg.
    - **Run6 result (fast EWMA):** F5 Py-Analog WORSENED (0.267→0.066) because tiny timing shifts from EWMA change randomly flipped the bimodal state. However, F1 IMPROVED dramatically (Id-Analog 0.962→0.992 PASS) because the fast EWMA's rr_cap trigger fires more accurately, improving the main timer's capture timing.
    - **Fast EWMA RETAINED** for F1 benefit (also F2 Py-An: 0.981→0.991).
    - **F5 is a fundamental design limitation.** Fix requires either: (a) redesigning the pwave predictor for variable-RR, (b) retraining the classifier without F5, or (c) accepting that F5 carries noisy/bimodal information and testing whether the classifier still works.

    **Category 3: Ideal testbench discrepancy (F2)**
    - Py-Analog=0.981 (excellent) — the analog F2 circuit works correctly.
    - Id-Analog=0.737 and Py-Ideal=0.787 — the IDEAL testbench doesn't match either Python or analog.
    - Root cause: likely the ideal rr_cap timing or EWMA behavior in the ideal testbench doesn't match the analog circuit's behavior. The ideal testbench fires rr_cap from PWL at annotation-5ms, while the analog uses the pwave predictor's rr_cap comparator. This timing difference affects the prev_node capture and thus F2.
    - **Not blocking:** The analog circuit is correct. The ideal testbench needs debugging but is not a circuit issue.

    **Category 4: Near-pass features (F1, F4)**
    - F1 (rr_ratio): Py-Analog=0.952, Id-Analog=0.962. Close to 0.97. May improve with more beats, better rr_cap timing (from fast EWMA fix), or slight parameter tuning.
    - F4 (bi_L1): Py-Analog=0.966. Close to 0.97. Benefits from lead 1's gentler QRS slope.

  - **2026-11-18 Run6 Results (fast EWMA validated):**

    | Feature | Py-Analog | Id-Analog | Status | vs Run5 |
    |---------|-----------|-----------|--------|---------|
    | F1:rr_ratio | **0.964** | **0.992** | **PASS** | +0.030 (Id-An) |
    | F2:rr_asym | **0.991** | 0.735 | PASS (Py-An) | +0.010 |
    | F3:bi_L0 | 0.040 | 0.189 | FAIL | ~ same |
    | F4:bi_L1 | **0.965** | 0.921 | Near-pass | ~ same |
    | F5:pwave | 0.066 | 0.038 | FAIL | -0.201 (worse) |
    | F6:width | **0.970** | **0.982** | **PASS** | ~ same |
    | F7:slope | 0.686 | 0.704 | FAIL | ~ same |
    | F8:symmetry | 0.120 | 0.246 | FAIL | ~ same |

    **Working features (Py-Analog ≥ 0.96):** F1 (0.964), F2 (0.991), F4 (0.965), F6 (0.970) — 4 of 8
    **Failing features:** F3 (rpeak jitter), F5 (RR prediction), F7 (s14 jitter), F8 (rpeak jitter)

  - **Remaining work (priority order) — DESIGN DECISION NEEDED:**
    1. ~~Fast EWMA for pwave~~ — VALIDATED: F1 passes (0.992), F5 fundamentally limited
    2. **USER DECISION:** Choose path forward for failing features F3/F5/F7/F8:
       - **Option A: Retrain classifier on 4 working features** (F1, F2, F4, F6). Drop F3/F5/F7/F8. Simplest approach, reduces frontend complexity. 4→64→5 MLP.
       - **Option B: Retrain on all 8 analog features** (including jittery/bimodal ones). The classifier may learn to use the noisy information. Test accuracy before deciding.
       - **Option C: Redesign affected circuits.** Peak-hold for F3/F8, faster timer for F7, different pwave architecture for F5. Significant design effort.
       - **Option D: Hybrid** — keep features that might work with retraining (F7 has rho=0.69, may carry partial information), drop truly broken ones (F3/F8/F5).
    3. Fix pwave threshold formula sign error (5.8ms systematic, low priority)
    4. Debug F2 ideal testbench discrepancy (optional — analog F2 works, Py-An=0.991)
    5. Run multi-record validation after design decision
    6. Update frontend_top.spice with fast EWMA circuit
    7. Complete classifier retrain + crossbar characterization
    8. Full frontend + classifier integration

### MAJOR-008: No Startup / Independence Circuits
- **Severity:** MAJOR
- **Origin:** bias_gen.spice (no startup), system requires .ic statements
- **Description:** System needs: startup circuit for bias_gen, voltage regulator (1.8V→0.9V), all .ic dependencies eliminated. Only inputs should be: VDD=1.8V and ECG_input.
- **Fix plan:**
  1. ~~Design classifier bias reference (replace 2 ideal I-sources)~~ — DONE
  2. Design frontend bias_gen startup circuit (weak NFET pull-down + cap kick) — DEFERRED to MAJOR-007
  3. Design LDO/bandgap for 0.9V from 1.8V supply — DEFERRED to MAJOR-007
  4. Verify system starts from zero initial conditions
- **Status in November (not correct, see AUDIT-2026-12-23):** CLASSIFIER PORTION COMPLETE
  - Replaced 2 ideal current sources (Ibias_master_n, Ibias_master_p) with R-based self-biasing reference
  - **Topology:** R_bias=1.182MOhm (VDD → nbias) + NFET diode (W=2u L=0.5u) + NFET mirror for PFET master
  - **Natural startup:** resistive path forces current flow from VDD ramp-up — no zero-current equilibrium
  - **Validation (VER-2026-11-16-001):**
    - I_ref = 0.996 uA (0.4% error from 1.0 uA target)
    - V(nbias) error: -0.19 mV (-0.03%) vs ideal 1uA source
    - V(pbias) error: -1.46 mV (-0.18%) vs ideal 1uA source
    - ngspice .op converges (dynamic gmin stepping, zero .ic)
    - WTA discrimination preserved: out2=0.1967V (winner), margin=52.9mV
  - **Zero ideal elements remaining in classifier** (was 2)
  - Frontend startup/LDO deferred to MAJOR-007 integration phase
  - **Baseline updated to:** 94.70% predicted analog accuracy, zero ideal elements, fully self-biasing classifier

---

## Remaining work (2026-12-23)

1. DONE 2026-12-24: features, integration and accuracy with the circuit's own features (section INTEGRATION-2026-12-24).
2. DONE 2026-12-26: real R-peak trigger connected, retrained and scored (section INTEGRATION-2026-12-26).
3. DONE 2026-12-28: front end and classifier in the slow and fast corners. Left: slow corner with low supply (CL-03), trim storage (INT-15), corners with mismatch.
4. S recall (INT-07).
5. Row/column drivers for programming the array (2.4-3.3 V). Layout: blocks drawn 2026-12-28; extractor to be drawn again, then assembly and extracted simulation.

---

## Change Log

| Date | Issue | Action | Result |
|------|-------|--------|--------|
| 2026-11-14 | ALL | Journal review completed (4 independent reviewers) | 2 fatal, 9 major, 6 minor, 2 suggestions |
| 2026-11-14 | ALL | Master issue log created | This document |
| 2026-11-14 | FATAL-002 | WTA redesigned: PFET-input max detector replaces broken Lazzaro | 6/6 scenarios pass, 18mV margin at 20mV input delta |
| 2026-11-14 | FATAL-002 | 500-beat comprehensive validation with real Z2 scores | 500/500 correct (100% match rate) |
| 2026-11-14 | FATAL-002 | Integrated into top_level_classifier_circuit.spice | WTA outputs differentiated [0.16–0.88V] vs old all-1.788V. Upstream bias toward F is pre-existing (MAJOR-003) |
| 2026-11-14 | FATAL-001 | ReRAM behavioral model validated (sinh I-V via B element) | 8-point conductance mapping: 0.33% mean error vs ideal R |
| 2026-11-14 | FATAL-001 | retrain_circuit_features.py updated for ReRAM 1T1R cells | Subcircuit generator, conductance-to-Tfilament mapping |
| 2026-11-14 | FATAL-001 | top_level_classifier_circuit.spice: 1664 cells converted (ideal R → ReRAM) | All 1024 L1 + 640 L2 cells, verified |
| 2026-11-14 | FATAL-001 | 72-sim characterization pipeline completed (8 L1 + 64 L2) | L1 err: 1.52% mean, L2 err: 1.65% mean |
| 2026-11-14 | FATAL-001 | Full analog accuracy validated | 94.93% (vs 94.75% ideal) — no degradation, 99.52% agreement |
| 2026-11-14 | MAJOR-004 | Record 123 added to DS2 in generate_circuit_feature_cache.py | Test set: 48,139 → 49,654 beats (22 records) |
| 2026-11-14 | MAJOR-005 | Fixed seed methodology: DEPLOY_SEED=42, no cherry-picking | 10-seed mean: 94.48% ± 0.32% |
| 2026-11-14 | MAJOR-004+005 | Full re-characterization with corrected dataset + honest seed | Analog: 94.25% (seed 42, full DS2), V=88.9%, agreement=99.73% |
| 2026-11-15 | MAJOR-003 | Distortion-aware weight retraining + sinh overflow fix | 93.85% → 94.71% predicted analog, all 216 ideal elements replaced, ngspice .op converges |
| 2026-11-16 | MAJOR-008 | Classifier bias: R-based self-biasing reference replaces 2 ideal I-sources | R=1.182M, I_ref=0.996uA, V error<0.2mV, WTA margin=52.9mV, zero ideal elements |
| 2026-11-17 | MAJOR-007 | Corrected feature cache: differences (not ratios), alpha=0.015, WIDTH_OFF=30 | 50,964 train / 49,654 test, sanity 93.75% |
| 2026-11-17 | MAJOR-007 | Root cause analysis: trigger timing vs feature extraction | Feature circuits verified (ideal triggers rho>0.90). Trigger circuits have 3 bugs: F6 timing, F5 pwave, F2 capture |
| 2026-11-17 | MAJOR-007 | F6 delay timer mismatch proven: R+28ms vs design R+83ms | Diagnostic: R2=0.975 at R+28ms vs R2=0.729 at R+83ms. All test scripts use wrong timing except energy_test.py |
| 2026-11-17 | MAJOR-007 | Classifier retrain started on corrected Python features | 94.48% ± 0.32% (10 seeds), crossbar extraction in progress |
| 2026-11-17 | MAJOR-007 | Trigger calibration complete: 5 delay timer + 3 pwave triggers | All delay timer <0.5% error. Pwave PASS at steady state, ±9ms EWMA drift |
| 2026-11-17 | MAJOR-007 | Three-way validation (Py vs Ideal vs Analog) on record 100 | F1=1.000 PASS. F2-F8 FAIL. 3 root causes: EWMA alpha (F5), rpeak-on-slope (F3/F4/F8), offset variation (F6/F7) |
| 2026-11-17 | MAJOR-007 | Bug fix: EWMA IC was 20mV too high (SF lookup vs actual EWMA) | ic_ewma corrected to SF_value - 0.020V. F1 improved 0.986 → 1.000 |
| 2026-11-18 | MAJOR-007 | Corrected three-way validation: T_WID=28ms, rpeak_pulse capture, 11-pin pwave | F6=0.982 PASS, F3/F7/F8 FAIL (rpeak jitter), F5 FAIL (slow EWMA) |
| 2026-11-18 | MAJOR-007 | Root cause: rpeak jitter (3.5ms range) destroys F3/F7/F8 on steep QRS | curr-prev range collapses 85mV→3.7mV. Fundamental analog limitation |
| 2026-11-18 | MAJOR-007 | Root cause: EWMA tau=67 too slow for pwave RR adaptation | pwb fires 49-392ms before R (target 206). Bimodal F5 output |
| 2026-11-18 | MAJOR-007 | Fix: Separate fast EWMA (5pF/50pF, alpha=0.091, tau=11) for pwave | F1 improved 0.962→0.992 (PASS). F5 worsened (fundamental RR limitation, not EWMA) |
| 2026-11-18 | MAJOR-007 | Root cause confirmed: F5 failure is RR-prediction, not EWMA convergence | Timer fires at fixed ~618ms post-rpeak. RR range 673-1026ms → ±180ms trigger error |
| 2026-11-18 | MAJOR-007 | Feature scorecard: 4/8 working (F1,F2,F4,F6), 4/8 failing (F3,F5,F7,F8) | Design decision needed: retrain on 4 features vs redesign circuits |
| 2026-12-23 | ALL | Audit: old classifier netlist simulated on real beats | Always decides S; November accuracy claims withdrawn |
| 2026-12-23 | FATAL-001/002, MAJOR-001/002/003/005/006/008 | classifier_v2 designed, trained on DS1, verified at transistor level | DS2 92.53% (nominal), see classifier_v2/README.md |
| 2026-12-23 | MAJOR-007 | FRONTEND_HANDOFF.md corrected: F2, F6 and alpha definitions, result table, interface | Frontend team to be told |
| 2026-12-23 | DR-01..DR-13 | Design review; classifier retrained with percentile ranges and rectified F4, smaller row drivers, one-hot decision stage | DS2 94.34% nominal, 7.2-7.6 nJ per beat typical; second look at DS2 |
| 2026-12-24 | MAJOR-007, DR-04 to DR-08 | Analog feature extractor, second lead, self-starting converter and retrained classifier joined (`feature_extractor/`) | DS2 95.14% nominal, 94.47% over 10 simulated chips, ideal trigger |
| 2026-12-24 | INT-01 to INT-04, INT-09 | Five circuit faults found by transistor-level end-to-end runs and fixed | see INTEGRATION-2026-12-24 |
| 2026-12-26 | INT-06, INT-11 to INT-14 | R-peak detector v9 joined, gain 114, new sample times, retrained on DS1 | DS2 95.26% nominal, 94.46% over 10 simulated chips |
| 2026-12-27 | FT-01 to FT-06 | Final test: DS1-only calibration, complete netlist in one simulation, all DS2 beats, random transistor samples | DS2 95.17% nominal, 95.26% transistor-level classifier, 94.42% over 10 chips, 18.8 nJ per beat |
| 2026-12-28 | CL-01 to CL-09 | Corners simulated, reference hold and P-wave switches corrected, blocks laid out, engineering reference written | Fast 77.2 to 95.5%, slow 93.9 to 95.2% (typical triggers); slow with low supply still open |
| 2026-12-29 | CO-01 | R-peak detector v10: low-threshold loads, corrected quick restore (v9's upper half never worked in the slow corner) | Slow corner 28 of 28 beats; DS2 there 94.98% (modelled) instead of 87.8 to 90.7% |
| 2026-12-29 | CO-02 | ReRAM programming circuit and trim storage simulated in three corners | 811 of 811 cells, 160 of 160 trim bits; forming not modelled |
| 2026-12-29 | LAY-01 | Drawn classifier had no `vcm` buffer: two parts had the same name; netlist comparison passed because the script wrote the same error into its schematic | Unique names; independent comparison `complete.py` |
| 2026-12-29 | LAY-02 | Groups with ground only through the substrate; supply rails too thin | Metal ground everywhere; rails 12 to 27 ohm, 6 of 6 decisions unchanged |
| 2026-12-29 | LAY-03 | Held features ran beside the enable line: up to 19 mV shift at the wake-up, 1 of 4 beats decided differently | Shielded tracks (`cls12`): at most 4 mV on the first beat checked |
| 2026-12-29 | LAY-04 | Magic's antenna command reports nothing even for a wrong layout | Own check `antenna.py`; 17 gates protected; 4 trim pins left for the pads |
| 2026-12-29 | LAY-05 | All blocks connected to one core, 1173 x 2798 um | 0 rule errors, netlist unique; pads, programming assembly, signoff missing |
| 2026-12-29 | EN-01 | Converter test in the fast corner had used the untrimmed bias code | Repeated: about 37 nJ per beat there, above the 30 nJ goal |
| 2026-12-29 | ME-01 | Feature set and network size repeated on DS1 patients only | Circuit's eight 94.20%, sets found on DS1 93.98 and 93.58%; size 32 to 128 no difference |
| 2026-12-29 | MM-01 | Six front ends with mismatch on transistors: own errors of F3, F7 and F8 are 3 to 20 times larger than the ten-chip score assumed | Ten-chip score repeated with the measured values: unchanged, 94.48% mean, 93.70% worst |
| 2026-12-29 | LAY-06 | Drawn classifier (`cls12`): strobe line beside the bias line of the decision circuit, 109 fF; the strobe edge flipped 2 of 8 decisions | Line moved and shielded in `cls13` |
| 2026-12-29 | LAY-07 | `cls13`: the latch of class N lay beside the mirror gate of V's current input, 11 fF; N winning raised V's current while the strobe was open, 2 of 8 decisions stored wrongly | Latches in their own block, class lines shielded (`cls14`, core `core13`). 12 of 12 beats store the class with the largest current, 10 of 12 the same class as the schematic (other two: margins 0.42 and 0.58 uA) |
| 2026-12-29 | FE-20 | Known since 27 December, now measured in full: P-wave sampler and R amplitude share the follower `e0`; a sampler step within 2.5 ms before FIRE lowers F3 and F8 by up to 37 mV (26% of the level, fades in 1.2 ms) | Cost modelled: 10% of beats above 5 mV, 0.06% of decisions change, DS1 and DS2 accuracy unchanged. Accepted; remedy would be a second follower |
| 2026-12-29 | VER-20 | Fast-corner front end and classifier had been labelled 45 C, but the scripts had 37 C fixed | Labels corrected; real runs at 45 C (fast) and 20 C (slow) with the trim of 37 C: DS2 94.01% and 94.75% (modelled), all 22 beats found and answered. Delays drift -10% and +15% |
| 2026-12-29 | VER-21 | Mixed corners sf and fs had never been run | 22 of 22 beats found and answered; DS2 95.02% and 95.16% (modelled) |
| 2026-12-30 | VER-22 | Front end had never been started from 0 V in the corners | Starts by itself in ss, tt, ff: 5 to 7 (ss, tt) and 3 (ff) false triggers before 1 s, then beats 2 to 5 found in each corner. F1 average needs an estimated 20 to 50 beats. Converter not in this run |
| 2026-12-30 | VER-23 | Complete final netlist, S beat: go came, the classifier did not start. Cause in this run: the simulator crossed the go edge in one step of 379 ns and lost the 15 ns start pulse of the sequencer (reproduced on the sequencer alone with a 400 ns step) | Run repeated with a fine time grid at go (mono.py MARK=...). Other three beats: N, V, F as the model |
| 2026-12-30 | CLS-21 | REAL FAULT found while checking VER-23: go is driven by a small inverter and the drawn wire has 0.48 pF, so its edge takes 0.3 (ff) to 17 us (ss, 20 C). In the slow corner the sequencer then does not start: the drawn chip would not classify. No earlier test had driver, wire and sequencer together | Two inverters added at the input of the sequencer (netlist ecg_system_v11.spice, chip.py). Starts in 14 of 14 cases (5 corners, 2 temperatures, 0.48 and 0.96 pF). cls15 and core14 redrawn: 0 rule errors, netlist match unique. Classifier runs with the real driver in progress |
| 2026-12-30 | VER-24 | Classifier with the new sequencer, real start driver and wire, all corners. Also: without a fine time grid the solver can step over the go edge in old and new version (`t_mark.py`) | 94 of 94 beats answered, all with the same class as with the ideal edge, 92 of 94 as the model (two ties); old sequencer in the slow corner 0 of 28. Drawn `cls15`: 12 of 12 as `cls14`. Files: `runclsgo.sh`, `results/clscor_v11.txt`, `log10/clspex15_*.txt`, `results/mark.txt` |
| 2026-12-30 | INT-16 | MISSING CIRCUIT: all corner results use 13 (ss), 15 (tt, fs), 18 (sf) or 24 (ff) mirror legs for the delays, but the netlist and the drawing had 15 fixed legs, no switches. Found with the drawn front end in the slow corner (go 141.5 ms after FIRE instead of 124.8) | 13 fixed legs + groups of 1, 2, 4, 8 with one PFET switch and one pin each (dt0..dt3, 0 V = on), netlist `ecg_system_v12.spice`. Delay current within 1.1 % of fixed legs at the codes in use, 2.5 % at any code, 7 cases (`t_legs.py`, `results/legs.txt`). fxcore12 and core15 drawn: 0 rule errors, match unique, complete.py without differences. Drawn front end ss: go after 125.2 ms |
| 2026-12-30 | VER-25 | NUMERICAL FAULT in all complete-netlist runs so far (tt_final, tt_fix, tt_v10): mono.py used the ngspice option bypass=1. It puts false noise of up to 14 mV pp on the amplifier outputs (loose and strict tolerances without bypass agree to 0.01 mV) and shifted FIRE by 1.6 to 4.9 ms. No other bench used the option. True effect of the converter ripple: 0.5 mV rms, 2 to 3 mV pp at lead 1, almost only through the bias line (`t_psr.py`) | bypass off in mono.py; four beats repeated with the final netlist v12 (`runmonoall.sh`), running |
| 2026-12-30 | VER-26 | Drawn classifier cls15 in the fast corner gave no result with 50 ns steps | Numerical: the solver steps over the start pulse. With 8 ns steps it starts and answers after 2.7 us (`t_clspexcor.py`). Slow corner: 6 of 6 as the schematic |
| 2026-12-30 | VER-27 | Start input of the classifier with random threshold errors, 25 chips each in ss, ss at 20 C, tt (`t_seqmm.py`) | 75 of 75 start exactly once; smallest start pulse 1.28, 1.08, 1.53 V |
| 2026-12-30 | VER-28 | Drawn front end (fxcore12) and drawn classifier (cls15) in the slow and fast corner | Front end: every beat found once, FIRE 2.1 to 2.8 ms later than without wiring, power 11.7 to 11.8 nW slow and 21.2 nW fast (schematic 17.3). Classifier: 6 of 6 answered in each corner, 6 of 6 and 5 of 6 with the class of the schematic (the other is a tie of 0.2 uA) (`pexcmp.py`, `t_clspexcor.py`) |
| 2026-12-30 | INT-17 | OPEN: with wiring the trigger stages of the delay cells conduct longer at each clock edge; about 100 instead of 16 pC per clock period in the fast corner, +3.1 nW | Documented with a proposed remedy (current limit in the first trigger stage). Costs about 1 nJ per beat typical; fast corner about 40 nJ per beat with wiring |
| 2026-12-30 | VER-29 | Corners and mismatch together | Transistors: four chips slow, four fast, every beat found; feature errors as in the typical corner except fast chip 3 (F3 and F8 20 mV off, sampling step 0.57 ms before FIRE, issue O31). Model, ten chips on DS2: slow 94.33 % (worst 93.69), fast 93.50 % (worst 90.39; five of ten below 94 %) (`mmcor.py`, `chipscor.py`). Calibration of five bias cells per chip is the proposed remedy, under test |
| 2026-12-30 | VER-30 | Complete-netlist runs aborted with "Timestep too small ... ven1#branch" once bypass was off | Rounding in the 34 pF input capacitors against the current tolerance of the electrode sources. Sources written as currents into 1 kOhm (`norton()` in `mono.py`); same waveforms within 1 mV |
| 2026-12-30 | VER-31 | Proposed calibration of five bias cells per chip, tested on ten model chips | Fast corner: mean 93.50 to 94.26 %, worst 90.39 to 93.30 %, chips below 94 % five to four, S recall 42 to 26 %. Typical: mean 94.48 to 94.62 %, worst 93.70 to 93.48 %. Slow: mean 94.33 to 94.47 %, worst 93.69 to 93.67 %. Useful for bad chips only, not part of the design (`CAL=1 chipscor.py`, `calsum.py`) |
| 2026-12-30 | VER-32 | Second database (St. Petersburg INCART, 75 records, 32 patients), frozen design scored once, rules written first | 93.02 % of 175,330 beats (nominal chip), ten chips 92.55 % (worst 91.08). Program check on DS1 repeated 95.62 % exactly. Interval over patients 85.9 to 97.1 %. S recall 59 % is mostly one patient; the others together 16 %. Nothing was changed because of the result (`incart.py`, `incart_eval.py`, `incart_diag.py`, `results/incart_plan.txt`) |
| 2026-12-30 | DET-37 | OPEN, found by VER-32: patient with a QRS of 0.32 mV in lead II (I03, I04, I05): 5,238 of 6,507 beats missed. All recordings with 0.71 mV or more lose at most 4.2 % | Proposed: amplitude check when the sensor is attached, or selectable gain. Reported as limitation O37 |
| 2026-12-30 | INT-18 | Energy in the fast corner (37 nJ schematic, 40 nJ with drawn wiring) misses the goal of 20 to 30 nJ | Accepted by the project owner on 30 December, because the typical chip (19 to 20 nJ) meets it. Both numbers stay in the reference |
| 2026-12-30 | VER-33 | Complete final netlist v12 in one run, no `bypass` option: N, S, V, F typical, V slow | All five answers as the model. Idle power 15.42 to 15.61 nW (mean 15.53), slow 13.90 nW; classification 6.73 to 7.64 nJ, slow 5.65; features 6 to 8 mV rms from the model, 17 mV worst (earlier runs up to 31 mV: solver artefact); supply 876.7 to 878.8 mV. Fast corner still running (`anamono.py`, `results/mono_v12.json`) |
| 2026-12-30 | VER-34 | Energy recomputed with the idle power of the final netlist | Mean 19.47 instead of 19.33 nJ per beat, median 18.65, 24.4 nW. The old value came from runs with `bypass=1` (`results/energy_v12.txt`; old: `results/energy_v10_P0_1535.txt`) |
| 2026-12-30 | VER-35 | Joint start of converter and front end: first run (netlist v10) met its limit of 20 hours without leaving data | No statement about the circuit. Restarted on netlist v12 with results saved every 50 ms (`t_startall.py`) |
| 2026-12-31 | VER-36 | Joint start of converter and front end, first 0.15 s of the run on netlist v12 | The converter reaches 0.80 V after about 4 ms and 0.868 V at 0.15 s with the complete front end as load; bias and common mode still rising. Run continues to the first found beats |
| 2026-12-31 | LIT-01 | Values of the comparison paper [40] had been read through an automatic summary | Read again in its Tables 3 and 6: 81.2 and 77.6 % confirmed. Added its DS2 table with four other networks under one protocol (Section 25.2a): mean F1 61 to 82 %, this work 77.6 % |
| 2026-12-31 | VER-37 | Complete beat V in the fast corner stopped at 0.3595 s: "timestep too small ... vin#branch"; the script then restarted it from the beginning until 32 GB of memory were used | No statement about the circuit. Cause: rounding of the current of the ideal 1.8 V source at very small steps, as with the electrode sources (VER-30, Section 23.15 of A). `mono.py` now checks the time reached, stops after an abort and saves every 10 ms. Repeated in two variants: input as current into 1 Ohm (`VINR=1`), and the old source with finer tolerance |
| 2026-12-31 | VER-38 | Joint start, run on netlist v12 up to 1.60 s | Common mode, bias and supply are at their working values from about 0.6 s; two pulses of the power-up and three FIRE pulses without a beat before 1.35 s, inside the 3 s that every score ignores. Supply dips to 864 mV at 1.4 s and recovers; cause to be checked. Not yet shown: the first found beat (R peak at 1.661 s) |
| 2026-12-31 | INT-19 | Supply dip once per power-up: the power-on reset ramp of each amplifier (`por`, 480 mV/s) creeps through the switching point of its Schmitt trigger, which conducts: peak 2.2 / 15.7 / 256 nA per amplifier in ss / tt / ff at an ideal supply (`t_smt.py`) | No change needed. Real converter with both stages (`t_porconv.py`): typical 875 to 851 mV (complete start-up run: 853 mV, correcting the 864 mV of VER-38), fast 962 to 873 mV; the falling supply switches the stages earlier, 90 instead of 512 nA, and the supply is back after about 60 ms. Falls inside the ignored first 3 s. First bench (`t_porbump.py`) discarded: it switched at 377 instead of 487 mV |
| 2026-12-31 | VER-39 | Joint start on netlist v12, typical, up to 1.80 s | First beat after settling found: FIRE 1.6596 s for the R peak at 1.661 s, `go` 121.0 ms later. No start value, no holding source; classifier not included |
| 2026-12-31 | VER-40 | Joint start on netlist v12, typical, finished at 3.0 s; reset dip also at 45 C | Beats at 1.661 and 2.709 s found: FIRE -1.1 and -1.2 ms, `go` 121.0 and 121.2 ms later. 71 nJ from 1.8 V in 3 s. Reset dip in fast silicon at 45 C: 963 to 871 mV, recovered. Not covered: classifier, slow and fast corner of the joint start (`log10/startall_nt4.txt`, `porconv_ff45.txt`) |
| 2026-12-31 | VER-41 | Reading of the start-up corrected: the first beat is not missed by the detector. The amplifiers hold themselves in reset, output flat, until 0.8 s (ff), 1.05 s (ss, tt), and 1.45 s when started with the converter | The trigger 9.6 ms after the first R peak in the typical run of 29 December was a coincidence, not a late detection. Section 18.3 corrected, figure `wave_startup.png` added. No change of the circuit |
| 2026-12-31 | VER-42 | Complete netlist v12, V beat in the fast corner (1.98 V), finished in both variants of VER-37 | Class V, as model and annotation, in both. `go` 117.2 ms after FIRE, answer after 2.33 us, classification 13.41 and 13.49 nJ, supply 970.9 to 973.2 mV, idle 32.5 nW (input as current) and 31.0 nW (finer tolerance), 31.6 nW without classifier. Features before the wake-up 7 mV rms from the front end alone in the same corner. Energy in this corner therefore about 38 to 39 nJ per beat, with drawn wiring about 41 to 42 (was 37 and 40). All six complete-netlist beats now as the model |
