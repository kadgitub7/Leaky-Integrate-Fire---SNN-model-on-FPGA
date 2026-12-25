# Analog feature extractor and complete ECG system

Two ECG leads and an R-peak trigger in, one-hot beat class out (N S V F Q), all on SKY130 devices.
This folder adds the feature extractor, the second-lead amplifier, a converter that starts by itself, and the matched classifier. The complete netlist is `spice/ecg_system.spice` (written by `export.py`).

**Ideal on purpose:** the R-peak trigger is a pulse at the annotated R peak. Another team is finishing that detector.

## Results (24 December 2026)

| Item | Result | Basis |
|---|---|---|
| DS2 accuracy, nominal chip | **95.14%** | all 49,654 beats, calibrated model of the analog chain, ideal trigger |
| DS2 accuracy, 10 simulated chips | **mean 94.47%, sd 0.37, worst 94.09%** | ReRAM spread, classifier offsets, extractor errors and a 2% delay spread |
| Recall N / S / V / F, nominal | 98.9 / 35.6 / 87.5 / 19.6% | Q: 0 of 7 beats; macro F1 over NSVF 0.632, j-kappa 0.715 |
| Recall S over chips | 28% +- 27 | **weak and very variable**; V 87.8% +- 3.5 |
| Held-out DS1 patients (two halves) | 93.9 / 93.8% nominal, 93.1 / 93.4% on chips | used for all design choices |
| Classifier energy | 6.9-9.0 nJ per beat, mean 7.3 | 18 beats, transistor level; standby 0.15 nW |
@SYSTEM@

Worst patients: 232 (47%), 213 (85.5%). Without 232 the accuracy is 96.9%.

**About DS2:** it was scored twice with earlier classifiers (2026-12-23), and the end-to-end test beats below come from it. This design's weights were frozen before its one nominal score, and no choice was made from the result. After that score two circuit changes were made that leave the nominal function alone (larger bias mirror, regulator removed); the weights were not changed. It is still not an untouched test set.

## The chain

| Block | What it is | Where |
|---|---|---|
| Lead 1 amplifier | `fe9` of the detector team, frozen copy of 24 December (gain about 95) | `spice/rpeak_chip_v9_snapshot_2026-12-24.spice` |
| Lead 2 amplifier | the same amplifier with a smaller tail and no output follower | `fe2.py` |
| High-pass and followers | 6 pF into a unity-gain OTA of a few pA, about 1.4 Hz, slew limited so a QRS hardly moves it; NFET follower in its own p-well | `fxckt.py` |
| Eight features | switched capacitors, see below | `fxckt.py` |
| Classifier | `classifier_v2` crossbars, neurons and decision unchanged; input stage matched to these features, weights retrained on DS1 | `clsys.py`, `train.py`, `results/weights.npz` |
| 1.8 V to 0.88 V converter | switched-capacitor halver with a new start-up; 20 nF off chip | `halver.py`, `t_conv.py` |

### How a feature is made

Seven of the old feature circuits used differential pairs that bend, need static current and pick up offsets. Here every difference is made on one small capacitor:

1. Between beats the top plate rests on the common level `vcm` and the bottom plate sits on the **old** value.
2. At the trigger the top plate is released.
3. The bottom plate moves to the **new** value, so the top plate shows `vcm + new - old`.

There is no gain stage, so nothing bends, and the feature is right to a capacitor ratio. `vcm` also drives the classifier's reference, so common errors cancel.

| Pin | Feature | Definition in the circuit |
|---|---|---|
| f0 | F1 | RR minus its running average (weight 1/16 per beat) |
| f1 | F4 | lead 2 at R minus the last beat's; the classifier takes the magnitude |
| f2 | F2 | RR minus the last RR |
| f3 | F5 | P wave (R - 131 ms on average) minus baseline (R - 201 ms on average) |
| f4 | F6 | lead 1 at R + 82 ms |
| f5 | F3 | lead 1 at R minus the last beat's |
| f6 | F7 | lead 1 at R + 68 ms minus R + 14 ms |
| f7 | F8 | lead 1 at R |

F5 needs the signal from before the R peak. Predicting the next beat failed in the old design whenever the rhythm changed. Here ten capacitors store lead 1 in turn every 23.6 ms, so the P wave is already in memory when the trigger comes.

Changed from the Python reference on purpose: F1 averages over 16 beats instead of 67 (a 30 pF capacitor instead of 130 pF, and slightly better on held-out patients); F7 has the opposite sign; both leads pass a 1.4 Hz high-pass (better on held-out patients than none). The classifier is trained on the features **as the circuit makes them**.

## How it was checked

1. **Extractor against its own definition**: transistor output compared with the difference it should form.
2. **Model against transistors**: the model (`amp.py`, `sc.py`) contains the measured OTA and pseudo-resistor curves, the slew-limited high-pass, the followers with their switched load, and the charge balance of every capacitor. Its constants are fitted to transistor runs (`fitamp2.py`, `fitfol.py`).
3. **End to end**: beats drawn at random from DS2 with a fixed seed (`pick.py`), 4 per class N S V F, plus a window of record 208 with two beats. Stage 1 simulates the ECG through both amplifiers and the extractor; stage 2 wakes the full classifier on the capacitor voltages stage 1 left behind (`e2e.py`).
4. **All of DS2** goes through the model, because the netlist needs 5 to 25 minutes per beat.

**Agreement of model and transistors** (18 beats, `results/cmp_final.txt`): mean error 1.5 mV or less on every feature, rms 0.7-3.7 mV except F6 and F7 (6 mV, where a tiny time shift on a steep slope is a large voltage). Full ranges are 80-500 mV.

**End-to-end beats** (`results/e2e_table.txt`): the transistor classifier agreed with the model on the same capacitor voltages in 16 of 18 beats; the other two were near-ties (margin 1 uA or less out of about 40). Against the model that starts from the ECG alone it agreed in 14 of 16. This beat list holds equal numbers of N, S, V and F, mostly hard classes, so its hit rate (10 of 18 right) says nothing about accuracy on normal data.

**Extractor alone** (`cmp_mc.py`, record 208): each feature is within 1.1 mV of the difference it should form (nominal), within 2.5 mV in the slow and fast corners, and mismatch adds 0.2-0.5 mV.

**Delays.** The first version spread 9.6% from chip to chip: the bias mirror shared by all delay cells was one small transistor pair. A larger mirror and double-size cell sources cut this to 2.0% on the same seven simulated chips. Corners still move all delays together:

| Corner | go after R, no trim | with trimmed mirror legs |
|---|---|---|
| typical | 83.0 ms | 16 legs |
| slow | 95.7 ms (+15%) | 85.4 ms with 14 legs |
| fast | 72.4 ms (-13%) | 80.0 ms with 18 legs |

Effect of a common delay error on accuracy (DS1, 95.72% nominal; earlier amplifier version): -20% 92.5, -10% 94.9, -5% 95.5, +5% 95.8, +10% 95.7, +20% 95.3%. So a fast-corner chip needs the trim.

**Against the Python reference** (`results/rho_final.txt`, all DS1). The old goal was a rank correlation of 0.97 with the Python features and a 225 mV range on every pin. Most features do **not** meet it, on purpose: the classifier is trained on what the circuit makes, so its accuracy does not depend on matching the reference.

| | F1 | F4 | F2 | F5 | F6 | F3 | F7 | F8 |
|---|---|---|---|---|---|---|---|---|
| correlation with raw reference | .94 | .70 | .94 | .83 | .59 | .77 | .97 | .88 |
| with reference after an ideal high-pass | .94 | .85 | .94 | .87 | .97 | .91 | .98 | .995 |
| range of 99% of beats, mV | 156 | 180 | 220 | 86 | 137 | 423 | 457 | 438 |
| beats beyond the input range | .7% | .7% | .4% | .7% | .6% | .7% | .5% | .3% |

**Converter** (`results/conv_*.txt`, starts by itself, 20 nF):

| Corner | Output | Efficiency, clock and bias reference counted as loss |
|---|---|---|
| typical, 37 C, 1.8 V | 879 mV | 74.7% at 10.9 nW |
| slow, 37 C, 1.71 V | 830 mV | 80%, starts in 1.2 s |
| slow, 20 C, 1.71 V | 829 mV | 80%, starts in 3 s |
| slow, 37 C, 1.62 V | 785 mV | 80%, starts within 9 s |
| fast, 45 C, 1.98 V | 974 mV | 57% |

A run at slow, 32 C, 1.62 V had not started after 2 s and was not run longer. Use 1.8 V +-5%.

## Problems found and fixed on the way

| Problem | Cause | Fix |
|---|---|---|
| F3 jumped by 74-126 mV on tall R waves while the classifier woke up | the 0.9 V switch under the capacitor hardly conducts at 0.5-0.6 V | two small NFETs on the classifier's 1.8 V enable; shift now below 25 mV on the largest features and proportional to them, below 10 mV otherwise |
| F5 off by up to 13 mV | neighbouring memory capacitors were joined for a moment when the clock moved on | read gates that are open while the clock steps |
| Feature pins moved 35-75 mV at classifier wake-up | the input pairs pull charge from the hold capacitors | smaller pairs and dummy PFETs; the remaining shift is known and included in training |
| Converter waited at 0.52 V | start-up voltage too low for the bias reference that feeds the converter's own clock | start-up follower on 3/5 of the input; the bias line pulls it off once the reference runs |
| On-chip delays spread 9.6% between chips | one small mirror sets every delay | 16-fold mirror area, double-size sources: 2.0% |
| F1 and F2 off by 8 mV after that change | first version used stacked transistors; stacks of different length do not scale in the model, so the interval timer ran 13% off | long devices in parallel, no stacks |
| Classifier regulator would have cost 10 nW all the time | `ldo.py` draws 5.5 nA at rest and needs 1 uF | removed: the classifier logic takes almost no charge and runs from the converter; same decision and currents at 0.88 V |
| Amplifier simulations drifted by tens of mV | milliohm series resistors in the PDK capacitor model: rounding errors of 1e-13 A on nodes with fA currents | resistor-free capacitor in simulation (`fx.CAP`); three solver settings then agree to 0.1 mV |
| Gain 9% off half-way through | the detector team changed their amplifier (feedback capacitor 8x8 to 7x7 um) while this folder read it live | frozen copy, model refitted, classifier retrained |

## Open points

1. **R-peak trigger is ideal.** The real detector brings jitter, missed and extra beats. Earlier tests: 2.8 ms jitter costs about 0.2 points, 5.6 ms about 1 point. Retrain on DS1 with the real trigger times before the final score.
2. **S recall is low and differs from chip to chip.** It is low on the training patients too (16%), so it is not a DS2 or circuit-corner effect; improving it means changing features or training.
3. **Delay trim**: 14 to 18 mirror legs, set once per chip. How the setting is stored (fuse, metal option) is not designed.
4. **Slow and fast corners end to end** are not simulated; only the blocks are. The classifier takes 15 nJ per beat at fast, 50 C.
5. **ReRAM spread** comes from another process, and the ReRAM is the PDK's equation as a behavioural source, the only non-transistor line in the netlist.
6. **Noise** of the extractor is not simulated (kT/C on 1 pF is 0.07 mV; the amplifier's input noise is the detector team's figure).
7. No layout; wiring and stray capacitances are estimates. The converter's 20 nF is off chip.
8. The ring clock's ninth-step kick on lead 1 (up to 24 mV, gone after a few ms) hits a sample now and then. Simulated cost: 0.02 points or less.

## Files

| File | Use |
|---|---|
| `fxckt.py` | transistor netlist of the extractor |
| `fx.py`, `t_fx.py`, `cmpfx.py`, `cmp_mc.py`, `runmc.sh` | simulation set-up; extractor alone, corners, mismatch |
| `amp.py`, `sc.py`, `ftwin.py` | calibrated model; Python reference features |
| `e2e.py`, `pick.py`, `rune2e.sh`, `runcls.sh`, `cmp_e2e.py`, `plot_e2e.py` | transistor-level end-to-end runs |
| `train.py`, `score.py`, `score_chips.py`, `tol.py`, `exp1.py`, `exp2.py` | training on DS1, scoring, tolerance, design choices on held-out DS1 patients |
| `halver.py`, `t_conv.py`, `t_div.py` | converter |
| `full.py` | one beat through the exported netlist, 1.8 V only |
| `t_mirror.py`, `t_idle.py`, `rho.py`, `table.py` | delay mirror, classifier standby, comparison with the Python reference, end-to-end table |
| `export.py` | writes `spice/ecg_system.spice` |
