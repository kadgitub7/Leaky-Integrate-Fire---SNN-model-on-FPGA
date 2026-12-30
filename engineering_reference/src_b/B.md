# System architecture

This is the short architecture reference. Section numbers in brackets refer to Deliverable A.

## 1. What the system does

Input: 1.8 V and two differential ECG leads. Output: one of five lines (N, S, V, F, Q) goes high for every heartbeat, about 125 ms after the R peak. No signal is converted to a number. Everything is simulated in SKY130; there is no silicon.

![Complete system](../figures/system_block.png)

Table: Key figures (typical corner, simulated)
| Quantity | Value |
|---|---|
| Accuracy on DS2, circuit model | 95.17 % (49,579 beats) |
| Recall N / S / V / F, refitted model | 98.2 / 51.7 / 88.2 / 17.5 % (old model 98.9 / 36.4 / 86.8 / 18.8) |
| Ten simulated chips, refitted model | 93.93 % mean, 92.98 % worst (old model 94.42 and 93.63) |
| Retrained weights (28 December) | 95.14 % nominal, 95.19 % estimated from 286 transistor beats, 94.48 % chip mean, 93.69 % worst; recall N/S/V/F 98.97 / 33.97 / 86.87 / 18.56 % |
| Energy, power | 18.8 nJ per beat, 23.5 nW |
| Devices | 3,554 transistors, 1,477 ReRAM cells |

## 2. Subsystems

{{X:TRUTH}}

## 3. Signal flow and timing

1. Amplifiers and high-pass follow both leads continuously. A ring of ten capacitors stores the last 237 ms of lead 1.
2. The detector raises FIRE about 3 ms after the R peak.
3. Interval, amplitudes and stored P wave are captured at once; further samples follow at 14, 60 and 120 ms.
4. `go` rises. The classifier powers up, computes, stores its answer after 2.55 µs and powers down.

![Sampling sequence](../figures/sampling_timing.png)

## 4. Interfaces

{{X:IFACE}}

## 5. Front end

![Front end](../figures/frontend_block.png)

Every feature is a voltage difference made on one floating capacitor: top plate released, bottom plate moved from the old to the new value [9.6]. The interval is a voltage ramp of 178 mV per second. All delays are $t=C v_b/I$.

{{X:FEATURES}}

## 6. Classifier

![Classifier](../figures/classifier_flow.png)

Layer 1: nine row pairs × 64 columns, signed weights on two cells. The neuron holds its column at 0.302 V and gives $h=\min(0.75,\,R_f\max(0,I))$ above it. Layer 2: 65 × 5 cells, positive weights only. The largest class current wins.

## 7. Supply and bias

A switched-capacitor converter makes 879 mV from 1.8 V at 74.7 % efficiency. One reference of 95 pA sets all currents and times of the front end. It needs a 4-bit trim in process corners. The bits can be stored in ReRAM pairs (simulated); how a tester finds the right code is only proposed.

![Energy of an average beat](../figures/energy_breakdown.png)

## 8. Limits of this architecture

- Two of three S beats and four of five F beats are missed with the adopted (retrained) weights.
- In the fast corner (1.98 V) a beat costs about 37 nJ, more than the goal of 30 nJ.
- The ReRAM is the PDK's equation. The programming circuit is simulated, its cells are drawn, but it is not assembled; forming is not modelled.
- The core is drawn and wired, but pads, the programming circuit and signoff are missing. The design is not ready for fabrication.
