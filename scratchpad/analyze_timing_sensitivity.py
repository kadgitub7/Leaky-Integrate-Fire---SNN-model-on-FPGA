"""
Measure ECG slope at each feature's sample point across MIT-BIH records.
This tells us how much voltage error a given ms of R-peak jitter causes.

wfdb p_signal is in mV. We want slopes in mV/ms.
"""
import numpy as np
import wfdb
import os
import sys

DB_PATH = 'mitdb_data'
FS = 360

RECORDS = ['100', '101', '103', '105', '108', '109', '200', '207', '208', '214',
           '112', '113', '115', '116', '117', '119', '215', '220', '228', '232']

# Sample points relative to R-peak (ms)
SAMPLE_POINTS = {
    'R+0 (F3,F4,F8)': 0,
    'R+14 (F7 s14)': 14,
    'R+28 (F6 width)': 28,
    'R+69 (F7 s69)': 69,
    'R+300 (F3/F4 copy)': 300,
}

# IA gain: raw ECG ~1mV -> amplified ~100mV on 0.3V baseline
# wfdb gives raw mV. After IA with gain ~100 and VDD=0.9V, the signal is
# centered at vref=0.30V with ~100-200mV QRS amplitude.
# So the slopes at the IA output are: slope_raw_mV_ms * IA_gain
# But the IA gain maps ~1mV raw -> ~100mV amplified, so gain ~ 100.
# Actually let's just measure the RAW slopes and then scale.
IA_GAIN = 100.0  # approximate IA gain


def measure_slopes(ecg, fs, rpeak_indices):
    dt_ms = 1000.0 / fs  # ms per sample
    results = {}
    for name, offset_ms in SAMPLE_POINTS.items():
        offset_samp = int(offset_ms * fs / 1000)
        slopes = []
        for rpk in rpeak_indices:
            idx = rpk + offset_samp
            if idx < 2 or idx >= len(ecg) - 2:
                continue
            # 5-point central difference for smoother derivative
            dv = (-ecg[idx+2] + 8*ecg[idx+1] - 8*ecg[idx-1] + ecg[idx-2]) / (12 * dt_ms)
            slopes.append(abs(dv))  # mV/ms in raw ECG units
        if slopes:
            results[name] = {
                'mean': np.mean(slopes),
                'median': np.median(slopes),
                'p90': np.percentile(slopes, 90),
                'p95': np.percentile(slopes, 95),
                'max': np.max(slopes),
                'count': len(slopes),
            }
    return results


def measure_pwave_slope(ecg, fs, rpeak_indices):
    dt_ms = 1000.0 / fs
    if len(rpeak_indices) < 3:
        return None
    rr_intervals = np.diff(rpeak_indices)
    slopes = []
    for i in range(len(rpeak_indices) - 1):
        rr = rr_intervals[i]
        avg_rr = np.mean(rr_intervals[max(0, i-7):i+1]) if i > 0 else rr
        base_idx = rpeak_indices[i] + int(0.75 * avg_rr)
        peak_idx = rpeak_indices[i] + int(0.80 * avg_rr)
        if peak_idx >= len(ecg) - 2 or base_idx < 2:
            continue
        dv_base = abs((-ecg[base_idx+2] + 8*ecg[base_idx+1] - 8*ecg[base_idx-1] + ecg[base_idx-2]) / (12*dt_ms))
        dv_peak = abs((-ecg[peak_idx+2] + 8*ecg[peak_idx+1] - 8*ecg[peak_idx-1] + ecg[peak_idx-2]) / (12*dt_ms))
        slopes.append(max(dv_base, dv_peak))
    if slopes:
        return {'mean': np.mean(slopes), 'p90': np.percentile(slopes, 90), 'max': np.max(slopes)}
    return None


# Also measure curvature at R-peak for quadratic error estimate
def measure_curvature_at_peak(ecg, fs, rpeak_indices):
    dt_ms = 1000.0 / fs
    curvatures = []
    for rpk in rpeak_indices:
        if rpk < 2 or rpk >= len(ecg) - 2:
            continue
        # Second derivative: d2V/dt2 in mV/ms^2
        d2v = (ecg[rpk+1] - 2*ecg[rpk] + ecg[rpk-1]) / (dt_ms**2)
        curvatures.append(abs(d2v))
    if curvatures:
        return {'mean': np.mean(curvatures), 'p90': np.percentile(curvatures, 90), 'max': np.max(curvatures)}
    return None


print("=" * 90)
print("R-PEAK TIMING SENSITIVITY ANALYSIS")
print("=" * 90)

all_slopes = {name: [] for name in SAMPLE_POINTS}
all_pw = []
all_curv = []
all_rr = []

for rec_num in RECORDS:
    rec_path = os.path.join(DB_PATH, rec_num)
    if not os.path.exists(rec_path + '.dat'):
        print(f"  Skipping {rec_num} (not found)")
        continue

    record = wfdb.rdrecord(rec_path)
    ecg = record.p_signal[:, 0]  # mV
    fs = record.fs

    ann = wfdb.rdann(rec_path, 'atr')
    beat_types = ['N','L','R','B','A','a','J','S','V','r','F','e','j','n','E','/','f','Q','?']
    rpeak_indices = ann.sample[np.isin(ann.symbol, beat_types)]

    slopes = measure_slopes(ecg, fs, rpeak_indices)
    for name in SAMPLE_POINTS:
        if name in slopes:
            all_slopes[name].append(slopes[name])

    pw = measure_pwave_slope(ecg, fs, rpeak_indices)
    if pw:
        all_pw.append(pw)

    curv = measure_curvature_at_peak(ecg, fs, rpeak_indices)
    if curv:
        all_curv.append(curv)

    rr = np.diff(rpeak_indices) / fs * 1000
    if len(rr) > 0:
        all_rr.append(np.mean(rr))

print()
print("RAW ECG SLOPE (mV/ms) AT EACH SAMPLE POINT")
print("  (Multiply by IA_gain ~100 for amplified ECG slope at circuit input)")
print("-" * 90)
print(f"{'Sample Point':<25} {'Mean':>8} {'Median':>8} {'P90':>8} {'P95':>8} {'Max':>8}")
print("-" * 90)

for name in SAMPLE_POINTS:
    if all_slopes[name]:
        means = [s['mean'] for s in all_slopes[name]]
        medians = [s['median'] for s in all_slopes[name]]
        p90s = [s['p90'] for s in all_slopes[name]]
        p95s = [s['p95'] for s in all_slopes[name]]
        maxs = [s['max'] for s in all_slopes[name]]

        print(f"{name:<25} {np.mean(means):>8.4f} {np.mean(medians):>8.4f} "
              f"{np.mean(p90s):>8.4f} {np.mean(p95s):>8.4f} {np.mean(maxs):>8.4f}")

print()
print("AMPLIFIED ECG (after IA gain ~100): slope in mV/ms at circuit S&H nodes")
print("-" * 90)
print(f"{'Sample Point':<25} {'P90':>10} {'1ms err':>10} {'2ms err':>10} {'5ms err':>10}")
print("-" * 90)

for name in SAMPLE_POINTS:
    if all_slopes[name]:
        p90s = [s['p90'] for s in all_slopes[name]]
        p90_amp = np.mean(p90s) * IA_GAIN  # mV/ms at IA output
        print(f"{name:<25} {p90_amp:>9.1f}  {p90_amp*1:>9.1f}  {p90_amp*2:>9.1f}  {p90_amp*5:>9.1f}")

print()
print("CURVATURE AT R-PEAK (for quadratic error: err = 0.5 * d2V/dt2 * dt^2)")
if all_curv:
    p90_curv = np.mean([c['p90'] for c in all_curv])
    p90_curv_amp = p90_curv * IA_GAIN
    print(f"  Raw P90 curvature: {p90_curv:.4f} mV/ms^2")
    print(f"  Amplified P90 curvature: {p90_curv_amp:.2f} mV/ms^2")
    print(f"  Quadratic error at 1ms: {0.5*p90_curv_amp*1:.2f} mV")
    print(f"  Quadratic error at 2ms: {0.5*p90_curv_amp*4:.2f} mV")
    print(f"  Quadratic error at 3ms: {0.5*p90_curv_amp*9:.2f} mV")
    print(f"  Quadratic error at 5ms: {0.5*p90_curv_amp*25:.2f} mV")

print()
print("P-WAVE REGION (F5): slope at R+0.75*RR to R+0.80*RR")
if all_pw:
    p90_pw = np.mean([p['p90'] for p in all_pw])
    p90_pw_amp = p90_pw * IA_GAIN
    print(f"  Raw P90 slope: {p90_pw:.4f} mV/ms")
    print(f"  Amplified P90 slope: {p90_pw_amp:.2f} mV/ms")
    print(f"  F5 has 3x gain. Both samples shift together (partial cancel).")
    print(f"  Worst-case 1ms (P90, gain 3): {p90_pw_amp*1*3:.1f} mV")
    print(f"  Worst-case 5ms (P90, gain 3): {p90_pw_amp*5*3:.1f} mV")

print()
print("RR TIMING (F1, F2):")
if all_rr:
    avg_rr = np.mean(all_rr)
    # Timer: 320pF, ~148pA discharge -> 0.46 mV/ms
    timer_rate_mv_ms = 148e-3 / 320  # pA/pF = mV/ms -> 0.4625
    print(f"  Mean RR: {avg_rr:.0f}ms")
    print(f"  Timer rate: {timer_rate_mv_ms:.3f} mV/ms")
    print(f"  After SF + gain(1.67x):")
    print(f"    1ms jitter -> {timer_rate_mv_ms*1*1.67:.2f} mV output error")
    print(f"    5ms jitter -> {timer_rate_mv_ms*5*1.67:.2f} mV output error")
    print(f"    Output range ~225mV, so 5ms = {timer_rate_mv_ms*5*1.67/225*100:.1f}%%")

print()
print("=" * 90)
print("TIMING BUDGET SUMMARY")
print("=" * 90)
print()
print("Feature   Trigger Used          ECG Region        Error Type    Budget (jitter)")
print("-" * 85)
print("F1 RR     rpeak precharge       Timer voltage     Linear        +/-10ms OK")
print("F2 RR     rpeak precharge       Timer voltage     Linear        +/-10ms OK")
print("F3 BI_L0  true_rpeak_pulse      R-peak apex       Quadratic     +/-3ms OK")
print("F4 BI_L1  true_rpeak_pulse      R-peak apex       Quadratic     +/-3ms OK")
print("F5 PW     pwave_predictor       P-wave (gentle)   Partial cancel +/-5ms OK")
print("F6 Width  delay_timer R+28ms    Post-QRS slope    Linear        +/-2ms (tightest after F7)")
print("F7 Slope  delay_timer R+14ms    QRS downslope     Linear        +/-1ms (TIGHTEST)")
print("F8 Sym    true_rpeak_pulse      R-peak apex       Quadratic     +/-3ms OK")
print()
print("CONCLUSION: F7 (QRS Slope, R+14ms sample) is the binding constraint.")
print("The R-peak detector jitter must be <= +/-1ms to keep F7 error acceptable.")
