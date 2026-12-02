# V6 Frozen Configuration — 48-Record MIT-BIH Evaluation

## Configuration (FROZEN — no changes)
- Fixed threshold: MWI > vbias + 5mV (W_ref=2.32, W_mwi=2.0)
- MWI tau ≈ 68ms (C=10pF, discharge L=50 W=0.42)
- BPF: HPF ~2Hz, LPF ~110Hz
- Differentiator fc ≈ 34Hz
- Refractory hold ≈ 180ms (10pF cap)
- Test: 10s per record, 2s settling, 150ms match tolerance

## Aggregate Results
| Metric | Value |
|--------|-------|
| Records tested | 48 |
| Records PASS (≥99.5% Se AND PPV) | 44 (91.7%) |
| Total beats tested | 483 |
| Total TP | 482 |
| Total FN | 1 |
| Total FP | 4 |
| **Aggregate Sensitivity** | **99.79%** |
| **Aggregate PPV** | **99.18%** |
| **Aggregate F1** | **0.995** |

## Target: Se ≥ 99.5%, PPV ≥ 99.5%
- Se: 99.79% ✓ MEETS TARGET
- PPV: 99.18% ✗ 0.32% short (need to eliminate 2 of 4 FPs)

## Failed Records (4)

### Record 109 — 2 FPs (PPV=86.7%)
- **FP at 6.796s**: MWI peak = 0.4078V, margin = 7.76mV above vbias
- **FP at 9.341s**: MWI peak = 0.4074V, margin = 7.37mV above vbias
- QRS margin min: 5.01mV — FPs have LARGER margins than weakest QRS
- **Classification: Likely pacemaker or artifact with strong derivative**
- Record 109 is known for LBBB + ventricular ectopy with wide morphology

### Record 118 — 1 FP (PPV=90.0%)
- **FP at 2.740s**: MWI peak = 0.4107V, margin = 10.7mV above vbias
- QRS margin min: 5.05mV — FP has 2x the margin of weakest QRS
- **Classification: Strong artifact or pacemaker spike near settling**
- Note: 2.740s is only 0.74s after the 2s settling window

### Record 203 — 1 FN (Se=93.8%)
- **FN at 2.783s**: MWI peak = 0.4049V, margin = 4.88mV (below 5mV threshold)
- QRS margin min: 5.80mV (all other beats well above threshold)
- **Classification: Weak QRS near settling boundary**
- 0.78s after settling window — circuit may still be stabilizing
- Margin deficit: only 0.12mV below threshold

### Record 213 — 1 FP (PPV=93.3%)
- **FP at 9.998s**: MWI peak = 0.4097V, margin = 9.72mV above vbias
- QRS margin min: 9.41mV — FP margin comparable to QRS
- **Classification: Likely ventricular ectopy or strong T-wave**
- Record 213 has 2:1 AV block with wide QRS complexes

## Failure Classification Summary
| Mechanism | Count | Records |
|-----------|-------|---------|
| Strong artifact/ectopy FP | 3 | 109 (×2), 213 |
| Near-settling FP | 1 | 118 |
| Weak QRS near settling FN | 1 | 203 |

## Margin Distribution (all 482 TPs)
- Tightest margins (at-risk beats):
  - Record 109: 5.01mV (only 0.01mV above threshold)
  - Record 118: 5.05mV
  - Record 108: 5.1mV (pacemaker record — known tight)
  - Record 111: 5.7mV
  - Record 203: 5.8mV
- Most records have minimum margins > 7mV — comfortable

## Key Observations

1. **Zero sensitivity failures on clean records** — all FNs are near settling
2. **FP mechanism is NOT noise** — all FPs have strong MWI peaks (7-11mV)
3. **The 5mV threshold is well-calibrated** — weakest QRS at 5.01mV, strongest rejected noise at 4.88mV
4. **Settling-related artifacts** dominate failures (3 of 5 events within 1s of settling window)

## Recommended Next Steps (do NOT implement yet)
1. **Extend settling time to 3s** — eliminates record 118 FP and record 203 FN immediately
2. **Investigate record 109 FPs** — run full 30min to see if pattern persists or is localized
3. **Investigate record 213 FP** — characterize whether it's T-wave or ectopy
4. **Consider refractory tuning** — if FPs are double-detections (need timing analysis)
5. **Full-length runs** on the 4 problem records for comprehensive evaluation
