# Circuit and netlist inventory

> Section numbers without a file name refer to Deliverable A, the Master Engineering Reference. Path names such as `FX/` and `RES/` are explained in its first pages: `FX/` = `experiments/Complete_imp/feature_extractor/`, `RES/` = `FX/results/`, `CL/` = `classifier_v2/`, `LAY/` = `layout/`, `DET/` = `experiments/rpeak_detector_v9/`, `NET` = `FX/spice/ecg_system.spice`, `REF/` = `engineering_reference/`. All results are simulations.

The searchable tables with every device, node and size are in `C_netlist_inventory.xlsx`.

## 1. All subcircuits

Table: Subcircuits of the final netlist
| Subcircuit | Lines | Task | Uses | Transistors | Capacitors | MIM area µm² |
|---|---|---|--:|--:|--:|--:|
| `smt` | 3–10 | Schmitt trigger | 13 | 6 | 0 | 0 |
| `nor2` | 11–16 | NOR gate (detector team) | 6 | 4 | 0 | 0 |
| `nand2` | 17–22 | NAND gate | 11 | 4 | 0 | 0 |
| `inv` | 23–26 | Inverter | 19 | 2 | 0 | 0 |
| `fe9` | 27–98 | Lead 1 amplifier with follower and reset | 1 | 84 | 9 | 66,940 |
| `fe2` | 99–167 | Lead 2 amplifier | 1 | 81 | 9 | 61,966 |
| `ota5` | 169–174 | Five-transistor OTA | 0 | 4 | 0 | 0 |
| `ota5h` | 175–180 | same, amplitude path | 0 | 4 | 0 | 0 |
| `ota5m` | 181–186 | same, re-trigger comparison | 0 | 4 | 0 | 0 |
| `otaz` | 187–192 | same, auto-zeroed slope comparator | 0 | 4 | 0 | 0 |
| `otal` | 193–198 | same, slope sensor | 0 | 4 | 0 | 0 |
| `sinvz` | 199–203 | Current-starved inverter | 1 | 3 | 0 | 0 |
| `bias9` | 204–217 | Bias levels of the detector | 1 | 9 | 3 | 11,997 |
| `ota5c` | 218–223 | same, gate comparator | 0 | 4 | 0 | 0 |
| `ota5v` | 224–229 | same, threshold | 0 | 4 | 0 | 0 |
| `ota5g` | 230–235 | same, high-pass and inverter stages | 0 | 4 | 0 | 0 |
| `sinv` | 236–240 | Current-starved inverter | 6 | 3 | 0 | 0 |
| `tgate` | 241–244 | Transmission gate | 4 | 2 | 0 | 0 |
| `ota5g_1` | 245–258 | v10 amplifier with low-threshold loads: high-pass | 1 | 12 | 0 | 0 |
| `ota5g_2` | 259–270 | v10 amplifier with low-threshold loads: rectifier, positive half | 1 | 10 | 0 | 0 |
| `ota5g_3` | 271–282 | v10 amplifier with low-threshold loads: rectifier, inverting half | 1 | 10 | 0 | 0 |
| `ota5g_4` | 283–294 | v10 amplifier with low-threshold loads: rectifier, load of the inverting half | 1 | 10 | 0 | 0 |
| `ota5_5` | 295–300 | v10 amplifier with low-threshold loads: peak detector | 1 | 4 | 0 | 0 |
| `ota5_6` | 301–316 | v10 amplifier with low-threshold loads: peak detector, follower | 1 | 14 | 0 | 0 |
| `ota5v_7` | 317–340 | v10 amplifier with low-threshold loads: threshold | 1 | 22 | 0 | 0 |
| `ota5v_8` | 341–364 | v10 amplifier with low-threshold loads: threshold | 1 | 22 | 0 | 0 |
| `ota5c_9` | 365–372 | v10 amplifier with low-threshold loads: gate comparator | 1 | 6 | 0 | 0 |
| `otal_10` | 373–378 | v10 amplifier with low-threshold loads: slope sensor | 1 | 4 | 0 | 0 |
| `otaz_11` | 379–384 | v10 amplifier with low-threshold loads: slope comparator | 1 | 4 | 0 | 0 |
| `ota5m_13` | 385–392 | v10 amplifier with low-threshold loads: re-trigger comparison | 1 | 6 | 0 | 0 |
| `ota5h_14` | 393–416 | v10 amplifier with low-threshold loads: amplitude path | 1 | 22 | 0 | 0 |
| `ota5h_15` | 417–430 | v10 amplifier with low-threshold loads: amplitude path | 1 | 12 | 0 | 0 |
| `ota5h_16` | 431–444 | v10 amplifier with low-threshold loads: amplitude path | 1 | 12 | 0 | 0 |
| `rpeak_detector_v10` | 445–574 | R-peak detector | 1 | 376 | 14 | 49,333 |
| `fi` | 576–579 | Inverter | 77 | 2 | 0 | 0 |
| `fnor` | 580–585 | NOR gate | 5 | 4 | 0 | 0 |
| `fnand` | 586–591 | NAND gate | 13 | 4 | 0 | 0 |
| `fsmt` | 592–599 | Schmitt trigger | 8 | 6 | 0 | 0 |
| `fsw` | 601–604 | CMOS switch | 39 | 2 | 0 | 0 |
| `fsws` | 605–608 | CMOS switch, low-threshold PFET | 40 | 2 | 0 | 0 |
| `fswb` | 610–613 | CMOS switch, larger | 1 | 2 | 0 | 0 |
| `fswl` | 615–618 | Low-threshold NFET switch | 11 | 2 | 0 | 0 |
| `ftsw` | 620–624 | Switch with dummies | 6 | 5 | 0 | 0 |
| `frs` | 626–628 | Reset switch of a top plate | 6 | 1 | 0 | 0 |
| `fdly` | 630–638 | Delay cell | 8 | 12 | 1 | 0 |
| `fdff` | 640–649 | D flip-flop | 10 | 16 | 0 | 0 |
| `fxcore` | 650–861 | Feature extractor | 1 | 542 | 42 | 124,205 |
| `halver` | 863–935 | 1.8 V to 0.88 V converter | 1 | 63 | 7 | 100,005 |
| `iref9` | 936–1032 | Current reference | 1 | 95 | 0 | 0 |
| `rram` | 1034–1036 | ReRAM equation (behavioural) | 1,477 | 0 | 0 | 0 |
| `rowdrv` | 1037–1047 | Row driver | 18 | 7 | 1 | 150 |
| `buf8` | 1048–1058 | Buffer for the 1 to 2 pF features | 4 | 7 | 1 | 100 |
| `buf16` | 1059–1069 | Buffer for the larger features | 4 | 7 | 1 | 100 |
| `neuron` | 1070–1080 | Neuron with ReLU | 64 | 6 | 1 | 50 |
| `rect` | 1081–1098 | Rectifier for F4 | 1 | 12 | 2 | 250 |
| `sink` | 1099–1108 | Output column amplifier | 5 | 7 | 1 | 200 |
| `vcmbuf` | 1109–1115 | Buffer for the column voltage | 1 | 5 | 0 | 0 |
| `biasgen` | 1116–1126 | Bias of the classifier | 1 | 7 | 1 | 500 |
| `wta` | 1127–1214 | Winner-take-all, one-hot output | 1 | 86 | 0 | 0 |
| `latch` | 1215–1228 | Output latch | 5 | 12 | 0 | 0 |
| `seq` | 1229–1273 | Sequencer | 1 | 34 | 4 | 3,551 |
| `cell` | 1274–1277 | 1T1R cell | 1,477 | 1 | 0 | 0 |
| `classifier` | 1278–3218 | Complete classifier | 1 | 2,297 | 104 | 16,350 |
| `ecg_system` | 3219–3232 | Top level | 0 | 3,550 | 188 | 430,797 |

## 2. Circuit cards

Every card gives location, pins, parts, equation and test. Drawings and explanations are in Deliverable A.

### fe9: Lead 1 amplifier with follower and reset

Table: `fe9`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 27–98 |
| Used by | ecg_system (1) |
| Pins | `inp inn ecg por rs vb vdd vss` |
| Contains | smt (3), inv (2), nor2 (1), nand2 (1) |
| Devices, all levels | 84 transistors, 9 MIM capacitors (66,940 µm²), 0 poly resistors, 0 ReRAM |
| Equation | $G=(C_{in}/C_f)/(1+(C_{in}/C_f+1+C_p/C_f)/A)$ |
| Tests | `FX/t_fe.py`, `FX/fitamp2.py`, `LAY/t_pex.py fe` |
| Explained in | 9.3 |

### fe2: Lead 2 amplifier

Table: `fe2`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 99–167 |
| Used by | ecg_system (1) |
| Pins | `inp inn out por rs vb vdd vss` |
| Contains | smt (3), inv (2), nor2 (1), nand2 (1) |
| Devices, all levels | 81 transistors, 9 MIM capacitors (61,966 µm²), 0 poly resistors, 0 ReRAM |
| Equation | same |
| Tests | `FX/fe2.py`, `LAY/t_pex.py fe2` |
| Explained in | 9.4 |

### bias9: Bias levels of the detector

Table: `bias9`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 204–217 |
| Used by | ecg_system (1) |
| Pins | `vb vref vg vdd vss` |
| Contains | devices only |
| Devices, all levels | 9 transistors, 3 MIM capacitors (11,997 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Diode string in weak inversion |
| Tests | Detector runs |
| Explained in | 11.1 |

### rpeak_detector_v10: R-peak detector

Table: `rpeak_detector_v10`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 445–574 |
| Used by | ecg_system (1) |
| Pins | `ecg fire refr win vref vg vb vdd vss h p n e e0 ph vth s gate sp arm w ew q rw cz d az clr` |
| Contains | ota5g_1 (1), ota5g_2 (1), ota5g_3 (1), ota5g_4 (1), ota5_5 (1), ota5_6 (1), ota5v_7 (1), ota5v_8 (1), ota5c_9 (1), sinv (6), smt (7), inv (15), otal_10 (1), otaz_11 (1), sinvz (1), nand2 (9), nor2 (4), tgate (4), ota5h_14 (1), ota5h_15 (1), ota5h_16 (1), ota5m_13 (1) |
| Devices, all levels | 376 transistors, 14 MIM capacitors (49,333 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Gate $e>v_{th}$, then change of slope sign |
| Tests | `DET/16_all_records.py` (v9 behaviour), `DET10/`, `FX/t_trig.py`, `FX/t_ripple.py` |
| Explained in | 11 |

### fdly: Delay cell

Table: `fdly`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 630–638 |
| Used by | fxcore (8) |
| Pins | `st q vb pv vdd` |
| Contains | fi (1), fsmt (1) |
| Devices, all levels | 12 transistors, 1 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | $t=C v_b/I$ |
| Tests | `FX/t_fx.py`, `LAY/t_pex.py dly` |
| Explained in | 9.9 |

### fdff: D flip-flop

Table: `fdff`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 640–649 |
| Used by | fxcore (10) |
| Pins | `d q qb c cb vdd` |
| Contains | fsws (4), fi (4) |
| Devices, all levels | 16 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Two latches, rising edge |
| Tests | `FX/t_ring.py`, `FX/t_race.py` |
| Explained in | 9.10 |

### fsw: CMOS switch

Table: `fsw`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 601–604 |
| Used by | ftsw (2), fxcore (27) |
| Pins | `a y s sb vdd` |
| Contains | devices only |
| Devices, all levels | 2 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Resistance of a CMOS switch |
| Tests | `FX/t_leak.py` |
| Explained in | 9.8 |

### fsws: CMOS switch, low-threshold PFET

Table: `fsws`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 605–608 |
| Used by | fdff (4) |
| Pins | `a y s sb vdd` |
| Contains | devices only |
| Devices, all levels | 2 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | As `fsw`; low-threshold PFET 0.42/1 µm, so that the switch still conducts at 830 mV |
| Tests | `FX/t_sw.py`, corner windows |
| Explained in | 9, 11.5 |

### fswl: Low-threshold NFET switch

Table: `fswl`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 615–618 |
| Used by | fxcore (11) |
| Pins | `a y s sb vdd` |
| Contains | devices only |
| Devices, all levels | 2 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Low-threshold NFET |
| Tests | `FX/t_lvt.py` |
| Explained in | 9.10 |

### ftsw: Switch with dummies

Table: `ftsw`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 620–624 |
| Used by | fxcore (6) |
| Pins | `a y s sb vcm vdd` |
| Contains | fsw (2) |
| Devices, all levels | 5 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Switch with charge compensation |
| Tests | `FX/t_fx.py` |
| Explained in | 9.6 |

### fxcore: Feature extractor

Table: `fxcore`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 650–861 |
| Used by | ecg_system (1) |
| Pins | `ecg0 ecg1 trig go f0 f1 f2 f3 f4 f5 f6 f7 vcm vb vdd en` |
| Contains | fnor (5), fi (29), fdly (8), fnand (13), ftsw (6), frs (6), fswb (1), fsw (27), fdff (10), fswl (11) |
| Devices, all levels | 542 transistors, 42 MIM capacitors (124,205 µm²), 0 poly resistors, 0 ReRAM |
| Equation | $\Delta v=(v_{new}-v_{old})C/(C+C_{par})$ |
| Tests | `FX/t_fx.py`, `FX/cmp_mc.py`, `FX/e2e.py`, `FX/cmp_sys.py` |
| Explained in | 9.5–9.10 |

### halver: 1.8 V to 0.88 V converter

Table: `halver`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 863–935 |
| Used by | ecg_system (1) |
| Pins | `vin out vb vc` |
| Contains | devices only |
| Devices, all levels | 63 transistors, 7 MIM capacitors (100,005 µm²), 0 poly resistors, 0 ReRAM |
| Equation | $V_{out}\approx V_{in}/2-I/(4 C f)$ |
| Tests | `FX/t_conv.py`, `FX/t_div.py`, `FX/full.py` |
| Explained in | 9.11 |

### iref9: Current reference

Table: `iref9`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 936–1032 |
| Used by | ecg_system (1) |
| Pins | `out su b0 b1 b2 b3 vdd vss` |
| Contains | devices only |
| Devices, all levels | 95 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Oguey reference, no resistor |
| Tests | `FX/t_refcode.py`, `FX/t_code2.py`, `FX/t_refset.py` |
| Explained in | 9.11 |

### rram: ReRAM equation (behavioural)

Table: `rram`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1034–1036 |
| Used by | cell (1) |
| Pins | `te be` |
| Contains | devices only |
| Devices, all levels | 0 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 1 ReRAM |
| Equation | $I=I_0\sinh(V/0.43)$ |
| Tests | `CL/t_reram.py`, `CL/t_prog.py` |
| Explained in | 13.2 |

### cell: 1T1R cell

Table: `cell`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1274–1277 |
| Used by | classifier (1477) |
| Pins | `row col g` |
| Contains | rram (1) |
| Devices, all levels | 1 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 1 ReRAM |
| Equation | $G=G_0/(1+G_0R_{on})$ |
| Tests | `CL/t_reram.py` |
| Explained in | 13.2 |

### rowdrv: Row driver

Table: `rowdrv`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1037–1047 |
| Used by | classifier (18) |
| Pins | `inp inn out pb vdd` |
| Contains | devices only |
| Devices, all levels | 7 transistors, 1 MIM capacitors (150 µm²), 1 poly resistors, 0 ReRAM |
| Equation | $v_{row}=V_{CM}\pm k(f-c)$ |
| Tests | `CL/t_amp.py`, `CL/t_full.py` |
| Explained in | 16.1 |

### buf8: Buffer for the 1 to 2 pF features

Table: `buf8`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1048–1058 |
| Used by | classifier (4) |
| Pins | `inp inn out pb vdd` |
| Contains | devices only |
| Devices, all levels | 7 transistors, 1 MIM capacitors (100 µm²), 1 poly resistors, 0 ReRAM |
| Equation | Unity gain, gate input only |
| Tests | `FX/t_if.py`, `FX/t_kick.py` |
| Explained in | 16.1 |

### buf16: Buffer for the larger features

Table: `buf16`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1059–1069 |
| Used by | classifier (4) |
| Pins | `inp inn out pb vdd` |
| Contains | devices only |
| Devices, all levels | 7 transistors, 1 MIM capacitors (100 µm²), 1 poly resistors, 0 ReRAM |
| Equation | same |
| Tests | same |
| Explained in | 16.1 |

### rect: Rectifier for F4

Table: `rect`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1081–1098 |
| Used by | classifier (1) |
| Pins | `col vcm out pb vdd` |
| Contains | devices only |
| Devices, all levels | 12 transistors, 2 MIM capacitors (250 µm²), 2 poly resistors, 0 ReRAM |
| Equation | $\max$ of the feature and its reference |
| Tests | `CL/t_rect.py` |
| Explained in | 16.1 |

### neuron: Neuron with ReLU

Table: `neuron`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1070–1080 |
| Used by | classifier (64) |
| Pins | `col vcm out pb vdd` |
| Contains | devices only |
| Devices, all levels | 6 transistors, 1 MIM capacitors (50 µm²), 2 poly resistors, 0 ReRAM |
| Equation | $h=\min(0.75,R_f\max(0,I))$ |
| Tests | `CL/t_amp.py`, `CL/t_full.py` |
| Explained in | 16.2 |

### sink: Output column amplifier

Table: `sink`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1099–1108 |
| Used by | classifier (5) |
| Pins | `col vcm out pb vdd` |
| Contains | devices only |
| Devices, all levels | 7 transistors, 1 MIM capacitors (200 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Column held at $V_{CM}$, copy 2:1 |
| Tests | `CL/t_sink.py`, `CL/t_blocks.py` |
| Explained in | 16.3 |

### vcmbuf: Buffer for the column voltage

Table: `vcmbuf`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1109–1115 |
| Used by | classifier (1) |
| Pins | `ref out pb vdd` |
| Contains | devices only |
| Devices, all levels | 5 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Unity gain |
| Tests | `CL/t_full.py` |
| Explained in | 16.4 |

### biasgen: Bias of the classifier

Table: `biasgen`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1116–1126 |
| Used by | classifier (1) |
| Pins | `pb nb vdd` |
| Contains | devices only |
| Devices, all levels | 7 transistors, 1 MIM capacitors (500 µm²), 1 poly resistors, 0 ReRAM |
| Equation | Constant transconductance |
| Tests | `CL/t_blocks.py` |
| Explained in | 16.4 |

### wta: Winner-take-all, one-hot output

Table: `wta`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1127–1214 |
| Used by | classifier (1) |
| Pins | `i0 i1 i2 i3 i4 o0 o1 o2 o3 o4 pb nb vdd` |
| Contains | devices only |
| Devices, all levels | 86 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Largest of five currents |
| Tests | `CL/t_wta.py`, `LAY/t_cls.py` |
| Explained in | 16.3 |

### latch: Output latch

Table: `latch`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1215–1228 |
| Used by | classifier (5) |
| Pins | `d stb q vdda` |
| Contains | devices only |
| Devices, all levels | 12 transistors, 0 MIM capacitors (0 µm²), 0 poly resistors, 0 ReRAM |
| Equation | Stores while strobe is low |
| Tests | `CL/t_latch.py` |
| Explained in | 16.5 |

### seq: Sequencer

Table: `seq`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1229–1273 |
| Used by | classifier (1) |
| Pins | `go en stb vdd09 vdda` |
| Contains | devices only |
| Devices, all levels | 34 transistors, 4 MIM capacitors (3,551 µm²), 5 poly resistors, 0 ReRAM |
| Equation | $t=2RC$ delay, then strobe |
| Tests | `CL/t_seq.py`, `CL/t_sys.py` |
| Explained in | 16.5 |

### classifier: Complete classifier

Table: `classifier`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 1278–3218 |
| Used by | ecg_system (1) |
| Pins | `f0 f1 f2 f3 f4 f5 f6 f7 vref go en y0 y1 y2 y3 y4 vdd09 vdda` |
| Contains | seq (1), biasgen (1), vcmbuf (1), buf16 (4), rowdrv (18), buf8 (4), rect (1), cell (1477), neuron (64), sink (5), wta (1), latch (5) |
| Devices, all levels | 2,297 transistors, 104 MIM capacitors (16,350 µm²), 346 poly resistors, 1,477 ReRAM |
| Equation | All of the above |
| Tests | `FX/clsfast.py`, `FX/est.py` |
| Explained in | 15, 16 |

### ecg_system: Top level

Table: `ecg_system`
| Item | Value |
|---|---|
| Netlist | `NET`, lines 3219–3232 |
| Used by | top level |
| Pins | `in1p in1n in2p in2n y0 y1 y2 y3 y4 vdda` |
| Contains | halver (1), iref9 (1), fe9 (1), fe2 (1), bias9 (1), rpeak_detector_v10 (1), fxcore (1), classifier (1) |
| Devices, all levels | 3,550 transistors, 188 MIM capacitors (430,797 µm²), 346 poly resistors, 1,477 ReRAM |
| Equation | Complete chain |
| Tests | `FX/mono.py`, `FX/anamono.py` |
| Explained in | 18, 22.5 |

## 3. Transistor sizes

Table: Transistor sizes in `smt` (schmitt trigger)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 2 | 0.5 | 1 | XMp1, XMp2 |
| pfet_01v8 | 1 | 0.5 | 1 | XMp3 |
| nfet_01v8 | 0.5 | 0.5 | 1 | XMn1, XMn2, XMn3 |

Table: Transistor sizes in `nor2` (NOR gate (detector team))
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 4 | 0.5 | 1 | XMp1, XMp2 |
| nfet_01v8 | 0.5 | 0.5 | 1 | XMn1, XMn2 |

Table: Transistor sizes in `nand2` (NAND gate)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 2 | 0.5 | 1 | XMp1, XMp2 |
| nfet_01v8 | 1 | 0.5 | 1 | XMn1, XMn2 |

Table: Transistor sizes in `inv` (inverter)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 2 | 0.5 | 1 | XMp |
| nfet_01v8 | 0.5 | 0.5 | 1 | XMn |

Table: Transistor sizes in `fe9` (lead 1 amplifier with follower and reset)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 20 | 1 | XP1, XLt, XLu, XHt, XGt |
| pfet_01v8 | 0.42 | 20 | 1 | XP2, XP3 |
| nfet_01v8 | 0.42 | 99 | 1 | XVr, XVs |
| pfet_01v8 | 0.42 | 10 | 1 | XRpa, XRpb, XRna, XRnb |
| pfet_01v8 | 0.42 | 60 | 1 | XPt |
| nfet_01v8 | 4 | 6 | 2 | XLa, XLb |
| pfet_01v8_lvt | 0.42 | 90 | 1 | XLca, XLcb, XLcc, XLda, XLdb, XLdc, XHca, XHcb, XHcc, XHda, XHdb, XHdc, XGca, XGcb … (18 in total) |
| nfet_01v8 | 1 | 4 | 1 | XHa, XGa |
| nfet_01v8 | 5.33333 | 4 | 3 | XHb, XGb |
| nfet_01v8 | 0.42 | 0.5 | 1 | XSp, XSn |
| nfet_01v8 | 1 | 0.5 | 1 | XSo, XSk |
| nfet_01v8 | 6.66667 | 10 | 9 | XM1, XM2 |
| pfet_01v8_lvt | 5 | 30 | 5 | XM3aa, XM3ab, XM3ac, XM4aa, XM4ab, XM4ac |
| nfet_01v8 | 5.6 | 4 | 4 | XMt |
| nfet_01v8 | 6.66667 | 0.5 | 15 | XMF, XMG |
| nfet_01v8 | 6.72 | 4 | 1 | XMFt |

Table: Transistor sizes in `fe2` (lead 2 amplifier)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 20 | 1 | XP1, XLt, XLu, XHt, XGt |
| pfet_01v8 | 0.42 | 20 | 1 | XP2, XP3 |
| nfet_01v8 | 0.42 | 99 | 1 | XVr, XVs |
| pfet_01v8 | 0.42 | 10 | 1 | XRpa, XRpb, XRna, XRnb |
| pfet_01v8 | 0.42 | 60 | 1 | XPt |
| nfet_01v8 | 4 | 6 | 2 | XLa, XLb |
| pfet_01v8_lvt | 0.42 | 90 | 1 | XLca, XLcb, XLcc, XLda, XLdb, XLdc, XHca, XHcb, XHcc, XHda, XHdb, XHdc, XGca, XGcb … (18 in total) |
| nfet_01v8 | 1 | 4 | 1 | XHa, XGa |
| nfet_01v8 | 5.33333 | 4 | 3 | XHb, XGb |
| nfet_01v8 | 0.42 | 0.5 | 1 | XSp, XSn |
| nfet_01v8 | 1 | 0.5 | 1 | XSo, XSk |
| nfet_01v8 | 6.66667 | 10 | 9 | XM1, XM2 |
| pfet_01v8_lvt | 5 | 30 | 5 | XM3aa, XM3ab, XM3ac, XM4aa, XM4ab, XM4ac |
| nfet_01v8 | 7 | 4 | 2 | XMt |

Table: Transistor sizes in `ota5` (five-transistor ota)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6 | 12 | 2 | XM1, XM2 |
| pfet_01v8 | 6 | 6 | 4 | XM3, XM4 |

Table: Transistor sizes in `ota5h` (same, amplitude path)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 20 | 1 | XM1, XM2 |
| pfet_01v8 | 6.66667 | 4 | 3 | XM3, XM4 |

Table: Transistor sizes in `ota5m` (same, re-trigger comparison)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5.33333 | 12 | 3 | XM1 |
| nfet_01v8 | 5 | 12 | 2 | XM2 |
| pfet_01v8 | 6 | 6 | 4 | XM3, XM4 |

Table: Transistor sizes in `otaz` (same, auto-zeroed slope comparator)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 4 | 4 | 1 | XM1, XM2 |
| pfet_01v8 | 6.66667 | 4 | 3 | XM3, XM4 |

Table: Transistor sizes in `otal` (same, slope sensor)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 4 | 6 | 2 | XM1, XM2 |
| pfet_01v8 | 6 | 1.5 | 4 | XM3, XM4 |

Table: Transistor sizes in `sinvz` (current-starved inverter)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 4 | 0.5 | 1 | XMp |
| nfet_01v8 | 1 | 0.5 | 1 | XMn |
| nfet_01v8 | 2 | 4 | 1 | XMt |

Table: Transistor sizes in `bias9` (bias levels of the detector)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 20 | 1 | XT1 |
| pfet_01v8 | 0.42 | 20 | 1 | XP1, XP2 |
| nfet_01v8 | 4 | 2 | 1 | XR |
| nfet_01v8 | 0.42 | 99.9 | 1 | XV1, XV2, XV3, XV4, XV5 |

Table: Transistor sizes in `ota5c` (same, gate comparator)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6.8 | 8.5 | 5 | XM1, XM2 |
| pfet_01v8 | 6.8 | 8.5 | 5 | XM3, XM4 |

Table: Transistor sizes in `ota5v` (same, threshold)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6 | 24 | 4 | XM1, XM2 |
| pfet_01v8 | 6.85714 | 12 | 7 | XM3, XM4 |

Table: Transistor sizes in `ota5g` (same, high-pass and inverter stages)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 40 | 2 | XM1, XM2 |
| pfet_01v8 | 6.66667 | 8 | 6 | XM3, XM4 |

Table: Transistor sizes in `sinv` (current-starved inverter)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 1 | 2 | 1 | XMp |
| nfet_01v8 | 1 | 0.5 | 1 | XMn |
| nfet_01v8 | 4 | 2 | 1 | XMt |

Table: Transistor sizes in `tgate` (transmission gate)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 1 | 0.5 | 1 | XMn |
| pfet_01v8 | 2 | 0.5 | 1 | XMp |

Table: Transistor sizes in `ota5g_1` (v10 amplifier with low-threshold loads: high-pass)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 40 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 0.7 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM4a, XM4b, XM4c, XM4d, XM4e |

Table: Transistor sizes in `ota5g_2` (v10 amplifier with low-threshold loads: rectifier, positive half)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 40 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 1.2 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM4a, XM4b, XM4c, XM4d |

Table: Transistor sizes in `ota5g_3` (v10 amplifier with low-threshold loads: rectifier, inverting half)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 40 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 1.2 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM4a, XM4b, XM4c, XM4d |

Table: Transistor sizes in `ota5g_4` (v10 amplifier with low-threshold loads: rectifier, load of the inverting half)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 40 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 1.2 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM4a, XM4b, XM4c, XM4d |

Table: Transistor sizes in `ota5_5` (v10 amplifier with low-threshold loads: peak detector)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6 | 12 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 3 | 90 | 1 | XM3a, XM4a |

Table: Transistor sizes in `ota5_6` (v10 amplifier with low-threshold loads: peak detector, follower)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6 | 12 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 0.42 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM3f, XM4a, XM4b, XM4c, XM4d, XM4e, XM4f |

Table: Transistor sizes in `ota5v_7` (v10 amplifier with low-threshold loads: threshold)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6 | 24 | 4 | XM1, XM2 |
| pfet_01v8_lvt | 1 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM3f, XM3g, XM3h, XM3i, XM3j, XM4a, XM4b, XM4c, XM4d … (20 in total) |

Table: Transistor sizes in `ota5v_8` (v10 amplifier with low-threshold loads: threshold)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6 | 24 | 4 | XM1, XM2 |
| pfet_01v8_lvt | 1 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM3f, XM3g, XM3h, XM3i, XM3j, XM4a, XM4b, XM4c, XM4d … (20 in total) |

Table: Transistor sizes in `ota5c_9` (v10 amplifier with low-threshold loads: gate comparator)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 6.8 | 8.5 | 5 | XM1, XM2 |
| pfet_01v8_lvt | 4 | 80 | 1 | XM3a, XM3b, XM4a, XM4b |

Table: Transistor sizes in `otal_10` (v10 amplifier with low-threshold loads: slope sensor)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 4 | 6 | 2 | XM1, XM2 |
| pfet_01v8_lvt | 2 | 30 | 1 | XM3a, XM4a |

Table: Transistor sizes in `otaz_11` (v10 amplifier with low-threshold loads: slope comparator)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 4 | 4 | 1 | XM1, XM2 |
| pfet_01v8_lvt | 2 | 40 | 1 | XM3a, XM4a |

Table: Transistor sizes in `ota5m_13` (v10 amplifier with low-threshold loads: re-trigger comparison)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5.33333 | 12 | 3 | XM1 |
| nfet_01v8 | 5 | 12 | 2 | XM2 |
| pfet_01v8_lvt | 1 | 90 | 1 | XM3a, XM3b, XM4a, XM4b |

Table: Transistor sizes in `ota5h_14` (v10 amplifier with low-threshold loads: amplitude path)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 20 | 1 | XM1, XM2 |
| pfet_01v8_lvt | 0.42 | 90 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM3f, XM3g, XM3h, XM3i, XM3j, XM4a, XM4b, XM4c, XM4d … (20 in total) |

Table: Transistor sizes in `ota5h_15` (v10 amplifier with low-threshold loads: amplitude path)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 20 | 1 | XM1, XM2 |
| pfet_01v8_lvt | 0.42 | 60 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM4a, XM4b, XM4c, XM4d, XM4e |

Table: Transistor sizes in `ota5h_16` (v10 amplifier with low-threshold loads: amplitude path)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 5 | 20 | 1 | XM1, XM2 |
| pfet_01v8_lvt | 0.42 | 60 | 1 | XM3a, XM3b, XM3c, XM3d, XM3e, XM4a, XM4b, XM4c, XM4d, XM4e |

Table: Transistor sizes in `rpeak_detector_v10` (R-peak detector)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 25.5 | 1 | XT1 |
| nfet_01v8 | 0.42 | 10 | 1 | XT2, XT3, XT4, XT18, XT19 |
| nfet_01v8 | 6 | 12 | 4 | XM5a, XM5b, XM6a, XM6b |
| nfet_01v8 | 0.42 | 5 | 1 | XT5, XT6, XT7, XT20 |
| nfet_01v8 | 6 | 12 | 13 | XM7a |
| nfet_01v8 | 4 | 10 | 1 | XT8 |
| nfet_01v8 | 2 | 1 | 1 | XMd |
| nfet_01v8 | 0.42 | 55.7 | 1 | XT9, XT9b, XT9c |
| nfet_01v8 | 0.42 | 0.5 | 1 | XSc, XS4a, XS4b, XS8, XS9 |
| nfet_01v8 | 0.42 | 60.1 | 1 | XT10 |
| nfet_01v8 | 0.42 | 48.1 | 1 | XT11 |
| nfet_01v8 | 1 | 0.5 | 1 | XS1, XSt, XS6 |
| nfet_01v8 | 5 | 2 | 1 | XT12 |
| nfet_01v8 | 3 | 2 | 1 | XT13 |
| nfet_01v8 | 5.3 | 2 | 1 | XMr |
| nfet_01v8 | 5 | 1 | 2 | XMc1 |
| nfet_01v8 | 2 | 0.5 | 1 | XS2, XS3 |
| nfet_01v8 | 2 | 2 | 1 | XT14 |
| pfet_01v8 | 2 | 0.5 | 1 | XPt, XPw |
| nfet_01v8 | 0.42 | 28.9 | 1 | XTt |
| pfet_01v8 | 4 | 0.5 | 1 | XPc |
| nfet_01v8 | 0.42 | 26.8 | 1 | XT15 |
| nfet_01v8 | 0.42 | 22 | 1 | XT22 |
| nfet_01v8 | 0.42 | 88 | 1 | XT17, XT17b, XT17c, XT17d |
| nfet_01v8 | 0.42 | 80 | 1 | XT23 |
| nfet_01v8 | 6 | 12 | 2 | XM8a, XM8b |
| nfet_01v8 | 3 | 0.5 | 1 | XS5 |
| nfet_01v8 | 1 | 4 | 1 | XT21 |
| pfet_01v8 | 1 | 0.5 | 1 | XS7 |

Table: Transistor sizes in `fi` (inverter)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 1 | 0.5 | 1 | Xp |
| nfet_01v8 | 0.42 | 0.5 | 1 | Xn |

Table: Transistor sizes in `fnor` (NOR gate)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 2 | 0.5 | 1 | Xp, Xq |
| nfet_01v8 | 0.42 | 0.5 | 1 | Xn, Xo |

Table: Transistor sizes in `fnand` (NAND gate)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 1 | 0.5 | 1 | Xp, Xq |
| nfet_01v8 | 0.84 | 0.5 | 1 | Xn, Xo |

Table: Transistor sizes in `fsmt` (schmitt trigger)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 2 | 0.5 | 1 | X1, X2 |
| pfet_01v8 | 1 | 0.5 | 1 | X3 |
| nfet_01v8 | 0.5 | 0.5 | 1 | X4, X5, X6 |

Table: Transistor sizes in `fsw` (CMOS switch)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 0.5 | 1 | Xn |
| pfet_01v8_lvt | 0.42 | 1 | 1 | Xp |

Table: Transistor sizes in `fsws` (CMOS switch, low-threshold PFET)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 0.5 | 1 | Xn |
| pfet_01v8 | 0.42 | 0.5 | 1 | Xp |

Table: Transistor sizes in `fswb` (CMOS switch, larger)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 4 | 0.5 | 1 | Xn |
| pfet_01v8 | 4 | 0.5 | 1 | Xp |

Table: Transistor sizes in `fswl` (low-threshold nfet switch)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8_lvt | 4 | 0.5 | 1 | Xn |
| pfet_01v8 | 4 | 0.5 | 1 | Xp |

Table: Transistor sizes in `ftsw` (switch with dummies)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 0.5 | 1 | Xc |

Table: Transistor sizes in `frs` (reset switch of a top plate)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 0.5 | 1 | Xn |

Table: Transistor sizes in `fdly` (delay cell)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 0.5 | 1 | Xr |
| pfet_01v8 | 0.42 | 40 | 2 | Xs |
| nfet_01v8 | 0.42 | 20 | 1 | Xk |
| pfet_01v8 | 0.42 | 20 | 1 | Xl |

Table: Transistor sizes in `fxcore` (feature extractor)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 80 | 16 | Xb1 |
| pfet_01v8 | 0.42 | 80 | 15 | Xb2 |
| pfet_01v8 | 0.42 | 20 | 1 | Xb3, Xrz |
| nfet_01v8 | 0.42 | 99 | 1 | Xbv0, Xbv1, Xbv2, Xbv3, Xbv4 |
| nfet_01v8 | 6.25 | 0.5 | 8 | Xbr, Xf0, Xf1 |
| nfet_01v8 | 1.7 | 4 | 1 | Xbs, Xg0, Xg1 |
| nfet_01v8 | 5 | 20 | 1 | Xha0, Xhb0, Xha1, Xhb1 |
| pfet_01v8 | 5 | 4 | 4 | Xhc0, Xhd0, Xhc1, Xhd1 |
| nfet_01v8 | 0.42 | 65 | 1 | Xhe0, Xhf0, Xhg0, Xhe1, Xhf1, Xhg1 |
| pfet_01v8 | 0.42 | 60 | 1 | Xt1 |
| nfet_01v8 | 0.42 | 4 | 1 | Xt2 |
| nfet_01v8 | 0.42 | 0.5 | 1 | Xen0, Xen1, Xrz0, Xrz1, Xrz2, Xrz3, Xrz4, Xrz5, Xrz6, Xrz7, Xrz8 |

Table: Transistor sizes in `halver` (1.8 v to 0.88 v converter)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8_hvt | 0.42 | 0.5 | 1 | XP1, XP2, XP3, XP4, XP5, XP6, XP8, XPa1, XPd1, XPa2, XPd2 |
| nfet_01v8 | 0.42 | 0.5 | 1 | XN1, XN2, XN3, XN4, XN5, XN6, XN8, XNu1, XNw1, XNu2, XNw2, XNa1, XNd1, XNa2 … (15 in total) |
| nfet_01v8 | 0.42 | 40 | 1 | XT10, XT20, XT30 |
| nfet_01v8 | 0.84 | 40 | 1 | XT40 |
| nfet_01v8 | 2 | 4 | 1 | XT50 |
| nfet_01v8 | 5 | 4 | 1 | XT60, XT61, XT62, XT63 |
| pfet_01v8_hvt | 0.42 | 8 | 1 | XP7 |
| nfet_01v8 | 0.42 | 8 | 1 | XN7 |
| pfet_01v8_hvt | 0.84 | 0.5 | 1 | XPu1, XPw1, XPu2, XPw2 |
| pfet_01v8_hvt | 1 | 0.5 | 1 | XPb1, XPc1, XPb2, XPc2 |
| nfet_01v8 | 0.5 | 0.5 | 1 | XNb1, XNc1, XNb2, XNc2 |
| pfet_01v8_hvt | 1 | 0.35 | 1 | XS1 |
| nfet_01v8 | 1 | 0.5 | 1 | XS2, XS3, XS4 |
| pfet_01v8 | 0.42 | 4 | 4 | XK0, XK1, XK2, XK3, XK4 |
| nfet_05v0_nvt | 1 | 8 | 1 | XK90, XK91, XK92, XK93 |
| nfet_01v8 | 0.42 | 20 | 4 | XK10 |

Table: Transistor sizes in `iref9` (current reference)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 6 | 20 | 1 | XP1_0, XP1_1, XP1_2, XP1_3, XP2_0, XP2_1, XP2_2, XP2_3, XP3_0, XP3_1, XP3_2, XP3_3 |
| pfet_01v8 | 0.84 | 20 | 1 | XPb_0, XPt1_0 |
| pfet_01v8 | 0.42 | 20 | 1 | XPt0_0 |
| pfet_01v8 | 1 | 0.5 | 1 | XSt0_0, XSt1_0, XSt2_0, XSt3_0 |
| pfet_01v8 | 1.68 | 20 | 1 | XPt2_0 |
| pfet_01v8 | 3.36 | 20 | 1 | XPt3_0 |
| nfet_01v8 | 4 | 20 | 1 | XN1_0, XN1_1, XN20_0, XN20_1, XN21_0, XN21_1, XN22_0, XN22_1, XN23_0, XN23_1, XN24_0, XN24_1, XN25_0, XN25_1 … (18 in total) |
| nfet_01v8 | 0.42 | 99 | 1 | XR0_0, XR1_0, XR2_0, XR3_0, XR4_0, XR5_0, XR6_0, XR7_0, XR8_0, XR9_0, XR10_0, XR11_0, XR12_0, XR13_0 … (53 in total) |
| pfet_01v8 | 0.42 | 50 | 1 | XPS_0 |
| nfet_01v8 | 0.42 | 8 | 1 | XSU_0, XSV_0 |

Table: Transistor sizes in `rowdrv` (row driver)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 8 | 1 | 1 | XTl |
| pfet_01v8 | 50 | 1 | 2 | XA, XB |
| nfet_01v8 | 4.0 | 8 | 1 | XLA, XLB |
| pfet_01v8 | 12 | 0.5 | 1 | XP |
| nfet_01v8 | 8 | 0.5 | 1 | XN |

Table: Transistor sizes in `buf8` (buffer for the 1 to 2 pf features)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 6 | 1 | 1 | XTl |
| pfet_01v8 | 8 | 1 | 1 | XA, XB |
| nfet_01v8 | 3.0 | 8 | 1 | XLA, XLB |
| pfet_01v8 | 12 | 0.5 | 1 | XP |
| nfet_01v8 | 2.5 | 0.5 | 1 | XN |

Table: Transistor sizes in `buf16` (buffer for the larger features)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 6 | 1 | 1 | XTl |
| pfet_01v8 | 16 | 1 | 1 | XA, XB |
| nfet_01v8 | 3.0 | 8 | 1 | XLA, XLB |
| pfet_01v8 | 12 | 0.5 | 1 | XP |
| nfet_01v8 | 2.5 | 0.5 | 1 | XN |

Table: Transistor sizes in `neuron` (neuron with relu)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 4 | 1 | 1 | XTl |
| pfet_01v8 | 32 | 1 | 1 | XA, XB |
| nfet_01v8 | 2.0 | 8 | 1 | XLA, XLB |
| pfet_01v8 | 10 | 0.5 | 1 | XP |

Table: Transistor sizes in `rect` (rectifier for f4)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 4 | 1 | 1 | XTl, XTm |
| pfet_01v8 | 32 | 1 | 1 | XA, XB, XA2 |
| nfet_01v8 | 2.0 | 8 | 1 | XLA, XLB |
| pfet_01v8 | 10 | 0.5 | 1 | XP |
| pfet_01v8 | 21 | 1 | 1 | XB2 |
| nfet_01v8 | 2 | 8 | 1 | XLA2, XLB2 |
| nfet_01v8 | 4 | 0.5 | 1 | XN |

Table: Transistor sizes in `sink` (output column amplifier)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 8 | 1 | 1 | XTl |
| pfet_01v8 | 50 | 1 | 4 | XA, XB |
| nfet_01v8 | 8 | 8 | 1 | XLA, XLB |
| nfet_01v8 | 10 | 1 | 4 | X1, X2 |

Table: Transistor sizes in `vcmbuf` (buffer for the column voltage)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 16 | 1 | 1 | XTl |
| pfet_01v8 | 50 | 1 | 1 | XA, XB |
| nfet_01v8 | 16 | 8 | 1 | XLA, XLB |

Table: Transistor sizes in `biasgen` (bias of the classifier)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 16 | 2 | 1 | XN1 |
| nfet_01v8 | 64 | 2 | 1 | XN2 |
| pfet_01v8 | 8 | 1 | 1 | XP1, XP2 |
| pfet_01v8 | 0.42 | 8 | 1 | XU1 |
| nfet_01v8 | 8 | 0.5 | 1 | XU2 |
| nfet_01v8 | 2 | 2 | 1 | XU3 |

Table: Transistor sizes in `wta` (winner-take-all, one-hot output)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 40 | 1 | 1 | XD0, XD1, XD2, XD3, XD4 |
| pfet_01v8 | 20 | 1 | 1 | XE0, XE1, XE2, XE3, XE4 |
| nfet_01v8_lvt | 32 | 2 | 1 | XA0, XA1, XA2, XA3, XA4 |
| nfet_01v8_lvt | 4 | 0.5 | 1 | XB0, XB1, XB2, XB3, XB4 |
| pfet_01v8_lvt | 4 | 1 | 1 | XL0, XM0, XL1, XM1, XL2, XM2, XL3, XM3, XL4, XM4 |
| nfet_01v8 | 3.4 | 2 | 1 | XS0, XS1, XS2, XS3, XS4 |
| pfet_01v8 | 2 | 0.15 | 1 | XI0, XK0, XI1, XK1, XI2, XK2, XI3, XK3, XI4, XK4 |
| nfet_01v8 | 1 | 0.15 | 1 | XJ0, XH0, XJ1, XH1, XJ2, XH2, XJ3, XH3, XJ4, XH4 |
| pfet_01v8 | 4 | 0.15 | 1 | XX00, XX01, XX02, XX03, XX04, XX10, XX11, XX20, XX30, XX31, XX32, XX40, XX41, XX42 … (15 in total) |
| nfet_01v8 | 0.5 | 0.15 | 1 | XY00, XY01, XY02, XY03, XY04, XY10, XY11, XY20, XY30, XY31, XY32, XY40, XY41, XY42 … (15 in total) |
| nfet_01v8 | 8 | 2 | 1 | XT |

Table: Transistor sizes in `latch` (output latch)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8_hvt | 1 | 0.15 | 1 | X1, X7, X10 |
| nfet_01v8 | 0.5 | 0.5 | 1 | X2, X8 |
| nfet_01v8 | 2 | 0.5 | 1 | X3 |
| pfet_01v8_hvt | 2 | 0.15 | 1 | X4, X11 |
| pfet_01v8_hvt | 3 | 0.15 | 1 | X5 |
| nfet_01v8 | 0.42 | 1 | 1 | X6 |
| nfet_01v8 | 1 | 0.5 | 1 | X9, X12 |

Table: Transistor sizes in `seq` (sequencer)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8_hvt | 1 | 0.15 | 1 | XQ1, XP6, XP7, XP8, XP9, XA1, XA2, XPC, XPD |
| nfet_01v8 | 0.5 | 0.5 | 1 | XQ2, XN7, XN8, XN9, XNC, XND |
| nfet_01v8_lvt | 8 | 0.5 | 1 | XQ3, XQ4 |
| pfet_01v8_hvt | 0.42 | 1 | 1 | XQ5, XQ6 |
| pfet_01v8_hvt | 2 | 0.15 | 1 | XP2, XP3 |
| nfet_01v8 | 1 | 0.5 | 1 | XN2, XN3, XN6, XA3, XA4 |
| nfet_01v8 | 4 | 0.5 | 1 | XS, XN5 |
| pfet_01v8_hvt | 0.42 | 0.15 | 1 | XP4 |
| nfet_01v8 | 0.42 | 2 | 1 | XN4 |
| nfet_01v8 | 8 | 0.5 | 1 | XR |
| pfet_01v8_hvt | 8 | 0.15 | 1 | XP5 |
| pfet_01v8_hvt | 4 | 0.15 | 1 | XPB |
| nfet_01v8 | 2 | 0.5 | 1 | XNB |

Table: Transistor sizes in `classifier` (complete classifier)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8_hvt | 50 | 0.15 | 20 | XPG |
| pfet_01v8_hvt | 8 | 0.15 | 1 | XEP |
| nfet_01v8 | 0.42 | 3 | 1 | XEN |
| pfet_01v8 | 19.2 | 1 | 1 | Xdu0, Xdu3, Xdu4, Xdu7 |
| pfet_01v8 | 9.6 | 1 | 1 | Xdu1, Xdu2, Xdu5, Xdu6 |
| nfet_01v8 | 1 | 0.5 | 1 | Xsvr |
| pfet_01v8 | 1 | 0.5 | 1 | Xgxp |
| nfet_01v8 | 0.42 | 0.5 | 1 | Xgxn |
| pfet_01v8 | 60 | 1 | 1 | Xduv |

Table: Transistor sizes in `ecg_system` (top level)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 20 | 1 | Xd0, Xd1, Xd2 |

## 4. Capacitors

Table: MIM capacitors
| Block | Size µm | pF | Instances (nodes) |
|---|---|--:|---|
| `fe9` | 50 × 50 | 5.04 | XCr (vr vss) |
| `fe9` | 130 × 130 | 33.90 | XCp (ip inp); XCn (im inn) |
| `fe9` | 6 × 6 | 0.08 | XCf (im out); XCg (ip vr) |
| `fe9` | 100 × 100 | 20.08 | XCt (por vss) |
| `fe9` | 140 × 140 | 39.31 | XCl (lp vss) |
| `fe9` | 22 × 22 | 0.98 | XHk (hi vss); XGk (lo vss) |
| `fe2` | 50 × 50 | 5.04 | XCr (vr vss) |
| `fe2` | 120 × 120 | 28.89 | XCp (ip inp); XCn (im inn) |
| `fe2` | 7 × 7 | 0.10 | XCf (im out); XCg (ip vr) |
| `fe2` | 100 × 100 | 20.08 | XCt (por vss) |
| `fe2` | 140 × 140 | 39.31 | XCl (lp vss) |
| `fe2` | 22 × 22 | 0.98 | XHk (hi vss); XGk (lo vss) |
| `bias9` | 31.6 × 31.6 | 2.02 | XC1 (vref vss); XC2 (vg vss) |
| `bias9` | 100 × 100 | 20.08 | XC3 (vb vss) |
| `rpeak_detector_v10` | 70.7 × 70.7 | 10.05 | XC1 (h ecg); XC12 (w ecg) |
| `rpeak_detector_v10` | 22 × 22 | 0.98 | XC2 (p vss); XC3 (n vss) |
| `rpeak_detector_v10` | 122.5 × 122.5 | 30.11 | XC4 (ph vss) |
| `rpeak_detector_v10` | 100 × 100 | 20.08 | XC5 (vth vss) |
| `rpeak_detector_v10` | 44.7 × 44.7 | 4.03 | XC6 (d ecg) |
| `rpeak_detector_v10` | 31.6 × 31.6 | 2.02 | XC9 (d s); XC14 (cw vss) |
| `rpeak_detector_v10` | 50 × 50 | 5.04 | XC11 (cz vss) |
| `rpeak_detector_v10` | 36.7 × 36.7 | 2.72 | XC10 (ct vss) |
| `rpeak_detector_v10` | 63.2 × 63.2 | 8.04 | XC7 (cr vss) |
| `rpeak_detector_v10` | 32 × 32 | 2.07 | XC8 (r3 vss) |
| `rpeak_detector_v10` | 22.4 × 22.4 | 1.02 | XC13 (q vss) |
| `fxcore` | 50 × 50 | 5.04 | Xbv (vh 0) |
| `fxcore` | 158.11 × 158.11 | 50.12 | Xbc (vcm 0) |
| `fxcore` | 54.77 × 54.77 | 6.04 | Xh0 (ecg0 h0); Xh1 (ecg1 h1); Xl02 (f7 0); Xl12 (g1 0) |
| `fxcore` | 3.87 × 3.87 | 0.03 | Xka (busy 0); Xkb (busyb 0) |
| `fxcore` | 7.07 × 7.07 | 0.11 | Xk6 (k3 0); Xk8 (bdb 0) |
| `fxcore` | 10 × 10 | 0.21 | Xcq6 (q83d 0) |
| `fxcore` | 175.36 × 175.36 | 61.64 | Xtr (rm 0) |
| `fxcore` | 63.25 × 63.25 | 8.05 | Xth (rr 0) |
| `fxcore` | 22.36 × 22.36 | 1.02 | Xt4 (f2 rr); Xl04 (m0 0); Xl05 (f5 b2); Xl14 (m1 0); Xl15 (f1 b3) … (6 in total) |
| `fxcore` | 31.62 × 31.62 | 2.02 | Xt6 (f0 b1); X62 (f4 0); X72 (h7 0); X55 (f3 b5) |
| `fxcore` | 122.47 × 122.47 | 30.09 | Xte (em 0) |
| `fxcore` | 44.72 × 44.72 | 4.03 | Xcw0 (a0 0); Xcw1 (a1 0); Xcw2 (a2 0); Xcw3 (a3 0); Xcw4 (a4 0) … (10 in total) |
| `halver` | 1.8 × 1.8 | 0.01 | XR1 (r1 0); XR2 (r2 0); XR3 (r3 0) |
| `halver` | 158.11 × 158.11 | 50.12 | XF0 (top bot); XF1 (top bot); XF2 (top bot); XF3 (top bot) |
| `rowdrv` | 12.25 × 12.25 | 0.31 | XC (z out) |
| `buf8` | 10 × 10 | 0.21 | XC (z out) |
| `buf16` | 10 × 10 | 0.21 | XC (z out) |
| `neuron` | 7.07 × 7.07 | 0.11 | XC (z out) |
| `rect` | 7.07 × 7.07 | 0.11 | XC (z out) |
| `rect` | 14.14 × 14.14 | 0.41 | XQ (q 0) |
| `sink` | 14.14 × 14.14 | 0.41 | XC (g 0) |
| `biasgen` | 22.36 × 22.36 | 1.02 | XB (pb vdd) |
| `seq` | 10 × 10 | 0.21 | XE (g2 e) |
| `seq` | 51.48 × 51.48 | 5.34 | XCD1 (d1b 0) |
| `seq` | 25.5 × 25.5 | 1.32 | XCD2 (d2 0) |
| `seq` | 12.25 × 12.25 | 0.31 | XCD3 (d3 0) |
| `classifier` | 44.72 × 44.72 | 4.03 | XCvcm (vcm 0) |
| `classifier` | 48.48 × 48.48 | 4.74 | Xcvr (vrh 0) |
