| Subsystem | Implementation | Verification | Status |
| Lead 1 amplifier | `fe9_10` (low-threshold loads), instance Xfe1 | Runs in five corners; all front-end runs; drawing simulated with its wiring | Final, transistor level; drawn |
| Lead 2 amplifier | `fe2_10`, instance Xfe2 | All front-end runs; drawing simulated with its wiring | Final, transistor level; drawn |
| Detector bias | `bias9`, NET 204–217, instance Xdb | Inside detector runs | Final, transistor level; drawn |
| R-peak detector | `rpeak_detector_v10`, instance Xdet | 28 of 28 beats of 12 records in the slow corner; 100 simulated chips; more than 60 front-end windows in five corners | Final; 16 of 100 simulated chips miss one of two limits; drawn |
| High-pass and followers | in `fxcore` | Fit to transistor runs, 0.06–1.5 mV rms; noise 19.8 µV | Final, transistor level; drawn |
| Delay timers | `fdly`, Xd1–Xd4 | Corners, mismatch chips (2 % spread), drawing simulated | Final; trim by four switched groups of mirror legs, pins `dt0`–`dt3`; drawn |
| RR timer, F1, F2 | in `fxcore`: Xt1–Xt9, Xte | 49 beats transistors; all beats model | Final |
| R amplitude features F3, F4, F8 | in `fxcore`: Xl01–Xl18, Xen0, Xen1 | 49 beats transistors; all beats model | Final |
| P-wave memory F5 | in `fxcore`: Xc1–Xc5, Xr0–Xr9, Xw/Xv/Xx, X55–X58 | 49 beats; token ring test; switch test | Final; read switches changed 28 December |
| F6, F7 samples | in `fxcore`: X61, X62, X71–X74 | 49 beats transistors | Final |
| Current reference | `iref9` (drawing `iref10`), instance Xref | Corners, 16 trim codes | Final; drawn; trim storage simulated |
| Converter 1.8 to 0.88 V | `halver`, instance Xconv; 20 nF off chip | Start-up and efficiency in corners with the trimmed code | Final, transistor level; drawn |
| Classifier input stage | `buf8`, `buf16`, `rowdrv`, `rect` | Wake-up tests; 286 beats | Final; reference hold added 28 December |
| Crossbar layer 1 | 9 × 64 pairs = 1,152 cells `cell` | 286 beats; layout | Access transistor real, ReRAM behavioural |
| Crossbar layer 2 | 65 × 5 = 325 cells | same | same |
| ReRAM device | `rram`, NET 1043: PDK read equation | Against PDK equation 0.011 %; set, reset, read disturb of one cell | Behavioural; not measured |
| Neurons | `neuron`, 64 instances | 286 beats, corners, 8 mismatch chips (earlier weights) | Final, transistor level; drawn |
| Output stage and decision | `sink` × 5, `wta`, `latch` × 5 | Corners, 16 mismatch chips, extraction of `wta` | Final, transistor level |
| Sequencer | `seq`, NET 1238–1286 | Five corners, 20 and 45 °C, with the real driver and wire of the start line (94 of 94 beats) | Final; start input corrected 30 December; drawn |
| Weights | `weights_v2.npz`, SHA 22902d58 (adopted 28 December); before: `weights.npz`, SHA bc3c52d1 | Trained on DS1 only, seed 42 | Final, frozen |
| ReRAM programming | `programming/ckt.py`, `prog.py` | 811 of 811 cells in three corners, 12 of 12 beats after writing, assumed spread | Designed, simulated; cells drawn, not assembled |
| Trim storage | ReRAM pairs with latch, `programming/` | 160 of 160 bits with mismatch, three corners | Designed, simulated |
| Test modes, pads | Pad diodes simulated only | none | Not designed |
| Top-level layout | `core15`: all blocks wired, 1173 × 2797 µm, without pads and programming circuit | Design rules 0 errors, netlist unique, second comparison with the system netlist, antenna rule | Core drawn; not ready for fabrication |
