| Subcircuit | Equation | Tests | Section |
| fe9 | $G=(C_{in}/C_f)/(1+(C_{in}/C_f+1+C_p/C_f)/A)$ | `FX/t_fe.py`, `FX/fitamp2.py`, `LAY/t_pex.py fe` | 9.3 |
| fe2 | same | `FX/fe2.py`, `LAY/t_pex.py fe2` | 9.4 |
| bias9 | Diode string in weak inversion | Detector runs | 11.1 |
| rpeak_detector_v10 | Gate $e>v_{th}$, then change of slope sign | `DET/16_all_records.py` (v9 behaviour), `DET10/`, `FX/t_trig.py`, `FX/t_ripple.py` | 11 |
| fdly | $t=C v_b/I$ | `FX/t_fx.py`, `LAY/t_pex.py dly` | 9.9 |
| fdff | Two latches, rising edge | `FX/t_ring.py`, `FX/t_race.py` | 9.10 |
| fsw | Resistance of a CMOS switch | `FX/t_leak.py` | 9.8 |
| fsws | As `fsw`; low-threshold PFET 0.42/1 µm, so that the switch still conducts at 830 mV | `FX/t_sw.py`, corner windows | 9, 11.5 |
| fswl | Low-threshold NFET | `FX/t_lvt.py` | 9.10 |
| ftsw | Switch with charge compensation | `FX/t_fx.py` | 9.6 |
| fxcore | $\Delta v=(v_{new}-v_{old})C/(C+C_{par})$ | `FX/t_fx.py`, `FX/cmp_mc.py`, `FX/e2e.py`, `FX/cmp_sys.py` | 9.5–9.10 |
| halver | $V_{out}\approx V_{in}/2-I/(4 C f)$ | `FX/t_conv.py`, `FX/t_div.py`, `FX/full.py` | 9.11 |
| iref9 | Oguey reference, no resistor | `FX/t_refcode.py`, `FX/t_code2.py`, `FX/t_refset.py` | 9.11 |
| rram | $I=I_0\sinh(V/0.43)$ | `CL/t_reram.py`, `CL/t_prog.py` | 13.2 |
| cell | $G=G_0/(1+G_0R_{on})$ | `CL/t_reram.py` | 13.2 |
| rowdrv | $v_{row}=V_{CM}\pm k(f-c)$ | `CL/t_amp.py`, `CL/t_full.py` | 16.1 |
| buf8 | Unity gain, gate input only | `FX/t_if.py`, `FX/t_kick.py` | 16.1 |
| buf16 | same | same | 16.1 |
| rect | $\max$ of the feature and its reference | `CL/t_rect.py` | 16.1 |
| neuron | $h=\min(0.75,R_f\max(0,I))$ | `CL/t_amp.py`, `CL/t_full.py` | 16.2 |
| sink | Column held at $V_{CM}$, copy 2:1 | `CL/t_sink.py`, `CL/t_blocks.py` | 16.3 |
| vcmbuf | Unity gain | `CL/t_full.py` | 16.4 |
| biasgen | Constant transconductance | `CL/t_blocks.py` | 16.4 |
| wta | Largest of five currents | `CL/t_wta.py`, `LAY/t_cls.py` | 16.3 |
| latch | Stores while strobe is low | `CL/t_latch.py` | 16.5 |
| seq | $t=2RC$ delay, then strobe | `CL/t_seq.py`, `CL/t_sys.py` | 16.5 |
| classifier | All of the above | `FX/clsfast.py`, `FX/est.py` | 15, 16 |
| ecg_system | Complete chain | `FX/mono.py`, `FX/anamono.py` | 18, 22.5 |
