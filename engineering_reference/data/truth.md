| Subsystem | Implementation | Verification | Status |
| Lead 1 amplifier | `fe9`, NET 27–83, instance Xfe1; 68 transistors, gain 113, 0.6–178 Hz | Detector team runs in corners; all front-end runs; layout extraction | Final, transistor level; drawn |
| Lead 2 amplifier | `fe2`, NET 84–137, instance Xfe2; gain 96 at 10 Hz | All front-end runs; gain checked for this document | Final, transistor level; drawn |
| Detector bias | `bias9`, NET 174–187, instance Xdb | Inside detector runs | Final, transistor level; drawn |
| R-peak detector | `rpeak_detector_v9`, NET 215–344, instance Xdet; 266 transistors | 163 beats transistors, about 100,600 beats model, 100 simulated chips | Final; slow corner at 830 mV unsolved |
| High-pass and followers | in `fxcore`, NET 416–627 | Fit to transistor runs, 0.06–1.5 mV rms | Final, transistor level; drawing must be redone |
| Delay timers | `fdly`, NET 396–404, Xd1–Xd4 | Corners, 8 mismatch chips, extraction | Final; needs trim in corners |
| RR timer, F1, F2 | in `fxcore`: Xt1–Xt9, Xte | 49 beats transistors; all beats model | Final |
| R amplitude features F3, F4, F8 | in `fxcore`: Xl01–Xl18, Xen0, Xen1 | 49 beats transistors; all beats model | Final |
| P-wave memory F5 | in `fxcore`: Xc1–Xc5, Xr0–Xr9, Xw/Xv/Xx, X55–X58 | 49 beats; token ring test; switch test | Final; read switches changed 28 December |
| F6, F7 samples | in `fxcore`: X61, X62, X71–X74 | 49 beats transistors | Final |
| Current reference | `iref9`, NET 702–798, instance Xref | Corners, 16 trim codes | Final; storage of trim missing |
| Converter 1.8 to 0.88 V | `halver`, NET 629–701, instance Xconv; 20 nF off chip | Start-up in corners; efficiency | Final, transistor level; not drawn |
| Classifier input stage | `buf8`, `buf16`, `rowdrv`, `rect` | Wake-up tests; 286 beats | Final; reference hold added 28 December |
| Crossbar layer 1 | 9 × 64 pairs = 1,152 cells `cell` | 286 beats; layout | Access transistor real, ReRAM behavioural |
| Crossbar layer 2 | 65 × 5 = 325 cells | same | same |
| ReRAM device | `rram`, NET 800: PDK read equation | Against PDK equation 0.011 %; set, reset, read disturb of one cell | Behavioural; not measured |
| Neurons | `neuron`, NET 836, 64 instances | 286 beats, corners, 8 mismatch chips (earlier weights) | Final, transistor level; not drawn |
| Output stage and decision | `sink` × 5, `wta`, `latch` × 5 | Corners, 16 mismatch chips, extraction of `wta` | Final, transistor level |
| Sequencer | `seq`, NET 995–1039 | Corners | Final, transistor level |
| Weights | `weights.npz`, SHA bc3c52d1 | Trained on DS1 only, seed 42 | Final, frozen |
| ReRAM programming | none | One cell only | Not designed |
| Trim storage, test modes, pads, ESD | none | none | Not designed |
| Top-level layout | Floor plan only | none | Not started |
