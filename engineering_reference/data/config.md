| Item | Final value | File or location | Identifier |
| Architecture | Two amplifiers, detector, extractor, 8-64-5 classifier, decision, converter, reference | FX/spice/ecg_system_v12.spice, subcircuit ecg_system | lines 3232–3245 |
| Process | SKY130 BSIM4; ReRAM from the PDK's Verilog-A equation | sky130.lib.spice; NET 1043 | – |
| Supply | 1.8 V external, 879 mV internal | RES/conv_tt.txt | – |
| Operating conditions | tt, 37 °C; ss 37 °C 1.71 V; ff 37 °C 1.98 V (converter 45 °C) | FX/corner.py | – |
| Input | Lead 1 MLII, lead 2 second channel, differential | validation/generate_circuit_feature_cache.py | – |
| Feature set | F1–F8, order at the classifier F1 F4 F2 F5 F6 F3 F7 F8 | FX/fxckt.py, FX/sc.py | – |
| Classifier configuration | 9×64 pairs, 65×5 single, ReLU, 1,477 cells | CL/net.py, FX/clsys.py | – |
| Training configuration | DS1, 50,618 beats, 16 epochs, Adam 0.003, batch 512, seed 42 | FX/train.py | – |
| Test configuration | DS2, 49,579 beats, 11 µV noise, first FIRE | FX/report_all.py | – |
| Netlist of the headline results | 27 December | FX/spice/ecg_system_2026-12-27.spice | SHA-256 35332a625b2a… |
| Current netlist | 30 December, detector v10, two inverters at the start input of the classifier, switches for the delay trim | FX/spice/ecg_system_v12.spice | SHA-256 8c6ed275456f… |
| Netlist of 29 December | Detector v10 | FX/spice/ecg_system_v10.spice | SHA-256 0759833ad61c… |
| Netlist of 28 December | Detector v9 | FX/spice/ecg_system.spice | SHA-256 445c0bc4a642… |
| Model weights | 26 December; all DS2 transistor runs | RES/weights.npz | SHA-256 bc3c52d1… |
| Retrained weights | 28 December; adopted on DS1 | RES/weights_v2.npz | SHA-256 22902d58… |
| Netlist with the retrained weights | 28 December; same circuit, only filament values differ | FX/spice/ecg_system_weights_v2.spice | SHA-256 451951f862e3… |
| Input ranges | final | RES/iface.npz | SHA-256 4418cf30… |
| Detector | v10, 29 December, made from v9 by a script | DET10/build10.py | – |
| Earlier detector copy | v9, 25 December | FX/spice/rpeak_chip_v9_snapshot_2026-12-25.spice | SHA-256 efe5961a… |
| Simulation environment | ngspice 43, Windows 11, Python 3.13, PyTorch | FX/fx.py | – |
| Repository | commit e1cf78f plus uncommitted work of 28 December | git | e1cf78f317ec94ff… |
| Final results | 95.14 % DS2, 93.02 % INCART | RES/scorev2_DS2.txt, RES/incart_tables.txt | – |
