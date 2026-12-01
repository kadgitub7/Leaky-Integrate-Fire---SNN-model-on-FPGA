# R-Peak Detector Project — Foundation Document

## 1. Purpose

Detect every R-peak in the ECG signal with:
- **Sensitivity ≥ 99.5%** across all 48 MIT-BIH records (~110,000 beats)
- **PPV ≥ 99.5%** (minimal false positives)
- **Timing error ≤ 30ms** relative to true R-wave peak (critical for downstream feature extraction: RR intervals, EWMA, amplitude measurements)
- **Fully analog** implementation in SKY130 130nm CMOS at VDD = 0.9V, subthreshold operation
- **Ultra-low power** — target < 5nW total

The R-peak detector is the first processing stage in the ECG classifier frontend.
Every downstream feature (RR interval, EWMA amplitude, ST segment) depends on
its accuracy. A single missed or mis-timed detection cascades errors through
the entire classification pipeline.

## 2. Hard Constraints

| Constraint | Value | Rationale |
|---|---|---|
| Process | SKY130 130nm CMOS (sky130_fd_pr) | Available open PDK |
| Supply | VDD = 0.9V (using 1.8V device models) | Ultra-low power target |
| Operation | Subthreshold throughout | nW-level power |
| MIM cap formula | C_pF = W × L × 2e-3 (scale=1.0u) | SKY130 MIM density |
| Subthreshold slope | n ≈ 1.3, nVt ≈ 34mV at 300K | Measured from SKY130 |
| SPICE options | scale=1.0u method=gear reltol=0.01 gmin=1e-15 | Convergence-proven |
| NFET max L | L ≤ 100 (100µm) | L=200 causes ngspice timeout |
| ECG baseline | ~0.30V, R-peaks 0.35–0.50V | Vpp ~200mV |
| Bias voltage | vbias = 0.40V | Common-mode for OTA inputs |
| Comparator offset | Vos = nVt × ln(W1/W2) | W-mismatch technique |

## 3. Reference: 1.2nW Analog Pan-Tompkins (Güngör, Mercier, Töreyin)

**Published results**: Se = 99.63%, +P = 99.47% on 48 MIT-BIH records (109,518 beats)
**Technology**: 65nm TSMC CMOS, 1V supply, 1.2nW total

### Architecture (what works, proven on silicon)

```
ECG → 2nd-order Gm-C BPF [1-110Hz] → Current-mode Differentiator [fc=152Hz]
    → Translinear Squarer → Leaky MWI [80ms window] → Fixed 100mV threshold
```

### Key design decisions proven by the paper

1. **Wide BPF (1-110Hz)**: Passes full ECG bandwidth. The paper explicitly targets
   battery-operated systems without line noise. Wider bandwidth preserves
   unusual QRS morphologies (wide PVCs, paced beats).

2. **Current-mode differentiator with fc=152Hz**: Transfer function I_diff/V_in = sC/(1+sτ).
   Below 152Hz the output is proportional to dV/dt — true differentiation.
   QRS energy (5-25Hz) sits well below fc, so QRS slopes are faithfully amplified.
   The current output feeds directly into the translinear squarer.

3. **Translinear loop squarer (current-mode)**: I_out ∝ I_in^(κ+1) with subtracting
   current for DC offset removal. Two loops handle positive/negative currents
   with class-B current steering. Operates over large dynamic range due to
   KVL-enforced log compression.

4. **Leaky integrator MWI (80ms, not 150ms)**: Shorter than original Pan-Tompkins
   (150ms) because irregular heartbeats (PVCs) have shorter QRS widths.
   C4 = 0.6pF, Gm4 = 32.8pS → τ = C/Gm = 18.3ms, effective window ~80ms.

5. **Fixed threshold (100mV)**: Eliminates adaptive threshold circuitry.
   Paper shows only 0.05% Se improvement from adaptive threshold on 33 records.
   Power savings: adaptive threshold circuits consume >10× the processor power.

6. **No refractory period circuit**: The paper uses only BPF → diff → square → MWI → threshold.
   No explicit refractory hold. The MWI's leaky integration naturally suppresses
   double detections because the integrator must discharge before re-triggering.

### Paper's failure modes (documented)
- **False negatives**: Low-amplitude QRS (single threshold), negative-only QRS (squaring inaccuracy)
- **False positives**: Tall T-waves, signal ringing
- **Input amplitude dependence**: Optimal range 200-350 mVpp
- **Worst records**: 207 (Se=94.4%, +P=93.95%), 201 (Se=96.89%, +P=95.14%), 119 (Se=99.04%)

## 4. Current Design: v5 Status and Critical Flaws

### Architecture
```
ECG → HPF(5Hz) → LPF(19Hz) → Differentiator → Gilbert Squarer+MWI
    → Noise Gate ← Slow Average → Refractory Hold → Output
```

### Critical Flaws Identified (from engineering review)

**FLAW 1 — Differentiator does NOT differentiate (BLOCKING)**
- Topology: 50pF series cap + OTA (L=20 W=0.42 tail) + 2pF load cap
- OTA tail current ~20pA → gm ≈ 0.6nS
- Corner frequency: fc = gm/(2π×52pF) ≈ 1.8Hz
- QRS band (5-25Hz) is ABOVE fc → output is flat → AC-coupling HPF, not differentiator
- Paper's differentiator: fc = 152Hz → QRS band is BELOW fc → true differentiation
- **Fix**: Raise fc to ≥100Hz. Options: (a) reduce cap, (b) increase gm, (c) both
- With C_diff=5pF (50×50 MIM), C_load=2pF: need gm = 2π×100×7pF ≈ 4.4nS → I_tail ≈ 150pA
- L=8 W=0.42 tail should give ~100-200pA range

**FLAW 2 — Refractory has no feedback inhibition**
- Current circuit: input → inverter → PFET charge → slow NFET discharge → buffers → output
- Problem: noise gate can fire repeatedly during refractory — the refractory hold
  only stretches the output pulse, it does NOT prevent the noise gate from triggering
- Paper approach: NO refractory circuit at all. MWI natural discharge handles it.
- **Fix options**: (a) Remove refractory, rely on MWI discharge time (paper approach),
  (b) Add feedback from hold_cap back to noise gate to inhibit re-triggering

**FLAW 3 — BPF bandwidth too narrow (5-19Hz)**
- Paper uses 1-110Hz (full ECG bandwidth)
- Our 5-19Hz may attenuate unusual QRS morphologies (wide PVCs, paced beats)
- Record 207's PVCs and 108's pacemaker artifacts are most affected
- **Fix**: Widen LPF to ≥100Hz, or remove LPF and let differentiator's fc serve as anti-alias

**FLAW 4 — No R-peak localization**
- Detection timing = MWI threshold crossing, not actual R-wave peak
- Timing error matters for RR interval accuracy and feature extraction
- Paper also lacks explicit localization — relies on MWI peak timing
- **Fix**: Add peak-detection stage after threshold, or use noise gate rising edge
  as timing reference (closer to R-peak than MWI crossing)

**FLAW 5 — DC operating points never verified in simulation**
- All tail currents are estimates from L/W ratios
- Actual currents depend on VT, DIBL, body effect in SKY130
- Must run .op analysis to verify every node

**FLAW 6 — Noise gate margins too thin**
- 3.24mV offset with 0.37mV noise margin at nominal
- Process variation could easily flip detection/non-detection
- Need statistical margin analysis

## 5. Redesign Strategy

### Phase 1: Verify Analog Building Blocks
Run .op and .ac on each subcircuit independently. Verify:
- DC operating points (all tail currents, node voltages)
- AC transfer functions (corner frequencies, gain)
- Transient step/impulse response

### Phase 2: Fix Differentiator (Priority 1)
Redesign to achieve fc ≥ 100Hz:
- Reduce C_diff from 50pF to 5pF (50×50 MIM)
- Adjust tail FET for target gm
- Verify with AC sweep: should show +20dB/decade slope from DC to fc

### Phase 3: Fix BPF Bandwidth
- Raise LPF corner to ≥100Hz or remove it
- Alternative: let differentiator fc serve as the upper band limit
- The paper's 1-110Hz BPF + 152Hz differentiator effectively creates a 1-152Hz passband

### Phase 4: Validate Squarer + MWI Chain
- Verify Gilbert cell I-V transfer with correct differentiator output
- Verify MWI time constant and peak amplitudes
- Establish actual QRS vs noise signal levels

### Phase 5: Establish Noise Gate Margins
- Based on Phase 4 actual signal levels
- Size threshold for robust margin (≥2× noise)
- Consider whether noise gate + slow average is even needed
  (paper uses only fixed 100mV threshold)

### Phase 6: Decide Refractory Strategy
- If MWI discharge time is sufficient (paper proves it is), remove refractory
- Otherwise add feedback inhibition

### Phase 7: Full MIT-BIH Evaluation
- Run all 48 records
- Target: Se ≥ 99.5%, +P ≥ 99.5%

## 6. Available Resources

- **Paper**: 1.2nW analog Pan-Tompkins (Güngör et al.) — full text extracted
- **SKY130 PDK**: sky130_fd_pr models (NFET/PFET 01v8, MIM caps)
- **ngspice**: SPICE simulator with .op, .ac, .tran, wrdata
- **MIT-BIH database**: via wfdb Python package, all 48 records
- **Test harness**: scratchpad/test_v5_mitbih.py — automated testing on MIT-BIH
- **Analysis scripts**: Peak analysis, missed-beat analysis
- **v5 baseline**: Working (partially) circuit with known performance numbers
