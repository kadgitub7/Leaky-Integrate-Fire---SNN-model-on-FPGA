# Layout

Drawn from the netlist `../feature_extractor/spice/ecg_system_v11.spice` by script (`genlay.py`, `assemble.py`, `genarr.py`), so every change of the netlist can be redrawn in minutes. Tools: Magic 8.3.721 (built from source), netgen 1.5.133, KLayout 0.28.16, all in WSL Ubuntu with the SKY130B rule files.

**State of 30 December: every block of the system netlist is drawn, and the blocks are connected to one core that passes the rule check and the netlist comparison. This is still not a finished chip:** pads with their protection, the assembly of the programming circuit, metal density and a signoff check with a second tool are missing.

![floorplan](floorplan.png)

## The connected core (`assemble_core.py`)

`core15`: 1173 x 2797 um = 3.28 mm2, 0 rule errors, netlist match unique. With pads and programming circuit about 1.43 x 3.06 mm = 4.4 mm2 (estimate).

The blocks stay cells. 39 nets are routed on metal 3 and 4 by a maze router that sees every shape of the blocks. Sensitive lines come first and keep 0.8 um more distance. The eight feature lines between extractor and classifier are 84 to 162 um long. `flatcheck.py` and `_qs.py` check all 100 block pins for opens and shorts without Magic.

Capacitance of the start line `go`, 0.48 pF: 248 fF in the classifier, 194 fF in the extractor, 39 fF between them.

Five checks, because the netlist comparison alone was not enough (see the fault below):

1. Magic, full rule set.
2. netgen: drawing against the schematic that the drawing script writes.
3. `complete.py`: that schematic against the system netlist, with its own reader. 0 differences for all blocks, except the balance capacitors of the amplifiers and the reduced delay capacitors, both on purpose. The core is compared as a whole too (`complete.py`): 2,050 transistor groups, 185 capacitors, all 1,477 cells with row and column.
4. `antenna.py`: metal area on every gate while the metal is etched. Magic's own command reported nothing even for a layout that was made wrong on purpose, so this check was written new and tested on that layout.
5. Simulation of the drawing with its wiring (`../feature_extractor/t_clspex.py`, `t_clscmp.py`, `corner.py` with `PEX=2`).

## Second drawing (29 December)

| Block | Size, um | Area, mm2 | Rule errors | Netlist match |
|---|---|---|---|---|
| `cls15` classifier with both arrays | 758 x 1444 | 1.094 | 0 | unique, 4,089 devices, 2,155 nets |
| `fxcore12` feature extractor | 491 x 1306 | 0.641 | 0 | unique, 592 devices, 245 nets |
| `rpeak_detector_v10` | 613 x 732 | 0.449 | 0 | unique, 389 devices, 258 nets |
| `fe9_10` amplifier lead 1 | 328 x 535 | 0.175 | 0 | unique |
| `fe2_10` amplifier lead 2 | 321 x 506 | 0.162 | 0 | unique |
| `c_halver` converter | 193 x 754 | 0.146 | 0 | unique |
| `iref10` bias reference | 272 x 199 | 0.054 | 0 | unique |
| `bias9`, `vbdio` | 182 x 143, 46 x 7 | 0.026 | 0 | unique |

Drawn blocks together: 2.74 mm2.

**Faults found in the drawings and corrected**

- **Held features beside the enable line (`cls11`).** Four groups had a feature line next to `enb`, which swings by 1.8 V at the wake-up. 18 fF of coupling on the 1 to 2 pF hold capacitors moved the features by up to 19 mV and the reference by 10 mV; 1 of 4 beats was decided differently (the strobe fault below was present too). In `cls12` every held node has empty and grounded tracks on both sides, in the groups and in the channel (`SHLD` in `genlay.py`, `HELD` in `assemble_cls.py`): 1.4 to 3.2 fF, and at most 4 mV.
- **Strobe beside the bias line of the decision circuit (`cls12`).** 109 fF between `stb` and `nb`. The right class was found, but the strobe edge moved the bias and the latch stored V: 2 of 8 beats wrong, one with a margin of 2.5 uA (`../feature_extractor/t_wtadbg.py`). In `cls13` strobe and start line run on the other side of the channel between grounded lines (`EDGE` in `assemble_cls.py`). `couple.py` lists the remaining couplings from switching to quiet lines.
- **Latch of N beside the mirror gate of V's current input (`cls13`).** 11 fF. When N won, its latch raised V's current from 42 to 53 uA while the strobe was open, and V was stored: again 2 of 8 beats. In `cls14` the latches are a block of their own (`lat`) and the ten class lines run between grounded lines (`OUTL`). Result: 12 of 12 beats store the class with the largest current; 10 of 12 the same class as the schematic, the other two have margins of 0.42 and 0.58 uA there.
- **The classifier did not start in the slow corner (`cls14`, `core13`).** Not a drawing error, but found because of the drawing: the line `go` from the extractor to the classifier has about 0.48 pF, and the small inverter that drives it needs 0.3 us (fast) to 17 us (slow, 20 C) for the edge. The start pulse of the sequencer needs a fast edge: in the slow corner it reached 0.74 V and nothing started. Two inverters at the input of the sequencer (four transistors, netlist v11) make the edge fast again. `cls15` contains them (cores from `core14` on); the size did not change. 12 of 12 beats give the same class as `cls14` (`../feature_extractor/t_clspex.py`, now with the real driver of `go`).
- **No switches for the delay trim (`fxcore11`, `core14`).** The corner tests assume 13 to 24 legs of the mirror that sets the delays; the netlist and the drawing had 15 fixed ones. Found by simulating the drawn front end in the slow corner: `go` after 141.5 ms instead of 124.8 ms. `fxcore12` has 13 fixed legs and groups of 1, 2, 4 and 8, each with a switch and a pin `dt0` to `dt3` (0 V = on, netlist v12). Drawn front end, slow corner, 13 legs: 125.2 ms.
- **17 gates with too much metal (antenna rule).** `antenna.py core15 fix` puts a small n+ diffusion with its own substrate contact under each of these wires. All are logic nets. **Run it again after the blocks have been redrawn**, the drawing scripts do not contain the diffusions. Four cases are left, the pins of the current trim; their pads need diodes anyway.
- **A missing buffer in the classifier (`cls10`).** Two parts of the netlist had the same name (`Xvcm`, a buffer and a capacitor). The drawing script kept only one, in the drawing *and* in the schematic it is compared with. The comparison passed, the drawn classifier did not work. Found by simulating the drawing. Names are now made unique, and `complete.py` compares with the system netlist independently.
- **Groups with ground only through the substrate.** Every group now has a metal connection to ground.
- **Supply rails too thin** (1.6 um over 1.4 mm). Now 5 um on metal 3 and 4 on both sides of the channel: 12 to 27 ohm to each group. With these resistances in the simulation (`../feature_extractor/t_rails.py`) 6 of 6 decisions stay the same, largest current change 0.08 uA.

**How the extractor was redrawn (`assemble.py`).** It is no longer drawn in one piece. 22 functional groups are drawn compactly and stand in two columns, joined by one wiring channel. Each delay cell is its own group. The feature capacitors stand at the edge that faces the classifier. In the channel every sensitive line runs between grounded lines, with more distance than the rules ask for.

Table: wiring on the sensitive nodes, share of the capacitor on the node (`cmpwire.py`)

| Node | First drawing | Now |
|---|---|---|
| Feature lines f0 to f7 | 3.6 to 23 % | 1.7 to 5.0 % |
| Lower plates b1, b2, b3, b5 | 16 to 27 % | 1.8 to 2.1 % |
| Beat memories m0, m1 | 22 to 26 % | 7.8 to 9.1 % |
| Delay cell nodes | 270 to 657 fF | 39 to 89 fF, already contained in the drawn size of their capacitors |

**Amplifiers with their wiring (`t_pex.py`)**

| | Schematic | Drawn, with wiring |
|---|---|---|
| `fe9`: gain at 10 Hz, rejection at 60 Hz | 112.1, 61.9 dB | 112.7, 60.8 dB |
| `fe2`: gain at 10 Hz, rejection at 60 Hz | 65.2, 80.7 dB | 63.7, 78.8 dB |

The first version of the new amplifier drawing had only 50.7 dB rejection, because the wiring loaded the two inputs differently (440 against 345 fF). A small capacitor to ground on the lighter side (`BAL` in `genlay.py`) makes them equal within 4 fF.

---

The rest of this page describes the first drawing of 27 December (`NET=ecg_system.spice`), kept as a record.

## First drawing: design rules and netlist comparison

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

### Why the feature extractor needed a second drawing

It passes the rule check and the netlist comparison, but its wires are long and its capacitors are small:

1. **Feature capacitors (1 to 2 pF) lose 10 to 19% of the signal** into 140 to 260 fF of wiring. With the frozen weights this costs 0.2 points of accuracy and 3.5 points of V recall on DS1 (`../feature_extractor/t_wire.py`: 96.13 to 95.91%, V 86.3 to 82.8%). It is a fixed gain per feature, so the classifier's input resistors can take it back without retraining.
   Shield lines (now drawn) stop the features from disturbing each other: 33 to 158 fF between neighbouring features and clocks fell to a few fF, but the total stays the same.
2. **Delay cells spread out over the block** pick up 570 to 660 fF each, 43% of the smallest delay capacitor. That is far too much for the sample times. The same cells drawn compactly are within 0.5%, so the extractor must be assembled from those finished cells instead of being drawn flat.

The detector drawn in one piece has the same kind of wiring (up to half of its smallest 1 pF capacitors). It was not simulated with its wiring.

## Next steps of the first drawing (record)

1. Done 29 December: extractor assembled from compact groups.
2. The detector is still drawn in one piece, with up to half of its smallest capacitors in wiring.
3. Resistors and native transistors in the generator; draw the classifier's analog part and the converter.
4. Matching: common-centroid pairs in the amplifiers and mirrors, dummy cells at the array edge. Not done in this pass.
5. Connect the blocks, pads with ESD protection, metal density, antenna rules, whole-chip check.

## Files

| File | Use |
|---|---|
| `assemble_core.py`, `flatcheck.py`, `_qs.py` | the connected core; pin check without Magic |
| `assemble_cls.py`, `sys_cls.py` | classifier as an assembly; the drawn classifier in the simulator, with line resistance |
| `complete.py` | independent comparison of the drawn schematics with the system netlist |
| `pinreach.py`, `core_blocks.spice` | reader for the layout files; the three unit diodes of the bias line |
| `t_elec.py`, `t_esd.py` | electrode models in front of the drawn amplifiers; pad diodes |
| `genlay.py`, `genarr.py`, `capfix.json` | layout generators; capacitor corrections for the wiring |
| `assemble.py`, `cmpwire.py`, `quickshort.py` | extractor as an assembly; wiring per node; fast check for shorts without Magic |
| `drc_when_free.sh`, `checkall.sh` | rule and netlist check of several blocks as soon as memory is free |
| `lay.sh`, `check.sh` | draw and check in one go: `lay.sh "fe9 300" "xbar1"`; results `chk_*.txt` |
| `pex.py`, `sys_pex.py`, `coup.py` | extracted netlist for the simulator; put into the whole front end; wiring per node and its worst neighbours |
| `t_pex.py`, `t_cls.py` | amplifiers and delay cells; classifier, with and without wiring |
| `floorplan.py`, `shot.py` | floorplan, pictures |
| `*.gds`, `*.mag`, `*_lvs.txt` | layouts and comparison reports |

Magic counts the capacitance between metal 4 and metal 3 under a MIM capacitor twice (84 aF/um2 on top of the capacitor model); `pex.py` takes it out.

Earlier drawings are in `superseded/`; final ones are `cls15`, `fxcore12`, `rpeak_detector_v10`, `fe9_10`, `fe2_10`, `core15`.
