# Programming the ReRAM weights

Circuit and procedure that write the 811 formed cells of the classifier (`weights_v2`, 1 to 40 µS) of 1,477 in the two arrays. All results are **simulated** with the SKY130 device models and the PDK's ReRAM equations. Nothing was measured.

## Circuit (`ckt.py`, about 6,400 transistors)

The arrays see up to 2.8 V while programming, so everything here uses 5 V devices.

- **Row:** a native 5 V NFET (4 x 10/0.9) separates the row amplifier from the row line. It sits inside the amplifier's feedback loop, so its 110 to 243 ohm cost no accuracy. Bus switches connect the row to the pads RS (selected) or RU (others).
- **Column:** bus switch to the pad CS or to ground; the gate line gets VWL if the column is selected.
- **Selection:** two shift registers, 69 columns and 83 rows. Own supply pad VREG, 0 V in normal use.
- **Pads, tester only:** PROG, CK, D, VREG, VPP, VWL, RS, RU, CS. In normal use PROG = VREG = 0 V and VPP = VWL = 1.8 V, so the chip still runs from 1.8 V alone. The programming voltages come from the tester, not from the chip.

**Order when switching on:** PROG rises together with VPP. If VPP rises first, 2.2 V reach the row amplifiers. With the right order they never see more than 0.18 V.

## Procedure per cell (`prog.py`)

1. SET: 1 µs, row 2.8 V, gate 3.6 V. Read. If the cell has not switched on, repeat with 4.0 V on the gate.
2. RESET pulses of 1 µs, gate 3.3 V, column voltage rising from 0.7 V in steps of 20 mV. Read after each one at 0.15 V.
3. Stop within 3 % (at least 0.1 µS) of the target. After an overshoot, SET again and use half the step.

Table: all 811 cells. The spread between cells (5 % field strength), between pulses (filament speed, log-normal 0.5) and the read error (1 %) are **assumed**; the PDK gives none.

| Corner | Cells reached | Error, rms | Relative | Pulses, median / 99 % | Cells needing 4.0 V | Peak current SET / RESET | Energy, all cells |
|---|---|---|---|---|---|---|---|
| typical | 811 of 811 | 0.295 µS | 2.62 % | 74 / 193 | 21 | 492 / 338 µA | 9.8 µJ |
| slow | 811 of 811 | 0.286 µS | 2.52 % | 76 / 256 | 128 | 441 / 322 µA | 10.9 µJ |
| fast | 811 of 811 | 0.296 µS | 2.54 % | 73 / 194 | 5 | 544 / 334 µA | 9.7 µJ |
| typical, twice the field spread | **809 of 811** | 0.307 µS | 2.59 % | 71 / 256 | 139 | 492 / 415 µA | 10.7 µJ |

The first version used only 3.6 V. Five cells in the slow corner then never switched on. The error is small beside the 3.87 µS relaxation after programming that the training already assumes (from another process).

## Checks

| Check | Result | Script |
|---|---|---|
| Neighbours in a 3 x 2 array with the real switches (tt, ss, ff) | four cells not addressed: change 0.0000 % | `t_tile.py` |
| Shift register at 4.5 V and 1.8 V (tt, ss, ff) | correct | `t_sr.py` |
| Classifier with the programming circuit attached, against without, 12 DS1 beats | same decisions, currents within 0.10 µA, energy 0.03 to 0.08 nJ lower, answer after 2.56 µs in both | `cls_prog.py` |
| Idle power added | 0.06 nW typical, 0.26 nW fast corner at 45 °C | `t_idle.py` |

With gate lengths of 0.5 µm the idle power would have been 4.1 nW (48 nW in the fast corner). All drivers on a live supply are therefore 2 µm long.

## Trim bits (`t_trim.py`)

Codes for the bias trim are kept in pairs of ReRAM cells, one SET and one RESET per bit. A latch reads each pair once after power-up and then takes 0.06 to 0.24 pA. With random transistor mismatch 160 of 160 bits were read correctly (tt 40, ss 60, ff 60), within 36 ns, with at most 0.10 V on a cell. The bits are programmed with the same circuit as the weights.

## Not covered

- **Forming.** The PDK model has no forming step. Voltage and yield must be measured on test structures.
- Real spread, relaxation and endurance of SKY130 cells. The spread above is assumed.
- The model cannot go below 0.3 µS; unformed cells are taken as 0.1 µS.
- The circuit is not drawn as a layout. It is tested as a 3 x 2 tile, as single units and attached to the classifier, not as one netlist of 6,400 transistors.
