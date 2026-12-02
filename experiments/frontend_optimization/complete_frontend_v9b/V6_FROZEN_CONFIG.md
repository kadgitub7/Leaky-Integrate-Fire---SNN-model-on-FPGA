# V6 Frozen Configuration — Baseline Reference

**Version**: V6-nominal
**Date frozen**: 2026-12-01
**Status**: Baseline for full MIT-BIH evaluation (M2)

## File Checksums
| File | SHA-256 |
|------|---------|
| rpeak_detector_v6.spice | `97b8f4f915898be8968c9d9bec5147f5f5e5fc629cc93364b473e3f31b62b208` |
| sky130_minimal.lib.spice | `b6a3e97c2141f461de9d3eb662d1cc2945df8e507bdd2c80cc677c6bfb2315b1` |

## Simulation Environment
- **Simulator**: ngspice (C:\Spice64\bin\ngspice.exe, build 2024-07-13)
- **PDK**: SKY130 130nm CMOS (sky130_fd_pr 1.8V devices operated at 0.9V)
- **SPICE options**: `scale=1.0u method=gear reltol=0.01 gmin=1e-15`
- **Timestep**: 0.1ms (`.tran 0.1m`)

## Supply and Bias
| Parameter | Value |
|-----------|-------|
| VDD | 0.9V |
| VSS | 0.0V |
| vbias | 0.40V |

## Signal Chain Parameters
| Stage | Key Component | Value | Function |
|-------|--------------|-------|----------|
| HPF | C_ac (MIM) | 200pF (316x316) | AC coupling |
| HPF | OTA tail | L=100 W=0.42 | fc ~2Hz |
| LPF | C_out (MIM) | 32pF (126x126) | Integration cap |
| LPF | OTA tail | L=4 W=0.84 | fc ~110Hz |
| Differentiator | C_diff (MIM) | 50pF (158x158) | Coupling cap |
| Differentiator | C_load (MIM) | 2pF (32x32) | Load cap |
| Differentiator | OTA tail | L=20 W=0.42 | fc ~34Hz |
| Gilbert cell | Lower pair | L=4 W=2 | Squarer input |
| Gilbert cell | Tail | L=20 W=0.42 | Bias current |
| MWI | C_mwi (MIM) | 10pF (71x71) | Integration cap |
| MWI | Discharge tail | L=50 W=0.42 | tau ~68ms |
| Slow average | C_avg (MIM) | 100pF (224x224) | Averaging cap |
| Slow average | OTA tail | L=100 W=0.42 | tau ~1.5s |

## Threshold Configuration
| Parameter | Value |
|-----------|-------|
| Type | Fixed (MWI > vbias + Vos) |
| Vos | 5mV (W-mismatch: nVt × ln(2.32/2.0)) |
| W_ref (vbias side) | 2.32 |
| W_mwi (MWI side) | 2.0 |
| Comparator tail | L=8 W=0.42 |
| Effective threshold | 0.405V |

## Refractory Hold
| Parameter | Value |
|-----------|-------|
| Fast pull-up PFET | L=0.5 W=4 |
| Hold cap (MIM) | 10pF (71x71) |
| Discharge OTA tail | L=100 W=0.42 |
| Estimated refractory | ~180ms |

## Initial Conditions
```
.ic v(v_hpf)=0.40
.ic v(v_bpf)=0.40
.ic v(diff_out)=0.40
.ic v(mwi_out)=0.40
.ic v(slow_avg)=0.40
```

## ECG Input Normalization
| Parameter | Value |
|-----------|-------|
| Baseline voltage | 0.30V |
| Peak-to-peak scale | 0.200V |
| Mapping | min→0.30V, max→0.50V |

## Evaluation Parameters
| Parameter | Value |
|-----------|-------|
| Settling time | 2.0s |
| QRS matching tolerance | 150ms |
| Detection threshold | rpeak_out > 0.45V rising edge |
| Beat annotation types | N,L,R,B,A,a,J,S,V,r,F,e,j,n,E,/,f,Q,? |

## Preliminary Results (10s, 48 records)
- Se: 99.79%, PPV: 99.18%, F1: 0.995
- 44/48 records pass at >=99.5% Se AND PPV
- Pending: full-length (30-min) evaluation across all 48 records
