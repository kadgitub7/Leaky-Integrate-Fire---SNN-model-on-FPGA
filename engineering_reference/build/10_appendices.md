# Appendices

## Appendix A. Netlist inventory

File `NET`, 2,998 lines, SHA-256 `445c0bc4a642…`. Counts include all lower levels. "Uses" is the number of times the subcircuit appears in the complete system.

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

**Totals of the system:** 3,550 transistors, of which 1,477 are access transistors of the arrays; 188 MIM capacitors with 0.431 mm²; 346 poly resistors; 1,477 ReRAM cells. No ideal source is left inside; the only external elements are the 1.8 V supply, the two leads and the 20 nF capacitor.

## Appendix B. Transistor dimensions of the main blocks

W and L in micrometres, as in the netlist, "×" is the number of parallel devices. The complete list with nodes is in `REF/data/devices.csv` and `REF/C_netlist_inventory.xlsx`.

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

Table: Transistor sizes in `bias9` (bias levels of the detector)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| nfet_01v8 | 0.42 | 20 | 1 | XT1 |
| pfet_01v8 | 0.42 | 20 | 1 | XP1, XP2 |
| nfet_01v8 | 4 | 2 | 1 | XR |
| nfet_01v8 | 0.42 | 99.9 | 1 | XV1, XV2, XV3, XV4, XV5 |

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

Table: Transistor sizes in `rowdrv` (row driver)
| Model | W | L | × | Instances |
|---|--:|--:|--:|---|
| pfet_01v8 | 8 | 1 | 1 | XTl |
| pfet_01v8 | 50 | 1 | 2 | XA, XB |
| nfet_01v8 | 4.0 | 8 | 1 | XLA, XLB |
| pfet_01v8 | 12 | 0.5 | 1 | XP |
| nfet_01v8 | 8 | 0.5 | 1 | XN |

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

## Appendix C. Capacitors

$C=2\,\text{fF}/\mu\text{m}^2\cdot W L+0.38\,\text{fF}/\mu\text{m}\cdot(W+L)$ (PDK, typical).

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

## Appendix D. Bias voltages and currents

Table: Bias points, typical corner, 37 °C
| Node or current | Value | Label | Source |
|---|---|---|---|
| Internal supply `v09` | 877.8 to 879.8 mV | Measured | `RES/mono_final.txt` |
| Bias line `vb` | 297 mV | Measured | `FX/README.md` |
| Reference current | 95.1 pA in three unit diodes | Measured | `DET/`, 8.8 |
| Reference, slow / fast, untrimmed | 65.8 / 123.1 pA | Measured | same |
| Consumption of the reference | about 570 pA | Measured | same |
| Level `vr` of the amplifiers | 391 to 393 mV | Measured | `RES/fe.txt` |
| Rest level of lead 1 output | about 250 mV | Measured | same |
| `vcm` | about 300 mV | Measured | `RES/mono_final.txt` |
| Classifier column voltage $V_{CM}$ | 302 mV | Measured | `CL/results` |
| Row swing | ±150 mV | Configured | `CL/net.py` |
| Hidden layer output | 0.30 to 1.05 V | Configured limit | `CL/net.py` |
| Lead 2 amplifier supply current | 2.89 nA | Measured | this document |
| Total from 1.8 V without classification | 14.6 nW = 8.1 nA | Measured | `RES/full_221.txt` |

Trim settings: typical code 8 and 15 mirror legs; slow at 830 mV code 9 and 13 legs; fast code 4 and 24 legs.

## Appendix E. Model parameters

Table: Constants of the circuit model (`FX/sc.py`, `FX/amp.py`, `CL/net.py`)
| Symbol | Meaning | Value |
|---|---|---|
| `T_CHIP` | Detector chip delay added to the model time | 2.24 ms |
| `k` | Slope of the interval ramp | 0.178 V/s |
| `d` | Ring clock period | 23.7 ms |
| `w` | Share of old charge on the baseline line | 1/3 |
| `t` | Sample times | 14.34, 60.1, 120.1 ms |
| `tr` | Aperture after FIRE | 30 µs |
| `cr, ch, cd, ce, ct, cm` | Capacitors of 7.3 | 60, 8, 1, 30, 6, 1 pF |
| `s, u, g` | High-pass | 0.652 V/s, 74.2 mV, 0.9894 |
| `FOL` lead 1 | Follower: slew idle/busy, $nU_T$, gain | 19.8 / 33.5 V/s, 52.8 mV, 0.980 |
| `PAR` lead 1 | Stray capacitance, bandwidth, $C_f$ factor | 4.85 pF, 124 Hz, 1.039 |
| `PAR` lead 2 | same | 3.01 pF, 94 Hz, 1.434 |
| `GMAX, GMIN, GOFF` | Conductance limits | 40, 1, 0.1 µS |
| `RON, VR` | Access resistance, sinh voltage | 1.62 kΩ, 0.43 V |
| `RF` | Neuron feedback | 40 kΩ |
| `SIGG` | ReRAM spread | 3.87 µS |
| Noise | Electrode, lead 1 / lead 2 | 11 / 15.4 µV rms |
| $P_0$ | Idle power | 14.75 nW |

The 1,477 conductances are in `RES/weights.npz` (arrays `gp`, `gn`, `g2` in siemens) and, as filament thickness, in the cell lines of `NET`.

## Appendix F. Training hyperparameters

See the table in Section 7.6. Command: `python train.py`, or `python train_guard.py` with the lock against DS2.

## Appendix G. Records and annotations

Table: Annotated beats per record
| Record | Set | Lead 1 / lead 2 | N | S | V | F | Q |
|---|---|---|--:|--:|--:|--:|--:|
| 100 | DS2 | MLII / V5 | 2,239 | 33 | 1 | 0 | 0 |
| 101 | DS1 | MLII / V1 | 1,860 | 3 | 0 | 0 | 2 |
| 103 | DS2 | MLII / V2 | 2,082 | 2 | 0 | 0 | 0 |
| 105 | DS2 | MLII / V1 | 2,526 | 0 | 41 | 0 | 5 |
| 106 | DS1 | MLII / V1 | 1,507 | 0 | 520 | 0 | 0 |
| 108 | DS1 | MLII / V1 | 1,740 | 4 | 17 | 2 | 0 |
| 109 | DS1 | MLII / V1 | 2,492 | 0 | 38 | 2 | 0 |
| 111 | DS2 | MLII / V1 | 2,123 | 0 | 1 | 0 | 0 |
| 112 | DS1 | MLII / V1 | 2,537 | 2 | 0 | 0 | 0 |
| 113 | DS2 | MLII / V1 | 1,789 | 6 | 0 | 0 | 0 |
| 114 | DS1 | MLII / V5 | 1,820 | 12 | 43 | 4 | 0 |
| 115 | DS1 | MLII / V1 | 1,953 | 0 | 0 | 0 | 0 |
| 116 | DS1 | MLII / V1 | 2,302 | 1 | 109 | 0 | 0 |
| 117 | DS2 | MLII / V2 | 1,534 | 1 | 0 | 0 | 0 |
| 118 | DS1 | MLII / V1 | 2,166 | 96 | 16 | 0 | 0 |
| 119 | DS1 | MLII / V1 | 1,543 | 0 | 444 | 0 | 0 |
| 121 | DS2 | MLII / V1 | 1,861 | 1 | 1 | 0 | 0 |
| 122 | DS1 | MLII / V1 | 2,476 | 0 | 0 | 0 | 0 |
| 123 | DS2 | MLII / V5 | 1,515 | 0 | 3 | 0 | 0 |
| 124 | DS1 | MLII / V4 | 1,536 | 31 | 47 | 5 | 0 |
| 200 | DS2 | MLII / V1 | 1,743 | 30 | 826 | 2 | 0 |
| 201 | DS1 | MLII / V1 | 1,635 | 128 | 198 | 2 | 0 |
| 202 | DS2 | MLII / V1 | 2,061 | 55 | 19 | 1 | 0 |
| 203 | DS1 | MLII / V1 | 2,529 | 2 | 444 | 1 | 4 |
| 205 | DS1 | MLII / V1 | 2,571 | 3 | 71 | 11 | 0 |
| 207 | DS1 | MLII / V1 | 1,543 | 107 | 210 | 0 | 0 |
| 208 | DS1 | MLII / V1 | 1,586 | 2 | 992 | 373 | 2 |
| 209 | DS1 | MLII / V1 | 2,621 | 383 | 1 | 0 | 0 |
| 210 | DS2 | MLII / V1 | 2,423 | 22 | 195 | 10 | 0 |
| 212 | DS2 | MLII / V1 | 2,748 | 0 | 0 | 0 | 0 |
| 213 | DS2 | MLII / V1 | 2,641 | 28 | 220 | 362 | 0 |
| 214 | DS2 | MLII / V1 | 2,003 | 0 | 256 | 1 | 2 |
| 215 | DS1 | MLII / V1 | 3,195 | 3 | 164 | 1 | 0 |
| 219 | DS2 | MLII / V1 | 2,082 | 7 | 64 | 1 | 0 |
| 220 | DS1 | MLII / V1 | 1,954 | 94 | 0 | 0 | 0 |
| 221 | DS2 | MLII / V1 | 2,031 | 0 | 396 | 0 | 0 |
| 222 | DS2 | MLII / V1 | 2,274 | 209 | 0 | 0 | 0 |
| 223 | DS1 | MLII / V1 | 2,045 | 73 | 473 | 14 | 0 |
| 228 | DS2 | MLII / V1 | 1,688 | 3 | 362 | 0 | 0 |
| 230 | DS1 | MLII / V1 | 2,255 | 0 | 1 | 0 | 0 |
| 231 | DS2 | MLII / V1 | 1,568 | 1 | 2 | 0 | 0 |
| 232 | DS2 | MLII / V1 | 398 | 1,382 | 0 | 0 | 0 |
| 233 | DS2 | MLII / V1 | 2,230 | 7 | 831 | 11 | 0 |
| 234 | DS2 | MLII / V1 | 2,700 | 50 | 3 | 0 | 0 |

The mapping of symbols to classes is in Section 5.2. Not used: 102, 104, 107, 217 (paced).

## Appendix H. Script and testbench inventory

Table: Scripts in `FX/`
| Script | Purpose (from the first lines of the file, shortened) |
|---|---|
| `allbeats.py` | Every annotated beat of a patient set through the calibrated model of the chip, record by record, as the chip would see it |
| `amp.py` | Physical model of the frontend amplifier fe9 |
| `anamono.py` | reads the complete-system single runs (mono.py) and checks them against the model and the transistor bench |
| `area.py` | silicon area of the complete netlist by block, before layout |
| `cache_amp.py` | (no description in the file; helper or early test) |
| `calsample.py` | DS1 beats for calibrating the classifier model |
| `cellcurve.py` | DC current of one programmed 1T1R cell (row to column) over row voltage and conductance, transistor against net.lin3 |
| `chips2.py` | the ten simulated chips of score\_chips.py (same random draws, own detector each) with the refitted classifier model and the … |
| `chkcls.py` | refitted classifier model against transistor runs it has not seen |
| `chkrun.py` | sanity of front-end runs |
| `clscor.py` | the classifier in the corner of its front end |
| `clscorcmp.py` | corner model of the classifier against the transistors, on the front-end windows with the final blocks (clscor.py, TAG=\_v10) |
| `clsfast.py` | full transistor classifier (1477 ReRAM cells, sequencer, regulator-free supply) on many beats in one simulator process |
| `clsmodel.py` | refitted model of the transistor classifier (netlist of 28 December, typical corner) |
| `clsys.py` | classifier\_v2 with its input stage adapted to the switched-capacitor features (the crossbars, neurons, WTA and sequencer are … |
| `cmp.py` | (no description in the file; helper or early test) |
| `cmp_e2e.py` | features left by the transistor front end (e2e.py front) against the calibrated twin for the same beats, mV. |
| `cmp_mc.py` | spread of the extractor over mismatch chips and corners, same beat |
| `cmp_sys.py` | features left by the transistor chain with the real detector (e2e.py front, TRIG=first) against the twin |
| `cmpclass.py` | recall and precision per class of the transistor classifier on DS2 |
| `cmpfx.py` | transistor feature extractor against the twin on the same window |
| `cmpnet.py` | the same random DS2 beats through the transistor classifier before (27 Dec) and after (28 Dec) the correction of the netlist |
| `cormodel.py` | DS2 with the frozen weights when every chip sits in a slow or fast corner |
| `corner.py` | the front end in the slow and fast corners, transistor level |
| `cornercls.py` | classifier model with the two corner effects of the input stage |
| `cornersmp.py` | the 16 DS1 calibration beats as the front end of a slow or fast corner would deliver them |
| `corpairs.py` | gain, shift and scatter of the front end in each corner from the corner.py windows with the final blocks (circuit minus model … |
| `corscore.py` | DS2 in the slow or fast corner with the refitted classifier model of that corner (clsmodel\_<co>.npz from DS1 beats) |
| `curerr.py` | what the measured error of the class currents (transistors minus model, no annotation used) does to every DS2 beat, for the … |
| `det.py` | the detector team's R-peak detector (snapshot of 25 December) in this folder's netlists |
| `e2e.py` | End to end, transistor level |
| `efit.py` | energy per classification from what the model knows of a beat, fitted on DS1 transistor beats, checked on DS2 transistor beats |
| `est.py` | transistor-level DS2 accuracy from the random sample (sample.py, clsfast.py, recheck.py) |
| `estw.py` | transistor-level DS2 accuracy and class results of the retrained weights (weights\_v2) from their own random sample (smpv2.py, … |
| `exp1.py` | which feature definitions? held-out DS1 patients (4 folds x partitions), chip twin of the classifier with all its errors |
| `exp2.py` | feature-extractor variants, scored on held-out DS1 patients |
| `exp3.py` | real R-peak triggers |
| `exp4.py` | held-out DS1 patients (4 folds) |
| `exp5.py` | does class weighting find more S and F beats? held-out DS1 patients only (4 folds x partitions), refitted circuit model, 6 … |
| `exp6.py` | network size and need for every feature, judged on held-out DS1 patients only (4 folds x partitions |
| `exp7.py` | issue O1 |
| `exp8.py` | the same network and training on other feature sets |
| `export.py` | writes the complete system as one netlist, spice/ecg\_system.spice |
| `export_v10.py` | the complete system of 29 December |
| `fe2.py` | second lead's amplifier |
| `fitamp.py` | (no description in the file; helper or early test) |
| `fitamp2.py` | fit of the amplifier model (stray input capacitance, feedback capacitor, bandwidth) to the transistor end-to-end runs, both leads |
| `fitamp3.py` | lead-1 amplifier model with the gain-114 capacitors (130 um in, 6 um feedback), fitted to the detector team's joint transistor … |
| `fitcls.py` | fits clsmodel.py stage by stage on the probe runs of the 16 calibration beats (DS1c) |
| `fitfol.py` | refit of the follower of each lead in the twin on the transistor end-to-end runs (real amplifiers, final capacitors) |
| `fithp.py` | (no description in the file; helper or early test) |
| `ftwin.py` | Behavioural twin of the feature extractor |
| `full.py` | the exported netlist itself (spice/ecg\_system.spice), one beat |
| `full2cls.py` | hands the hold-capacitor voltages of a full.py run (front end on its own converter) to the transistor classifier |
| `fx.py` | SPICE side |
| `fxckt.py` | Transistor netlist of the switched-capacitor feature extractor |
| `halver.py` | 1.8 V -> ~0.88 V switched-capacitor converter for the front end |
| `jit.py` | solver quality of front-end runs |
| `leadin.py` | electrode amplifier + R-peak detector alone in a corner, started several beats earlier, so that threshold and held peak are … |
| `look.py` | (no description in the file; helper or early test) |
| `look_conv.py` | (no description in the file; helper or early test) |
| `look_full.py` | (no description in the file; helper or early test) |
| `look_sys.py` | detector signals of a system run around given times |
| `mkfe.py` | builds results/smp\_FE.npz |
| `mmfe.py` | own random threshold shift for every single transistor of a netlist, hierarchy and node names unchanged |
| `mmsum.py` | front end with mismatch (corner.py, MM=1..) |
| `mono.py` | THE COMPLETE SYSTEM IN ONE SIMULATION |
| `net_stats.py` | scores without torch |
| `perrec.py` | which patients gain or lose between two trigger choices (held-out DS1 predictions kept by exp3.py) |
| `pexdiff.py` | drawn front end against the schematic one, same beats |
| `pick.py` | random beats for transistor-level runs, a few per class N S V F, from different patients where possible (no look at any result) |
| `pick22.py` | one random annotated beat from every record of a set (seed fixed beforehand, no look at any result), as a window for the … |
| `pick_sys.py` | start time and length for a system run of the beat that begins near the annotated peak R |
| `plot_e2e.py` | one real beat pair (record 208, 2 beats) through the transistor-level chain |
| `plot_mono.py` | figure of the four complete-system single runs (mono.py) |
| `plt.py` | (no description in the file; helper or early test) |
| `probecls.py` | transistor classifier on DS1 beats with the inner nodes recorded at the decision (row voltages, column nodes, 64 neuron … |
| `recheck.py` | repeats with fine time steps every transistor beat whose class lines are not beyond doubt |
| `report_all.py` | final figures for a complete patient set, every beat |
| `rho.py` | final model features (as the circuit makes them) against the Python reference features (DS1) |
| `sample.py` | which beats go through the transistor classifier |
| `sc.py` | Twin of the switched-capacitor feature extractor |
| `score.py` | DS2 (22 patients never used for training or for choosing the extractor) with the frozen weights |
| `score_chips.py` | DS2 with the frozen weights on simulated chips |
| `scorecls.py` | every beat of a patient set through the refitted classifier model, weights frozen as trained on 26 December |
| `scorev2.py` | every beat of a patient set through the refitted classifier model |
| `sel_ds1.py` | issue O5 |
| `smpv2.py` | beats for the transistor check of the retrained weights, drawn before any is simulated |
| `stageerr.py` | which stage of the classifier makes the class currents differ from the model |
| `sum_sys.py` | table of all full-chain transistor beats with the real detector (runsys.sh, runcls\_sys.sh, cmp\_sys.py) -> results/sys\_table.txt |
| `sumexp.py` | table of all exp3.py results, averaged over the partitions they have in common |
| `sumexp4.py` | held-out DS1 comparison of exp4.py, folds of a partition pooled |
| `t_calib.py` | calibration per chip, simulated |
| `t_chip.py` | FIRE of the transistor chain against the detector team's model time (without our constant T\_CHIP), per front-end run |
| `t_clscmp.py` | where the drawn classifier differs from the schematic |
| `t_clscorner.py` | why does the classifier answer differently in a corner? the same held feature voltages with one condition changed at a time |
| `t_clspex.py` | the whole classifier as drawn (cls10 |
| `t_code2.py` | current of the real bias reference for all 16 trim codes at a corner and at the supply the converter really delivers there … |
| `t_conv.py` | power converter complete and unforced |
| `t_delay.py` | what a constant delay of FIRE costs |
| `t_detset.py` | settled voltages of every internal node of the R-peak detector and its bias cell with a quiet input (operating point), used as … |
| `t_div.py` | start-up divider alone |
| `t_drawnscore.py` | what the wiring of the drawn classifier costs over all beats |
| `t_ends.py` | what the classifier model does with inputs outside the range of its 16 calibration beats |
| `t_fe.py` | front-end amplifier of the frontend team (fe9) on real ECG, against the linear twin |
| `t_fx.py` | feature extractor alone (transistors) on real ECG |
| `t_icnodes.py` | do all start values of the complete bench (results/trig/dry.spice) belong to nodes of the exported netlist? |
| `t_idle.py` | standby current of the complete classifier (go low), 1.8 V and 0.88 V applied at t = 0. |
| `t_if.py` | what the classifier's wake-up does to the floating feature nodes (4-column classifier, real hold capacitors) |
| `t_kick.py` | wake-up of the classifier's input stage alone (arrays, neurons and decision left out |
| `t_latetrig.py` | how many beats get a late or no first trigger when the detector's gate comparator sees the signal lower and smaller, as … |
| `t_leak.py` | off-state and on-state currents of the switch candidates (source at Vs, drain 0.3 V higher) |
| `t_lvt.py` | P-wave memory switch (fswb, 4/0.5) with the normal or the low-threshold NFET |
| `t_mirror.py` | currents set by the shared mirror (DC), old small devices against the enlarged ones |
| `t_miss.py` | triggers against annotated beats |
| `t_mmts.py` | are the feature changes of the mismatch chips explained by their timer speed? The model evaluates the same beat (record 221) … |
| `t_neuoff.py` | output shift of the transistor neuron for a small input offset, against the total conductance on its column |
| `t_noise.py` | thermal and flicker noise of the classifier blocks (typical corner, 37 C, 1 Hz to 1 GHz), each with its real load |
| `t_noise_fe.py` | noise of the extractor (issue O11), typical corner, 37 C |
| `t_pr.py` | pseudo-resistor I-V (two back-to-back diode PFETs, L=10 W=0.42, as in fe9) and follower / OTA curves of the frontend amplifier |
| `t_quick.py` | (no description in the file; helper or early test) |
| `t_race.py` | token ring of the P-wave memory over 24 clocks of 2 ms, driven through the real clock gates |
| `t_rails.py` | supply rails inside the drawn classifier (cls11) |
| `t_refcode.py` | front-end bias voltage against the 16 trim codes of the team's bias reference (typical corner, converter output voltage) |
| `t_refset.py` | settled internal voltages of the bias reference at the converter's output voltage, started from zero |
| `t_ring.py` | P-wave memory clock and token ring of the extractor alone, at the corner's own supply and bias |
| `t_ripple.py` | does the converter's ripple trigger the R-peak detector? the detector alone, driven by the supply, bias line and lead-1 … |
| `t_robust2.py` | what the chip tolerates, with the refitted classifier model (repeat of classifier\_v2/t\_robust.py) |
| `t_rsup.py` | how much resistance the 1.8 V line and the ground of the classifier may have (issue O13) |
| `t_spread.py` | accuracy against the ReRAM spread, refitted classifier model, 6000 random DS1 beats, 20 chips per line with all other chip … |
| `t_start.py` | front end (both amplifiers, detector, extractor) from zero volts |
| `t_sw.py` | sampling switch of the extractor |
| `t_tol.py` | (no description in the file; helper or early test) |
| `t_trig.py` | FIRE edges of the joint transistor runs against the detector team's model times (both from the start of the record), ms |
| `t_var.py` | (no description in the file; helper or early test) |
| `t_wake.py` | cost of the supply-dependent wake-up shift of the feature pins (classifier start), DS1 only, frozen weights |
| `t_wakecheck.py` | does the model with pin shift, moved reference and bias factor give the transistor classifier's answers, beat by beat? Uses … |
| `t_wire.py` | fixed gain loss of the features by the wiring of the drawn extractor (../layout, coup.py) with the frozen weights, on DS1 only |
| `t_wirer.py` | voltage drop in the wires of the two ReRAM arrays, from the drawn geometry (layout/genarr.py), and what it does to currents … |
| `t_wtadbg.py` | inside the decision circuit of the drawn classifier |
| `table.py` | table of the transistor-level end-to-end beats |
| `tol.py` | how the final weights react to errors of the feature extractor (no retraining |
| `train.py` | Final weights for the analog features |
| `train2.py` | retraining with the refitted transistor model (clsmodel.py) |
| `train_guard.py` | retraining with proof that no DS2 file is opened |
| `trigchips.py` | trigger times of simulated chips |

Table: Scripts in `CL/`
| Script | Purpose (from the first lines of the file, shortened) |
|---|---|
| `abs_test.py` | F3 and F4 were defined without sign in the original feature study |
| `anal.py` | (no description in the file; helper or early test) |
| `cells.py` | Transistor cells of the classifier |
| `chip.py` | Netlist generator for the whole classifier, SKY130 devices only |
| `data.py` | Features for the classifier |
| `diag_ds2.py` | Diagnosis only (not used to choose anything) |
| `ds2_chips.py` | Frozen weights on DS2, simulated chips |
| `exp_cp.py` | class weighting |
| `exp_diff.py` | Layer 2 as in the block diagram (differential, 650 cells) against the single positive array used here (325 cells) |
| `exp_scale.py` | Why is v2 below the software MLP? Held-out DS1 patients, 4 folds |
| `export.py` | write the final netlist (classifier + sequencer + 0.9 V regulator) to classifier\_v2.spice |
| `f4_variants.py` | F4 is the one circuit feature that clearly costs accuracy |
| `feat_swap.py` | Which feature definitions separate the old 96 % (software-style features) from the circuit features? Plain software MLP … |
| `final_train.py` | Final weights |
| `ldo.py` | 0.9 V regulator for the frontend from the 1.8 V supply |
| `net.py` | Behavioural twin of the chip, differentiable, in volts and amps, with the same elements as the netlist |
| `net_fast.py` | Behavioural twin of the chip, differentiable, in volts and amps, with the same elements as the netlist |
| `rect_effect.py` | does the real shape of the rectifier (rounded tip, offsets |
| `ref_mlp.py` | Reference |
| `reram.py` | SKY130 ReRAM cell for ngspice, from sky130\_fd\_pr\_reram\_\_reram\_cell.va (same equations and constants) |
| `robust_ds2.py` | The frozen recipe repeated |
| `sc.py` | 1.8 V -> ~0.89 V switched-capacitor halver for the frontend, SKY130 devices only |
| `score_ds2.py` | Score of the frozen weights (results/weights.npz) on DS2. DS2 was scored once with the first weights (results/v2\_sd\_scaling), … |
| `score_ds2_x15.py` | DS2 chip-to-chip spread with the circuit errors scaled x1.5, because transistor-level mismatch runs show larger errors than … |
| `sp.py` | ngspice helpers |
| `t_amp.py` | (no description in the file; helper or early test) |
| `t_blocks.py` | bias start-up, layer-2 sink and winner-take-all, per corner |
| `t_full.py` | Whole classifier, transistor level, real beats |
| `t_latch.py` | output latch |
| `t_mc.py` | Monte Carlo on the behavioural twin |
| `t_mccheck.py` | are the current errors the model draws (ReRAM spread excluded) as large as those in the transistor-level mismatch runs? |
| `t_prog.py` | Can the cell be SET, RESET and tuned to a target through the high-voltage access transistor? Dynamic model, 1 us pulses |
| `t_rect.py` | rectified input channel (F4) |
| `t_ref.py` | two-transistor reference |
| `t_reram.py` | (no description in the file; helper or early test) |
| `t_robust.py` | What the trained chip tolerates (DS1 sample, twin, every normal chip-to-chip error also on |
| `t_scpower.py` | power stage of the converter (sc.py) with an outside clock, so that tight solver tolerances are affordable |
| `t_seq.py` | power sequencer |
| `t_sink.py` | layer-2 output stage at high class current |
| `t_slim.py` | shared-model extraction (sp.slim) against the untouched PDK wrappers |
| `t_sys.py` | the system as used |
| `t_timing.py` | frozen weights when the R-peak trigger is late or jitters (DS1 |
| `t_wta.py` | decision circuit alone |
| `train.py` | Hardware-aware training of the 8-64-5 classifier |

Table: Scripts in `LAY/`
| Script | Purpose (from the first lines of the file, shortened) |
|---|---|
| `_qs.py` | fast connectivity check of a .mag drawing without Magic |
| `antenna.py` | antenna rule on the drawing (Magic's own command reported nothing even for a layout made wrong on purpose) |
| `assemble.py` | the feature extractor drawn as an assembly (second drawing) |
| `assemble_cls.py` | the classifier drawn as an assembly |
| `assemble_core.py` | the connected core of the chip |
| `assemble_shift.py` | copy one drawing into another, mirrored or not (from assemble.py) |
| `cmpwire.py` | wiring load of the feature capacitors and delay nodes |
| `complete.py` | independent check of the drawings |
| `coup.py` | wiring on the storage nodes of a block |
| `couple.py` | coupling from switching lines onto quiet analog nodes in an extracted block, largest first, and as millivolts on the quiet … |
| `flatcheck.py` | quick connectivity check of the assembled core without Magic |
| `floorplan.py` | picture of the drawn and connected core (assemble\_core.py) |
| `genarr.py` | ReRAM crossbar with one 5 V access transistor per cell (w 3, l 0.5), from the cells of the netlist |
| `genlay.py` | draws a block of spice/ecg\_system.spice as SKY130 layout (Magic .mag) and writes the schematic for LVS. How |
| `pex.py` | extracted netlist of a block for ngspice |
| `pinreach.py` | which way out has every pin of a block? The metal 3 line under the pin label is extended to the upper or lower edge of the block |
| `quickshort.py` | fast connectivity check of a .mag drawing without Magic |
| `shot.py` | (no description in the file; helper or early test) |
| `sys_cls.py` | the whole classifier as drawn (cls10 |
| `sys_pex.py` | puts the extracted blocks (devices as drawn + wiring capacitance) into a system netlist |
| `t_cls.py` | classifier with extracted decision circuit and array wiring against the schematic, on DS1 beats that were already run as … |
| `t_elec.py` | drawn amplifiers (extracted wiring) behind real electrodes |
| `t_esd.py` | pad protection on the electrode inputs (issue O14) |
| `t_pex.py` | blocks with their extracted wiring against the schematic |

## Appendix I. Commands

All commands run in `experiments/Complete_imp/feature_extractor/`. `TRIG=first` selects the real detector without noise for transistor work; the default `n11_first` includes noise and is used for training and scoring.

Table: How to reproduce the main results
| Result | Command | Time | Output |
|---|---|---|---|
| Train final weights | `python train.py` | minutes | `RES/weights.npz` |
| Same, with lock | `python train_guard.py` | minutes | `RES/train_audit.txt` |
| Write the netlist | `python export.py` | seconds | `NET` |
| Score all DS2 beats | `python allbeats.py DS2`, then `python report_all.py DS2` | minutes | `RES/ds2_full_report.txt` |
| Ten chips | `python trigchips.py`, `python score_chips.py` | an hour | `RES/ds2_real_trigger_chips.txt` |
| Draw the beat sample | `python sample.py` | seconds | `RES/smp_DS2.npz` |
| Simulate the sample | `./runcls_all.sh DS2 3` | about 2 hours | `RES/cls_DS2_*.npz` |
| Evaluate the sample | `python recheck.py`, `python est.py` | minutes | `RES/ds2_transistor_sample.txt` |
| Front-end windows | `./runsys.sh list 6` | hours | `RES/trig/` |
| Complete system | `./runmono.sh`, `python anamono.py` | 9 to 11 hours | `RES/mono_final.txt` |
| Corners | `./runcorner.sh`, `python cormodel.py` | hours | `RES/trig/cormodel_*.txt` |
| Figures of this document | `python tools/figs_data.py` and others in `REF/` | minutes | `REF/figures/` |

*Exact arguments are in the first lines of each script. Before a run, check that no old output file exists: some scripts skip existing results.*

## Appendix J. Measurement scripts

Table: Which script extracts which quantity
| Quantity | Script | Method |
|---|---|---|
| Feature voltage | `FX/cmp_sys.py`, `FX/anamono.py` | node voltage minus `vcm` at `go` |
| Trigger time | `FX/t_chip.py`, `FX/t_trig.py` | crossing of half the supply on FIRE |
| Delay | `LAY/t_pex.py dly`, `FX/t_fx.py` | same on the delay outputs |
| Class | `FX/clsfast.py` | the only line above 0.9 V after the strobe |
| Classification energy | `FX/clsfast.py`, `FX/anamono.py` | integral of the supply current times 1.8 V, minus idle |
| Idle power | `FX/anamono.py`, `FX/look_full.py` | mean over whole converter cycles before `go` |
| Amplifier gain | `LAY/t_pex.py fe` | sine of 0.5 mV, least-squares fit |
| Accuracy, recall | `FX/report_all.py` | comparison with annotations, missed beats wrong |

## Appendix K. Simulator options

```
* front end (fx.py), default
.option gmin=1e-16 reltol=1e-4 abstol=1e-14 vntol=1e-6 chgtol=2e-17 trtol=20
+       itl1=1000 itl4=200 method=gear klu cshunt=1e-15
* corner windows: abstol=1e-13 chgtol=1e-15 trtol=5, largest step 30 us
```

Library: SKY130 PDK `sky130.lib.spice`, sections `tt`, `ss`, `ff`. MIM capacitors use a version without the 0.1 mΩ series resistor. Runs with `chgtol=1e-14` must not be used (Section 23.15).

## Appendix L. Important equations

Table: Equations and where they are derived
| Topic | Equation | Section |
|---|---|---|
| Closed-loop gain | $G=(C_{in}/C_f)/(1+(C_{in}/C_f+1+C_p/C_f)/A)$ | 9.3 |
| High-pass corner | $f_c=s/(2\pi u)$ | 7.2 |
| Difference capacitor | $\Delta v=(v_{new}-v_{old})\,C/(C+C_{par})$ | 9.6 |
| Delay | $t=C v_b/I$ | 9.9 |
| Running average | $E\leftarrow E+(v-E)\,2C_d/(C_e+2C_d)$ | 7.3 |
| Subthreshold current | $I_D=I_S(W/L)e^{(V_{GS}-V_T)/(nU_T)}$ | 10.1 |
| Differential pair | $\Delta I=I_T\tanh(\Delta V/(2nU_T))$ | 10.2 |
| Cell | $I=I_0\sinh(V/0.43)$ | 13.2 |
| Neuron | $h=\min(0.75,R_f\max(0,\sum(G^+-G^-)v))$ | 15.2 |
| Decision | $\arg\max_k\sum_j G^{(2)}_{jk}h_j$ | 15.2 |
| Energy | $E=P_0\cdot RR+E_{cls}$ | 19.1 |
| Sample estimate | $a=0.95\,a_{ord}+0.05\,a_{close}$ | 22.3 |

## Appendix M. Abbreviations

Table: Abbreviations
| Short | Meaning |
|---|---|
| 1T1R | One transistor, one resistive cell |
| AAMI | Association for the Advancement of Medical Instrumentation |
| ADC | Analog-to-digital converter |
| AUC | Area under the receiver operating curve |
| BSIM4 | Transistor model family used by the PDK |
| DRC, LVS | Design rule check, layout versus schematic |
| DS1, DS2 | Training and test records of MIT-BIH |
| ECG | Electrocardiogram |
| EWMA | Exponentially weighted moving average, the running average of F1 |
| F1…F8 | The eight features |
| FIRE, REFR, WIN | Trigger, refractory and re-trigger window signals of the detector |
| MIM | Metal-insulator-metal capacitor |
| MLP | Multilayer perceptron |
| N, S, V, F, Q | Normal, supraventricular, ventricular, fusion, unclassifiable |
| OTA | Operational transconductance amplifier |
| PDK | Process design kit |
| PPV, P+ | Positive predictivity, precision |
| PVT | Process, voltage, temperature |
| ReLU | Rectified linear unit |
| ReRAM | Resistive random-access memory |
| RR | Time between two R peaks |
| Se | Sensitivity, recall |
| tt, ss, ff | Typical, slow, fast process corner |
| WTA | Winner-take-all |

## Appendix N. References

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

