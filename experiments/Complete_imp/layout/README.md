# Layout, first pass

Drawn from the final netlist `../feature_extractor/spice/ecg_system.spice` by script (`genlay.py`, `genarr.py`), so every change of the netlist can be redrawn in minutes. Tools: Magic 8.3.721 (built from source), netgen 1.5.133, KLayout 0.28.16, all in WSL Ubuntu with the SKY130B rule files.

**This is a block-level first pass, not a finished chip.** The blocks are not connected to each other, there are no pads, and two parts are not drawn (below).

![floorplan](floorplan.png)

## Design rules and netlist comparison

Every drawn block has 0 design rule errors (Magic, full rule set) and its extracted netlist matches the schematic uniquely (netgen). The checks themselves were tested with layouts broken on purpose: a spacing error and a swapped connection were both found.

| Block | Size, um | Area, mm2 |
|---|---|---|
| `fe9` amplifier lead 1 | 312 x 523 | 0.163 |
| `fe2` amplifier lead 2 | 303 x 440 | 0.133 |
| `fxcore` feature extractor | 649 x 994 | 0.645 |
| `rpeak_detector_v9` | 510 x 583 | 0.298 |
| `iref9`, `bias9` bias reference and bias cell | 285 x 188, 182 x 143 | 0.054, 0.026 |
| `xbar1`, `xbar2` ReRAM arrays, 1152 + 325 cells | 83 x 65, 10 x 217 | 0.005, 0.002 |
| `wta` decision circuit | 84 x 137 | 0.012 |
| `fdly_*` the seven delay cells on their own | | |
| **Drawn so far** | | **1.34** |
| Chip with pads and the two estimated parts | 1770 x 1500 | 2.66 |

Not drawn: the classifier's drivers and neurons (resistors) and the converter (native-threshold transistors, 200 pF). The generator does not support these devices yet; their areas are estimates.

## What the wiring does (simulated with the extracted netlists)

| Block | Without wiring | With wiring | Verdict |
|---|---|---|---|
| `fe9` gain | 112.7 | 99.4 in the first drawing, 112.4 now | the first drawing had 44 fF of wiring across the 77 fF feedback capacitor. Fixed: grounded shields beside the sensitive wires, capacitors redrawn smaller by what is left |
| `fe9` 60 Hz common-mode rejection | 54.7 dB | 59.8 dB | fine |
| `fe2` gain, rejection | 64.6, 67.9 dB | 62.8 (-2.8%), 72.2 dB | fine, gain error inside the tolerance (the 64.6 belongs to this bench, which loads the output with 6 pF; with the real 0.7 pF load the schematic gives 96 at 10 Hz) |
| Delay cells drawn on their own | | -0.23 to +0.42%; pause cell +1.8% (10 us, no effect) | fine |
| ReRAM arrays | assumed 500 fF per row, 100 to 300 fF per column | 52 to 55 and 14 to 49 fF | the assumption was pessimistic |
| Classifier with extracted arrays and decision circuit | | same answer in 16 of 16 DS1 beats, currents within 0.26%, +0.07 nJ, answer after 2.56 us | fine |
| Front end with both amplifiers and all delay cells extracted | | 3 beats (S F V): triggers within 1 ms of the run without wiring, same power | fine |
| **`fxcore` drawn in one piece** | | **not usable as it is, see below** | needs a second drawing |

### The feature extractor needs a second drawing

It passes the rule check and the netlist comparison, but its wires are long and its capacitors are small:

1. **Feature capacitors (1 to 2 pF) lose 10 to 19% of the signal** into 140 to 260 fF of wiring. With the frozen weights this costs 0.2 points of accuracy and 3.5 points of V recall on DS1 (`../feature_extractor/t_wire.py`: 96.13 to 95.91%, V 86.3 to 82.8%). It is a fixed gain per feature, so the classifier's input resistors can take it back without retraining.
   Shield lines (now drawn) stop the features from disturbing each other: 33 to 158 fF between neighbouring features and clocks fell to a few fF, but the total stays the same.
2. **Delay cells spread out over the block** pick up 570 to 660 fF each, 43% of the smallest delay capacitor. That is far too much for the sample times. The same cells drawn compactly are within 0.5%, so the extractor must be assembled from those finished cells instead of being drawn flat.

The detector drawn in one piece has the same kind of wiring (up to half of its smallest 1 pF capacitors). It was not simulated with its wiring.

## Next steps for the layout

1. Assemble the extractor from the finished delay cells, with short wires to the feature capacitors; extract and simulate again.
2. Same for the detector, together with the detector team.
3. Resistors and native transistors in the generator; draw the classifier's analog part and the converter.
4. Matching: common-centroid pairs in the amplifiers and mirrors, dummy cells at the array edge. Not done in this pass.
5. Connect the blocks, pads with ESD protection, metal density, antenna rules, whole-chip check.

## Files

| File | Use |
|---|---|
| `genlay.py`, `genarr.py`, `capfix.json` | layout generators; capacitor corrections for the wiring |
| `lay.sh`, `check.sh` | draw and check in one go: `lay.sh "fe9 300" "xbar1"`; results `chk_*.txt` |
| `pex.py`, `sys_pex.py`, `coup.py` | extracted netlist for the simulator; put into the whole front end; wiring per node and its worst neighbours |
| `t_pex.py`, `t_cls.py` | amplifiers and delay cells; classifier, with and without wiring |
| `floorplan.py`, `shot.py` | floorplan, pictures |
| `*.gds`, `*.mag`, `*_lvs.txt` | layouts and comparison reports |

Magic counts the capacitance between metal 4 and metal 3 under a MIM capacitor twice (84 aF/um2 on top of the capacitor model); `pex.py` takes it out.
