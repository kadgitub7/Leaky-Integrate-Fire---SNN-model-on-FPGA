# Appendices

## Appendix A. Netlist inventory

File `NET`, 2,998 lines, SHA-256 `445c0bc4a642…`. Counts include all lower levels. "Uses" is the number of times the subcircuit appears in the complete system.

{{A:INV}}

**Totals of the system:** 3,408 transistors, of which 1,477 are access transistors of the arrays; 188 MIM capacitors with 0.431 mm²; 346 poly resistors; 1,477 ReRAM cells. No ideal source is left inside; the only external elements are the 1.8 V supply, the two leads and the 20 nF capacitor.

## Appendix B. Transistor dimensions of the main blocks

W and L in micrometres, as in the netlist, "×" is the number of parallel devices. The complete list with nodes is in `REF/data/devices.csv` and `REF/C_netlist_inventory.xlsx`.

{{A:WL}}

## Appendix C. Capacitors

$C=2\,\text{fF}/\mu\text{m}^2\cdot W L+0.38\,\text{fF}/\mu\text{m}\cdot(W+L)$ (PDK, typical).

{{A:CAP}}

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

{{A:REC}}

The mapping of symbols to classes is in Section 5.2. Not used: 102, 104, 107, 217 (paced).

## Appendix H. Script and testbench inventory

{{A:SCR}}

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

{{A:REF}}
