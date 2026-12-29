# Part V. ReRAM and analog neural network

## Chapter 12. ReRAM fundamentals

### 12.1 What it is

Resistive random-access memory (ReRAM) is a thin oxide between two metal electrodes. A high voltage once creates a conducting path of oxygen vacancies, the **filament** (*forming*). A voltage of one polarity lengthens the filament towards the electrode (*set*: conductance rises). The other polarity dissolves its tip (*reset*: conductance falls). The filament stays when the voltage is removed: the memory is **non-volatile**.

### 12.2 Conductance as a weight

At small voltage a cell behaves like a conductor, $I=G\,V$. If $V$ is an input and $G$ a stored weight, $I$ is their product. Different filament lengths give different $G$, so a cell stores more than one bit. In this design a weight is a continuous value between 1 and 40 µS, or an *unformed* cell with 0.1 µS for "zero".

### 12.3 Limits of real devices

Table: Non-ideal properties and their treatment here
| Property | Meaning | In this project |
|---|---|---|
| Programming accuracy | Pulses reach a target only within a tolerance | Assumed to be handled by program-and-verify; residual spread modelled |
| Relaxation | Conductance moves in the first seconds to hours after programming | Modelled as Gaussian, 3.87 µS (σ), taken from another process |
| Retention | Slow loss over months | Not modelled |
| Endurance | Limited number of write cycles | Irrelevant: weights are written once or rarely |
| Read disturb | Reading slowly changes the state | Simulated on one cell with the PDK's dynamic equations: below 2·10⁻⁸ % per second at 0.15 V and 50 °C (`CL/results/reram.txt`) |
| Random telegraph noise | Conductance jumps between levels | Not modelled |
| Forming yield | Some cells cannot be formed, or are stuck | Stuck cells simulated, Section 17.3 |

### 12.4 SKY130 ReRAM

SkyWater's open PDK contains a ReRAM library (`sky130_fd_pr_reram`) with a Verilog-A model of the cell. It describes a filament between 3.3 and 4.9 nm long in an oxide of 5 nm. Its documentation refers to the compact model of Jiang et al. [13].

- **The model is behavioural.** It is a set of equations, not a circuit.
- Didin et al. have measured and modelled analog behaviour of ReRAM cells in this process [9]. **Their data were not used here**; comparing with them is the most useful next step for the device model.
- Whether today's foundry cell has the parameters of this library is **unverified**.

## Chapter 13. 1T1R cell

![One cell: ReRAM device in series with its access transistor](../figures/ckt_cell.png)

### 13.1 Why a transistor is needed

Without a transistor every cell is always connected. Programming one cell would disturb its row and column, and currents would find **sneak paths** through neighbours. The access transistor isolates the cells and limits the current while the filament forms. During computation all transistors of the array are on.

### 13.2 The cell in the netlist

Table: Cell parameters
| Item | Value | Source |
|---|---|---|
| Access transistor | `nfet_g5v0d10v5`, 5 V device, 3/0.5 µm | `NET:1040` |
| On-resistance | 1.62 kΩ (**measured**, `CL/t_reram.py`) | `CL/net.py` |
| ReRAM equation | $I=6.14\cdot10^{-5}\,e^{-(5-T_f)/0.2751}\,\sinh(V/0.43)$ | `NET:800` |
| State variable | $T_f$ in nm, one constant per cell | netlist parameter |
| Conductance range used | 1 to 40 µS formed, 0.1 µS unformed | `CL/net.py` |

```
.subckt cell row col g Tf=3.3
Xa row g mid 0 sky130_fd_pr__nfet_g5v0d10v5 w=3u l=0.5u
Xr mid col rram Tf={Tf}
.ends
.subckt rram te be Tf=3.3
B1 te be I=6.14e-05*exp(-(5-Tf)/0.2751)*sinh(max(-8,min(8,v(te,be)/0.43)))
.ends
```

This is **the only behavioural line of the netlist**. In the original Verilog-A model the filament thickness changes with voltage and time. Here it is fixed. This was justified by a separate test of one cell with the full dynamic equations (`CL/t_prog.py`, `CL/results/reram.txt`, **measured**): the fixed equation agrees with the PDK equation within 0.011 %, and reading at 0.15 V changes the conductance by less than 2·10⁻⁸ % per second. Ten years at 75 beats per minute are 1,183 s of reading. *The system netlist itself therefore cannot show forming, programming, drift or disturbance.*

**Small-signal conductance.** For small $V$ $\sinh(V/0.43)\approx V/0.43$, so $G_0=I_0/0.43$. With the transistor in series, $G=G_0/(1+G_0R_{on})$. At 40 µS the transistor takes $40\,\mu\text{S}\cdot1.62\,\text{k}\Omega=6.5$ % of the voltage.

**Nonlinearity.** At 150 mV, $\sinh(x)/x$ with $x=0.35$ is 1.020: the current is 2 % larger than linear (**calculated**). The model contains it to the fifth order. Above about 250 mV, which only neuron outputs reach, this is wrong: the access transistor weakens as the row rises, and the measured current falls below the model (Section 22.8).

### 13.3 Modes

- **Read/compute:** simulated.
- **Set and reset of one cell:** simulated with the dynamic PDK model. The gate voltage of the access transistor sets the conductance reached (table).
- **Forming, verify, and all drivers:** the circuits are **not designed**. Voltages of 2.4 to 3.3 V, decoders and a verify amplifier are needed. The 5 V access transistor was chosen because a 1.8 V device would not survive them.

Table: Programming one cell through its 3/0.5 µm access transistor (dynamic PDK model)
| Set: gate / bit line | Conductance after set | Reset: gate / source line | Conductance after reset |
|---|--:|---|--:|
| 1.7 / 2.4 V | 99.3 µS | 2.5 / 2.6 V | 99.3 µS (reset fails) |
| 1.7 / 2.4 V | 99.3 µS | 3.3 / 3.0 V | 38.5 µS |
| 1.3 / 2.4 V | 32.3 µS | 3.3 / 3.3 V | 27.6 µS |
| 1.1 / 2.4 V | 10.7 µS | 3.3 / 2.6 V | 0.33 µS |
| 1.0 / 2.4 V | 4.2 µS | 3.3 / 2.8 V | 0.32 µS |

*Source: `CL/results/reram.txt`.* The table shows that strongly formed cells are hard to reset through this transistor. Weights should therefore be approached from below, by raising the gate voltage in steps.

## Chapter 14. Crossbar mathematics

### 14.1 Dot product

Ohm: each cell gives $I_{ij}=G_{ij}(V_i-V_{col,j})$. Kirchhoff: currents on a wire add. If all columns are held at a constant voltage $V_{CM}$ and inputs are measured from it, $v_i=V_i-V_{CM}$, then

$$ I_j=\sum_{i=1}^{N}G_{ij}\,v_i $$

This is one element of a matrix-vector product. A crossbar computes all $j$ at the same time.

### 14.2 Negative weights

Conductance cannot be negative. The design drives every input twice, once with $+v$ and once with $-v$:

$$ I_j=\sum_i\left(G^+_{ij}-G^-_{ij}\right)v_i $$

Only one cell of each pair is formed. The other stays unformed. This saves programming and energy and puts the subtraction into the wires.

![Row pair for one feature. The bias of the neuron comes from a ninth pair with constant voltage](../figures/ckt_crossbar.png)

**Sign convention.** The amplifiers invert twice, so it is easy to get wrong. Current is counted as flowing *out of* the neuron input into the array. The cell for a positive weight sits on the row that goes *down* when the feature rises (`rn`), the cell for a negative weight on the row that goes up (`rp`).

### 14.3 Worked example

A column has three weights. All voltages are relative to $V_{CM}$.

Table: Worked example of one neuron
| Input | $x$ | Row voltage $v=37.5\,\text{mV}\cdot x$ | Weight cell | Current |
|---|--:|--:|--:|--:|
| 1 | +2 | 75 mV | $G^+$ = 20 µS | +1.50 µA |
| 2 | −1 | −37.5 mV | $G^+$ = 10 µS | −0.375 µA |
| 3 | +1 | 37.5 mV | $G^-$ = 8 µS | −0.30 µA |
| Sum | | | | **+0.825 µA** |

The neuron converts it with 40 kΩ: $0.825\,\mu\text{A}\cdot40\,\text{k}\Omega=33$ mV above $V_{CM}$. With a negative sum it would stay at $V_{CM}$: that is the ReLU.

## Chapter 15. The analog classifier

### 15.1 Structure

![Network with its real sizes](../figures/mlp.png)

![Signal flow of one classification](../figures/classifier_flow.png)

Table: Layers
| | Layer 1 | Layer 2 |
|---|---|---|
| Size | 9 inputs (8 features + bias) × 64 neurons | 65 inputs (64 + bias) × 5 classes |
| Weights | 576 signed | 325, zero or positive |
| Cells | 1,152 (two per weight) | 325 |
| Formed cells | 558, mean 11.9 µS | 257, mean 11.8 µS |
| Input voltage | ±150 mV around 0.302 V | 0 to at most 750 mV above it |
| Output | rectified voltage, 40 kΩ | current per class |
| Activation | ReLU (output cannot go below $V_{CM}$, upper limit about 0.75 V above it) | none; largest current wins |

*Source: `REF/data/weights_facts.json`, `CL/net.py`.*

**Is it really 8–64–5?** Yes: eight features, 64 hidden neurons, five outputs, each layer with a bias. The old draft's 1,664 cells assumed a differential second layer. The built network has **1,477 cells**.

**Why the second layer needs no negative weights.** The class is decided by *differences* between currents. Adding the same constant to all five weights of a hidden neuron changes all currents equally and not the winner. Therefore each row can be shifted until its smallest weight is zero. This halves the cells. A drawback: the common current gives no information and costs energy.

### 15.2 Equations

$$ h_j=\min\left(0.75,\;R_f\,\max(0,I_j)\right),\quad R_f=40\ \text{k}\Omega $$

$$ I_k=\sum_{j=1}^{64}G^{(2)}_{jk}h_j+G^{(2)}_{65,k}\cdot0.15\ \text{V},\qquad \text{class}=\arg\max_k I_k $$

![Conductances of the formed cells](../figures/reram_cells.png)

### 15.3 Precision

Weights are not quantised. The smallest formed value is 1 µS, the largest 40 µS. With a spread of 3.87 µS per cell the *effective* precision is about $\log_2(40/3.87)\approx3.4$ bits (**calculated**), so storing finer values would be pointless, and a network trained with this noise does not rely on them.

### 15.4 Interfaces

- **Front end → classifier:** charge on capacitors, Section 2.2.
- **Classifier → outside:** five lines at 0 or 1.8 V. One is high after the first beat. The answer stays until the next beat replaces it.

## Chapter 16. Crossbar support circuits

### 16.1 Input stage

Each feature drives gates only. A row driver (`rowdrv`, `NET:803`) is an inverting amplifier: pair 100/1 µm, tail 8/1, class-AB-like output 12/0.5 (P) and 8/0.5 (N). It compares the feature with the level that a resistor string derives from the reference. Two of them make $+v$ and $-v$. All resistors are high-resistance poly in units of 50 kΩ.

**A special problem** is that the feature capacitors hold only 1 to 8 pF. When the input transistors of a powered-down amplifier wake up, their channels take charge. The first version moved the features by 35 to 75 mV. Smaller input pairs and dummy PFETs that move in the opposite direction reduced the effect to the values of Section 7.4.

### 16.2 Neuron

![Neuron: amplifier with 40 kΩ feedback and a one-sided output](../figures/ckt_neuron.png)

`neuron` (`NET:836`) keeps the column at $V_{CM}$ and turns its current into a voltage. The output PFET can only pull up. When the column current has the wrong sign, the output stays at $V_{CM}$. So the ReLU costs no extra device. The pair is 32/1 µm, the feedback resistor 40 kΩ, the compensation 100 fF. 64 copies exist.

### 16.3 Output stage and decision

![Decision circuit for one class](../figures/ckt_wta.png)

`sink` (`NET:865`) holds each output column at $V_{CM}$ and copies its current 2:1. `wta` compares the five copies. It follows the winner-take-all principle of Lazzaro et al. [14]: all branches share one node and one tail current. The class with the largest current takes the tail; the others lose it. Inverters and a priority chain V–S–F–Q–N turn this into exactly one high line. The priority matters only for exact ties.

### 16.4 Reference and bias of the classifier

- `biasgen` (`NET:882`): constant-gm bias with a poly resistor.
- `vcmbuf`: holds $V_{CM}$ = 0.302 V against the return current of the arrays.
- **Hold capacitor (28 December):** `Xsvr`, `Xcvr` (4.7 pF) and `Xduv` keep the reference `vcm` of the front end as charge during the classification. Reference and features now see the same kind of kick at wake-up. Section 23.13.

### 16.5 Sequence

Table: Sequencer (`seq`, `NET:995`)
| Step | Time after `go` | Action |
|---|---|---|
| 1 | 0 | Set enable, power gate (PFET 1000/0.15 µm) opens |
| 2 | about 0 to 2.5 µs | Amplifiers settle, RC delay runs |
| 3 | 2.55 µs | Strobe: five latches store the decision |
| 4 | 2.67 µs | Enable falls, supply switched off; latches stay powered |

![Answer lines and supply current of the classifier in the complete netlist](../figures/wave_answer.png)

The energy is $E=\int 1.8\,\text{V}\cdot i\,dt=6.6$ to $8.2$ nJ, that is about 1.4 mA for 2.7 µs.

## Chapter 17. ReRAM non-idealities

### 17.1 What was simulated and what is only discussed

Table: Non-ideal effects
| Effect | Treatment | Result |
|---|---|---|
| Conductance spread | Gaussian, 3.87 µS per formed cell, in training (×1.3), in ten chips (×1) | Part of the 93.93 % mean, 94.48 % with the retrained weights |
| Nonlinear I–V | sinh in netlist and model | Trained in |
| Access resistance | 1.62 kΩ in series | Trained in |
| Unformed cells | 0.1 µS leakage | Trained in |
| Amplifier offsets, mirror errors | From Pelgrom coefficients 5.5 and 7.4 mV·µm | In training and chips |
| Stuck cells | Monte Carlo in the model, repeated with the final weights | 17.3 |
| Global conductance loss | Scaling in the model | 17.3 |
| Wire resistance (IR drop) | Calculated for every cell from the drawn arrays | 17.4: at most 5.5 mV, 2 of 3,000 decisions change |
| Wire capacitance | Assumed 500 fF per row; extracted 52 to 55 fF | Uncritical |
| Read disturb | One cell, dynamic PDK model | Negligible |
| Programming | One cell set and reset, dynamic PDK model; drivers **not designed** | Open |
| Drift | Uneven loss of conductance in the model | 17.2: up to 60 % loss costs 0.4 points |
| Retention over time, temperature of the ReRAM, RTN | **Discussed only** | Open |
| Transistor and resistor noise of the classifier | Noise simulation of every block, then all DS1 beats | 17.5: 0.12 % of the decisions flip |

### 17.2 Origin of the spread

3.87 µS is the largest standard deviation after relaxation that Wan et al. measured on NeuRRAM, a 130 nm chip with one-transistor ReRAM cells [8]. SkyWater's cells may be better or worse. For comparison, a SKY130 array described by Bloomer et al. was programmed to 20 and 70 µS with about ±10 µS (their preprint). This is the largest single risk of the classifier, so the effect of a larger spread was calculated.

Table: Effect of the conductance spread (refitted model, weights of 28 December, 6,000 random DS1 beats, 20 chips per line, all other chip errors on, modelled)
| Spread, 1 σ | Accuracy, mean (SD) | Worst chip | S recall, range | V recall, mean and range |
|--:|--:|--:|--:|--:|
| 0 µS | 96.06 % (0.10) | 95.82 % | 7 to 21 % | 88 %, 82 to 93 % |
| **3.87 µS (assumed)** | **95.77 % (0.29)** | 95.12 % | 2 to 31 % | 85 %, 69 to 94 % |
| 6 µS | 95.38 % (0.57) | 93.75 % | 0 to 36 % | 81 %, 51 to 95 % |
| 8 µS | 94.83 % (0.83) | 92.98 % | 0 to 49 % | 76 %, 41 to 95 % |
| 10 µS | 93.78 % (1.25) | 91.35 % | 0 to 66 % | 70 %, 25 to 96 % |
| 14 µS | 85.78 % (13.8) | 46.23 % | 0 to 90 % | 57 %, 6 to 99 % |

*Source: `FX/t_spread.py`, `RES/spread_v2.txt`. Training patients: read the differences, not the absolute values.* **Up to about 6 µS the chip works with a small loss. At 10 µS the mean loses 2 points and V recall becomes a matter of luck; at 14 µS some chips fail.** If the figure of Bloomer et al. is one standard deviation, the present design does not cover it without calibration or retraining with a larger spread.

Uneven drift is much less harmful. If every formed cell loses its own random share between 0 and 20, 40 or 60 % of its conductance, the mean is 95.72, 95.62 and 95.35 %.

### 17.3 Tolerance

Table: Accuracy with disturbed arrays and inputs (refitted classifier model, weights of 28 December, 6,000 random DS1 beats, all normal chip errors on, 12 chips per line, modelled), %
| Disturbance | Mean | Worst chip |
|---|--:|--:|
| As designed | 95.70 | 95.07 |
| 0.5 / 1 / 2.5 % of the cells stuck open | 95.62 / 95.51 / 95.56 | 95.05 / 94.23 / 94.63 |
| 0.5 / 1 / 2.5 % of the cells stuck at 40 µS | 95.42 / 95.25 / **94.45** | 93.72 / 92.22 / **90.05** |
| All conductances 10 / 20 / 30 % lower | 95.68 / 95.65 / 95.63 | 95.03 / 94.95 / 94.87 |
| Random feature error, 2 / 5 / 10 % of the range | 95.68 / 95.30 / 91.86 | 95.12 / 94.23 / 87.45 |
| Fixed feature offset, 2 / 5 / 10 % of the range | 95.70 / 95.42 / 91.37 | 95.20 / 93.67 / **66.82** |
| Gain error of the features, 2 / 5 / 10 % | 95.67 / 95.67 / 95.63 | 94.98 / 94.88 / 94.88 |

*Source: `FX/t_robust2.py`, `RES/robust2_cells_v2.txt`, `RES/robust2_features_v2.txt`. These are training patients: the table shows tolerance, not test accuracy.* Differences below about 0.3 points are not significant.

**What it says.** Open cells, a common loss of conductance and gain errors hardly matter. **Cells stuck at high conductance do.** A common loss is harmless because it scales all currents and leaves their order unchanged. Feature errors are uncritical up to about 5 % of the range (5 to 29 mV, depending on the channel) and become harmful at 10 %. An earlier version of this table (23 December, `CL/results/robust_*.txt`) led to the same conclusions; there stuck cells had 60 µS, and 2.5 % of them cost more (87.45 %). The values here stop at 40 µS because the cell was measured only up to that value.

### 17.4 Array size and wire resistance

9 × 64 (two polarities) and 65 × 5 are small arrays. The voltage drop in their wires was calculated from the drawn layout: rows of layer 1 on metal 2 (2.3 µm wide), columns on metal 1 (0.32 µm wide), 0.125 Ω per square. End to end this is 4.2 Ω per row, 23 Ω per column of layer 1 and 84 Ω per column of layer 2. For each of 3,000 DS1 beats the drop at every single cell was calculated from the cell currents and subtracted from its voltage.

Table: Effect of the wire resistance (calculated from the layout geometry, weights of 28 December)
| Case | Largest drop, row / column / layer-2 column | Change of the class currents, common part removed | Decisions changed |
|---|---|--:|--:|
| Wires as drawn | 0.27 / 0.29 / 5.5 mV | 0.43 µA rms | 2 of 3,000 |
| Three times the length | 0.81 / 0.85 / 15.6 mV | 1.21 µA rms | 7 of 3,000 |
| As drawn, 500 squares more in every wire | 8.3 / 1.4 / 12.6 mV | 1.44 µA rms | 4 of 3,000 |

The accuracy on these beats does not change (96.27 to 96.33 %). The arrays are therefore small enough. Almost all of the effect comes from the five long columns of layer 2, 217 µm on narrow metal 1; making them wider or using a second metal costs nothing and should be done in the next layout pass. **Not included:** contact and via resistance, and the wires between the blocks, which are not routed yet; the last line of the table is a margin for them. *Source: `FX/t_wirer.py`, `RES/wirer_v2.txt`.*

### 17.5 Noise of the classifier

Every kind of block was simulated with its real load at its working point (ngspice noise analysis, typical corner, 37 °C, 1 Hz to 1 GHz, thermal and flicker noise).

Table: Noise of the classifier blocks (**measured** in simulation)
| Block | Noise, rms | For comparison |
|---|--:|---|
| Input channels, difference of the row pair | 0.27 to 0.42 mV | rows swing ±150 mV |
| Neuron output, column 50 / 100 / 175 µS | 0.62 / 0.72 / 0.87 mV | a 2 mV offset gives 5.9 / 9.8 / 15.6 mV |
| Class current copy | 0.26 µA | 5 % of the decisions have a margin below about 8 µA |
| Reference buffer | 0.04 mV | common to all neurons |

Fresh noise of this size was then drawn for all 50,618 DS1 beats, for both rows of every channel, all neurons and all class currents; the thermal noise of the ReRAM cells was added. The class currents move by 0.25 µA rms. **0.12 % of the decisions flip**, only those with a margin below 5 µA, and the accuracy stays the same (96.13 against 96.13 to 96.14 % of the triggered beats). With four times the noise 0.44 % flip. Noise is about ten times smaller than the offsets and does not limit this classifier.

**Not included:** noise of the decision circuit itself, of the timers and followers in the front end, and random telegraph noise of the cells. *Source: `FX/t_noise.py`, `RES/noise_mc_v2.txt`.*
