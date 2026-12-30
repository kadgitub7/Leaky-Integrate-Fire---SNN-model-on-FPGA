# R-peak detector v10

v9 (`../rpeak_detector_v9`, unchanged) with other load transistors in its amplifiers. Reason: in the slow corner at 0.83 V, v9 fired 37 to 77 ms late on record 111. All results are **simulated** at transistor level with real ECG at the amplifier input.

## Cause

Every amplifier in v9 has standard PFET mirror loads. In the slow corner such a PFET needs about 575 mV of gate voltage even at 15 pA. From an 830 mV supply that leaves 66 mV across the input pair, so the comparators and followers stop working properly just when a small beat arrives.

## Change (`build10.py`)

| Part | v9 | v10 |
|---|---|---|
| Loads of all detector amplifiers | standard PFET | low-threshold PFET, long and narrow, several in series |
| Tails of XO2 to XO4, slope block XT12 | | twice the current, where larger loads would slow the path |
| Threshold follower XM7a | 6.93 um fingers | 6 um fingers x 13: floor 17 to 19 mV in all corners |
| Main loads of both ECG amplifiers | 75/3 x 2 | 5/30, three in series, x 5: same gain in the typical corner, 176 instead of 95 (open loop) in the slow one |

The amplifier gain depends on its open-loop gain. A first version with other main loads made the ECG 14 % smaller in the typical corner; those runs are in `old_amp/` and are not used.

## Quick restore after an electrode step (fault found and corrected)

The amplifiers have a circuit that pulls the output back quickly when it leaves the working range. In the slow corner the upper half of that circuit in v9 **never worked**: its comparator pulls the output down with the transistor whose gate is the rising signal, so the low level rises with it and does not reach the Schmitt trigger. v10 uses the mirror image of the lower comparator (which always worked) and one more inverter (`build10.py`, test `t_rs.py`, `results/restore_window.txt`).

| Output level that starts the restore, up / down, mV | typical | slow, 0.83 V | fast |
|---|---|---|---|
| v9 | 157.6 / -115.6 | **none** / -123.5 | 108.7 / -108.7 |
| v10 | 111.6 / -113.9 | 117.9 / -120.6 | 105.3 / -107.2 |

## FIRE times against the annotated R peak, ms (first FIRE of each beat)

| Record @ start, s | v9 typical | v10 typical | v9 slow | v10 slow, 0.83 V | v10 fast, 0.974 V |
|---|---|---|---|---|---|
| 106 @ 600 | | -1.2, -0.8 | | -1.8, -1.7 | |
| 108 @ 700 | -1.0 | -1.0 | | -1.8 | -1.2 |
| 111 @ 1174 | -0.5, -0.5 | -1.8, -0.6 | **76.6, 37.0** | **-2.1, -1.1** | |
| 114 @ 500 | miss, -8.0 | miss, -8.1 | | 49.2, -7.7 | |
| 118 @ 901 | | -1.0, -1.1 | | -1.5, -1.5 | |
| 119 @ 500 | | -1.2, -1.1 | | -1.5, -1.6 | |
| 201 @ 1571 | | | | -4.3, -0.9 | |
| 203 @ 600 | | 0.1, 0.3, -1.0, -4.8 | | 0.6, 0.3, -1.5, -6.0 | |
| 207 @ 900 | | 0.2, 0.1 | | 1.2, 0.8 | |
| 208 @ 1070 | -0.5, -2.0 | -0.8, -2.8 | | -1.0, -4.9 | -1.3, 0.9 |
| 215 @ 700 | | -0.8, -1.0, -0.9, -1.0 | | -1.1, -1.1, -1.0, -1.2 | |
| 223 @ 800 | | | | -1.2, -1.2, -1.2 | |

Record 203 has large steps that start the quick restore. Before its correction the typical run had one extra FIRE at 1.601 s and the last beat of the slow run came 8.0 ms early; with the correction there is no extra FIRE and the slow one is 6.0 ms early (`log/*_rs.txt`; the older logs of 203 are kept).

Other corners: 108 slow-fast -1.6 ms, fast-slow -0.8 ms; 208 slow at 0.81 V -1.0 and -5.3 ms. (`false [1.18]` in the logs is the third beat of 208, which lies too close to the end of the window to be counted.)

- **Slow corner, 0.83 V: 28 beats from 12 records.** All 28 were found. 25 fired within 5 ms of the annotation; the others are the two very small beats of 114 (49 ms late, 7.7 ms early) and one broad beat of 203 (6 ms early). No false FIRE.
- The first beat of 114 is missed in the typical corner by both versions. It is a very small beat, not a corner effect.
- v10 fires up to 1.3 ms earlier than v9 in the typical corner, 0.4 ms on average over the beats that both have run.
- A second FIRE 18 to 38 ms after the first (108, 111, 118) belongs to the second peak of the QRS and is intended. The extractor starts on the first one.

## Yield (behavioural model with mismatch, 100 simulated chips)

Gain 103, floor 18 mV, trimmed: sensitivity at least 99.4 % on 85 chips, precision at least 99 % on 98, both on 84. Mean sensitivity 99.55 % (worst chip 99.25), mean precision 99.47 % (worst 98.72). Within 1 ms of the peak: 94.2 % of the beats on the mean chip, 88.4 % on the worst.

## Power

Amplifier and detector together 7.7 to 7.8 nW typical (v9 7.2), 7.8 to 7.9 nW slow, 11.8 to 12.1 nW fast.

## Limits

- Twelve DS1 records, short windows. The statistics over all beats come from the behavioural model.
- Low-threshold PFETs mismatch about 1.5 times more for the same area; the yield above includes this with the new areas.
- 16 of 100 simulated chips miss one of the two yield limits.
- The trim code for each corner is still set by hand.
- The drawing (`../Complete_imp/layout`, 613 x 732 um, rule check and schematic match clean) has not been simulated as drawn.

## Files

`build10.py` generator and netlist patch, `lead10.py` one window, `runlead.sh` queue, `t_op.py` operating points, `t_load.py` and `t_amp.py` choice of the loads, `yield10.py` yield.
