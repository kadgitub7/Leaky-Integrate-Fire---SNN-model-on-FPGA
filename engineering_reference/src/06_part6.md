# Part VI. Full-system integration

## Chapter 18. System integration

### 18.1 One beat from electrode to class

![Four complete-netlist runs, one beat of each class](../figures/wave_four_beats.png)

The table follows the V beat of record 228 in the complete-netlist simulation of the final netlist v12 (`RES/rec/mono_228_1424_tt_v12.npz`, `FX/log10/anamono_v12.txt`, **measured**).

Table: The V beat of record 228, step by step
| Step | Time after FIRE | What happened |
|---|--:|---|
| R peak at the electrodes | about −0.6 ms (time of the model) | amplifier output rises by a few hundred mV |
| FIRE | 0 | `busy` set, ring clock stopped, tops released |
| Interval | < 2 ms | F1 = −54 mV, F2 = −75 mV: an early beat |
| Amplitudes | < 1 ms | F3 = +130 mV, F4 = +43 mV, F8 = 251 mV |
| P wave | < 1 ms | F5 = −6 mV |
| Slope | 14 to 60 ms | F7 = −240 mV |
| Level | 121.3 ms | F6 = −89 mV |
| `go` | 121.29 ms | classifier switched on |
| Answer | + 2.55 µs | V goes to 1.8 V, all others stay at 0 |
| Sleep | + 2.66 µs | classifier supply off, answer held |

The model expects the same class with a margin of 15.7 µA.

### 18.2 Interfaces that need care

Table: Interface requirements
| Interface | Requirement | How it is met | Verified |
|---|---|---|---|
| Amplifier → detector | Drives 24 pF without extra delay | strong follower, 200/0.5 µm | `DET/`, handoff 9.3 |
| Detector → extractor | Tolerates pulses down to 0.03 ms | set input of a latch | joint runs |
| Extractor → classifier | Only gates on the feature nodes | buffer pairs, dummy devices, strong switches | `FX/t_if.py`, `FX/t_wake.py` |
| 0.88 V → 1.8 V domain | `go` must switch a 1.8 V gate | input stage of the sequencer accepts 0.83 V | corner runs |
| 1.8 V load step of 1.4 mA | Must not disturb the 0.88 V supply | converter output stays within 876.7 to 878.8 mV (typical) and 826.8 to 828.6 mV (slow) | complete runs of netlist v12 |

### 18.3 Start-up

Table: Start-up behaviour
| Part | Time | Label |
|---|---|---|
| Reference alone | 0.25 to 1.7 s | Measured (`DET/`) |
| Converter from 0 to 879 mV, typical | about 1 s; slow corner 1.2 s at 37 °C, 3 s at 20 °C | Measured (`RES/conv_*.txt`) |
| Detector settled | ignored for the first 3 s | Rule used in all scores |
| Front end from 0 V, full supply at once: all later beats found | from the beat at 1.66 s, in slow, typical and fast | Measured (`FX/log10/start_*_101_hard.txt`) |
| Energy of the front end from the internal supply in the first 5 s | 55 nJ slow, 58 nJ typical, 122 nJ fast | Measured |
| Converter and front end starting together | **never simulated** | Missing |

**Front end from 0 V (29 December).** Every node of the front end started at 0 V and the internal supply was present from the first moment. The input was record 101 for 5 s, with R peaks at 0.595, 1.661, 2.709, 3.730 and 4.698 s. The model of the run holds detector, amplifiers and feature extractor, without classifier and converter.

Table: Front end from 0 V
| | Slow | Typical | Fast |
|---|--:|--:|--:|
| FIRE pulses without a beat before 1 s | 7 | 5 | 3 |
| First beat, 0.595 s | missed | trigger 9.6 ms late | missed |
| Beats 2 to 5 found | 4 of 4 | 4 of 4 | 4 of 4 |
| FIRE minus R peak, beats 2 to 5 | −1.0 to −1.2 ms | −0.8 to −1.0 ms | −1.4 to −1.5 ms |
| F1 at beats 2 to 5, away from its rest value | 103, 161, 161, 150 mV | 100, 143, 139, 127 mV | 157, 128, 115, 100 mV |

**Reading.** The front end needs no reset. In the first second it fires by itself every 0.2 to 0.3 s, because the detector starts with an empty signal estimate. The trigger near the first beat in the typical corner and the one 51 ms after it in the slow corner are part of this pattern, not proof of a detection. From the second beat on the timing is that of the settled circuit. The detector is therefore ready within 1.7 s; the 3 s ignored in all scores are on the safe side.

**The averages need longer.** F1 compares the last beat interval with its running average. This average starts wrong and corrects itself by roughly 7 to 13 % per beat. From 100 to 160 mV down to 5 mV this takes about 20 to 50 beats (**calculated** from the last beats of each run, not simulated). The first 40 s of answers after power-up should be ignored.

*Limits:* one record; full supply at once, the hardest edge. A slow ramp of the supply did not converge numerically in the fast corner. *Source: `FX/log10/start_tt_101_hard.txt`, `start_ss_101_hard.txt`, `start_ff_101_hard.txt`.*

### 18.4 Real time and simulation time

Table: What is real behaviour and what is simulation method
| Statement | Physical chip | Simulation |
|---|---|---|
| Speed | Continuous, real time | One second of ECG takes about 50 hours for the complete netlist, four runs side by side |
| Whole DS2 | 11 hours of ECG | Would take decades on transistors; hence the model |
| Start | Power is switched on once | Each run starts from prepared node voltages 50 ms before the R peak |
| Quiet time before the beat | Classifier asleep | Simulated without the classifier, then joined |
| MIM capacitor series resistance | 0.1 mΩ, irrelevant | Removed, because rounding errors created false currents of 0.1 pA |
| Convergence shunts | none | 10¹⁸ Ω and similar, checked to carry no relevant current |

### 18.5 Startup of the simulation

The complete runs used stored start values: the front end from its own earlier run at the same time, the classifier from a settled sleeping state. This is legitimate only because the start values are themselves results of simulations. It does not show that the circuit *reaches* this state from power-up. For the front end this is shown separately in Section 18.3.

## Chapter 19. Energy and power

### 19.1 Method

Energy is $E=\int V\,i\,dt$ at the 1.8 V input. Two numbers describe the system:

- $P_0$ = 15.53 nW, the power of everything except the classification, clock and converter losses included. **Measured**: mean of the four typical complete runs of the final netlist v12 (15.42, 15.51, 15.56 and 15.61 nW). The sleeping classifier is part of it (0.15 nW). *Until 30 December this document gave 15.35 nW, from runs of the netlist of 29 December that used the solver option `bypass=1`. That option was found to put false noise on the amplifier outputs (Section 23.15), so those runs are superseded.*
- $E_{cls}$, the energy of one classification above $P_0$.

$$ E_{beat}=P_0\cdot RR+E_{cls} $$

$E_{cls}$ depends on the beat, because larger features and hidden voltages draw more current. A line in the sum of the five class currents predicts it: 5.752 nJ + 0.00947 nJ per µA. It was fitted on 48 DS1 beats on transistors; on 284 DS2 beats its error is 0.13 nJ rms (`FX/energy_v10.py`, `RES/energy_v10.txt`).

### 19.2 Results

The numbers belong to the final weights and the final netlist v12. With the idle power of the superseded runs (15.35 nW) the mean was 19.33 nJ. The netlist of 27 December gave 18.76 nJ (mean) and 17.96 nJ (median) with $P_0$ = 14.75 nW; its front end took 10.7 instead of 11.4 to 11.5 nW, because the detector was not yet able to work in the slow corner.

Table: Energy on DS2, typical corner
| Quantity | Value | Label |
|---|--:|---|
| Mean per annotated beat | 19.47 nJ | Calculated |
| Median | 18.65 nJ | Calculated |
| 1 to 99 % of beats | 13.5 to 33.3 nJ | Calculated |
| Largest (a pause of several seconds) | 100.4 nJ | Calculated |
| Classification, model over all beats | 7.06 nJ mean, 10.48 max | Calculated from fit |
| Classification, 284 transistor runs | 7.00 nJ mean (weighted), 9.68 max | Measured |
| Classification, 4 complete runs, typical | N 6.73 / S 7.12 / V 7.64 / F 7.63 nJ | Measured |
| Recording time | 11.00 hours, 965 µJ in total | Calculated |
| Average power | 24.4 nW | Calculated |

![Energy per beat over all DS2 beats](../figures/energy_per_beat.png)

![Breakdown of the energy of an average beat](../figures/energy_breakdown.png)

Table: Where the energy of an average beat goes (RR 0.80 s)
| Part | Power from | Energy | Share | Label |
|---|---|--:|--:|---|
| Front end at 0.88 V: amplifiers, detector, extractor, reference | 11.45 nW | 9.2 nJ | 47 % | Measured power |
| Converter loss including its clock | 3.93 nW | 3.1 nJ | 16 % | Difference of measured powers |
| Sleeping classifier | 0.15 nW | 0.1 nJ | 1 % | Measured |
| Classification | – | 7.1 nJ | 36 % | Measured and fitted |
| **Sum** | 15.53 nW | **19.5 nJ** | | |

### 19.3 What is and is not included

Table: Accounting check
| Item | Included? | Remark |
|---|---|---|
| Both amplifiers, detector, extractor | Yes | |
| Current reference, detector bias cell | Yes | |
| 0.88 V converter, its clock and start-up branch | Yes | |
| Classifier: conditioning, arrays, decision, sequencer, latches | Yes | |
| Idle time between beats | Yes | Through $P_0\cdot RR$, with the real interval of every beat |
| Beat rate | Yes | Real rhythm of DS2, mean RR 0.7993 s = 75 beats per minute |
| False triggers | Negligible | 126 of 49,558, about 0.3 % more classifications (not added) |
| First 3 s and power-up | **No** | Front end about 55 to 122 nJ in the first 5 s from the internal supply; converter start not included |
| Programming of the ReRAM | **No** | |
| Any receiver of the class lines, radio, display | **No** | |
| Electrode drive, input protection | **No** | Not designed |
| Wiring load beyond estimates | Partly | 152 estimated capacitors |

### 19.4 Checks

- **Beat rate.** At 60 beats per minute the energy is 15.53 + 7.06 = 22.6 nJ per beat, at 120 it is 14.8 nJ (**calculated**). *Energy per beat* therefore looks better for a fast heart, while *power* rises. For comparisons, both numbers and the rate must be given.
- **Consistency.** 965 µJ / 11.00 h = 24.4 nW. 24.36 nW × 0.799 s = 19.5 nJ. Both agree.
- **Goal of 30 nJ.** 2.05 % of beats are above it, all with long intervals. 35.3 % are above 20 nJ.

### 19.5 Corners

Table: Energy in the corners, final blocks
| | Slow, 1.71 V | Typical | Fast, 1.98 V (front end and classifier at 37 °C, converter at 45 °C) |
|---|--:|--:|--:|
| Front end before the converter (measured) | 11.4 to 11.5 nW | 11.4 to 11.5 nW | 17.1 to 17.5 nW |
| Converter, efficiency at the load of its run (measured) | 82.3 % at 11.3 nW | 74.7 % at 10.9 nW | 63.3 % at 23.2 nW |
| Power from the 1.8 V input (calculated) | 13.9 nW | 15.2 nW | about 30.5 nW |
| Classification (measured) | 4.6 to 5.8 nJ | 7.0 nJ mean | 13.1 nJ mean |
| Beat of 0.80 s (calculated) | **about 16 nJ** | **about 19 nJ** | **about 37 nJ** |
| The same with the wiring of the drawing (calculated from Section 28.4) | about 16 nJ | about 20 nJ | **about 40 nJ** |

*The converter runs use the trimmed bias code of each corner. An earlier fast run used the untrimmed code: its clock ran at 2,155 instead of 1,945 Hz. In the fast corner the converter takes about 13 nW for itself, whatever the load; its efficiency at the real load of 17.3 nW is therefore only about 57 %. On 30 December this was checked at 37 °C: 57.2 % at 16.4 nW, own consumption 12.3 nW, clock 1,739 Hz (**measured**).*

**The fast corner misses the goal of 20 to 30 nJ.** On 30 December the project owner accepted this value, because the typical chip is inside the goal. The goal itself is not met in this corner: about 24 nJ come from the front end with its converter alone. This corner combines fast silicon and +10 % supply. A slower converter clock for fast chips was considered. Even if it halved the consumption of the converter, the beat would still need about 32 nJ (schematic) or 35 nJ (drawing) (**estimated**). **No small change brings this corner below 30 nJ.** A supply closer to 1.80 V, faster edges in the delay cells (issue O35) and a slower clock would be needed together. The mean typical chip and the slow chip meet the goal.

With every block at 45 °C the front end takes 19.2 to 19.7 nW and a classification 13.4 nJ (**measured**). With the 13 nW of the converter this gives about 40 nJ per beat of 0.80 s (**calculated**). Slow silicon at 20 °C needs about 14 nJ.

*Source: `FX/log10/conv10_ss4.txt`, `conv10_tt.txt`, `conv10_ff.txt`, `conv12_ff37_13.4.txt`; front-end power from the corner windows.*

### 19.6 Limits of the energy claim

The headline value belongs to the schematic; with the wiring of the drawing a beat needs about 1 nJ more (Section 19.5). No layout extraction of the whole system in one run, no silicon, no leakage statistics. Leakage at higher temperature is modelled by the PDK only. A paper should write: *"simulated energy of 19.5 nJ per beat at the typical corner, from the 1.8 V input, including bias, converter and idle power, excluding start-up"*.
