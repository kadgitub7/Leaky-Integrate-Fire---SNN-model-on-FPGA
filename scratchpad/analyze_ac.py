# -*- coding: utf-8 -*-
"""Analyze AC transfer functions from ngspice wrdata output."""
import numpy as np
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def load_wrdata_ac(path):
    """Load ngspice wrdata AC output (interleaved real/imag)."""
    data = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('*'): continue
            parts = line.split()
            try: data.append([float(x) for x in parts])
            except ValueError: continue
    data = np.array(data)
    n = len(data)
    n_even = (n // 2) * 2
    data = data[:n_even]
    freq = data[::2, 0]
    real_part = data[::2, 1]
    imag_part = data[1::2, 1]
    mag = np.sqrt(real_part**2 + imag_part**2)
    return freq, mag

def find_3db(freq, mag, hpf=False):
    if hpf:
        ref = np.max(mag)
    else:
        ref = np.mean(mag[:5])
    target = ref / np.sqrt(2)

    if hpf:
        for i in range(len(freq)-1):
            if mag[i] < target and mag[i+1] >= target:
                f_interp = freq[i] + (freq[i+1]-freq[i]) * (target-mag[i])/(mag[i+1]-mag[i])
                return f_interp, ref
    else:
        for i in range(len(freq)-1):
            if mag[i] >= target and mag[i+1] < target:
                f_interp = freq[i] + (freq[i+1]-freq[i]) * (mag[i]-target)/(mag[i]-mag[i+1])
                return f_interp, ref
    return None, ref

print("=" * 70)
print("AC TRANSFER FUNCTION ANALYSIS - R-Peak Detector v5 Blocks")
print("=" * 70)

for name, path, is_hpf in [
    ("HPF (Stage 1)", "_ac_hpf.txt", True),
    ("LPF (after HPF, Stage 2)", "_ac_bpf.txt", False),
    ("Differentiator (Stage 3)", "_ac_diff.txt", True),
]:
    print(f"\n--- {name} ---")
    try:
        freq, mag = load_wrdata_ac(path)
    except Exception as e:
        print(f"  ERROR loading: {e}")
        continue

    f3db, ref = find_3db(freq, mag, hpf=is_hpf)

    print(f"  Passband gain (ref): {ref:.6f}")
    if f3db:
        print(f"  -3dB frequency: {f3db:.2f} Hz")
    else:
        print(f"  -3dB frequency: NOT FOUND in range")

    for f_check in [0.5, 1, 2, 5, 10, 15, 19, 25, 50, 100, 500, 1000]:
        idx = np.argmin(np.abs(freq - f_check))
        if idx < len(mag) and ref > 0:
            gain_db = 20*np.log10(mag[idx]/ref)
            print(f"  Gain at {f_check:>6.1f}Hz: {mag[idx]:.6f} ({gain_db:+.1f} dB)")

print("\n" + "=" * 70)
print("DIFFERENTIATOR SLOPE ANALYSIS (CRITICAL)")
print("=" * 70)
try:
    freq, mag = load_wrdata_ac("_ac_diff.txt")

    freqs_check = [0.5, 1, 2, 5, 10, 25, 50, 100, 200, 500, 1000]
    gains = {}
    for f in freqs_check:
        idx = np.argmin(np.abs(freq - f))
        gains[f] = mag[idx]
        print(f"  Gain at {f:>6.0f}Hz: {mag[idx]:.6f}")

    print(f"\n  Gain ratios (true differentiator = frequency ratio):")
    pairs = [(0.5, 1), (1, 5), (5, 10), (10, 25), (25, 100), (100, 500)]
    for f1, f2 in pairs:
        if gains[f1] > 0:
            ratio = gains[f2] / gains[f1]
            ideal = f2 / f1
            print(f"  {f1:>5.0f} -> {f2:>5.0f}Hz: {ratio:.2f}x (ideal: {ideal:.1f}x)")

    if gains[5] > 0 and gains[10] > 0:
        ratio_5_10 = gains[10] / gains[5]
        if ratio_5_10 < 1.5:
            print(f"\n  >>> CONFIRMED: Differentiator is FLAT in QRS band (5-25Hz)")
            print(f"  >>> Gain ratio 5->10Hz = {ratio_5_10:.2f}x (should be 2.0x for differentiator)")
            print(f"  >>> This is an AC-coupling HPF, NOT a true differentiator")
            # Estimate actual corner frequency
            for i in range(len(freq)-1):
                slope = (mag[i+1] - mag[i]) / (freq[i+1] - freq[i]) if freq[i+1] > freq[i] else 0
                if mag[i] > 0.5 * np.max(mag) and slope/mag[i] < 0.001:
                    print(f"  >>> Estimated fc (where flat begins): ~{freq[i]:.1f}Hz")
                    break
        else:
            print(f"\n  Differentiator shows proper slope in QRS band")

except Exception as e:
    print(f"  ERROR: {e}")
    import traceback; traceback.print_exc()

print("\n" + "=" * 70)
print("BPF Combined Response (HPF -> LPF cascade)")
print("=" * 70)
try:
    freq_h, mag_h = load_wrdata_ac("_ac_hpf.txt")
    freq_l, mag_l = load_wrdata_ac("_ac_bpf.txt")

    ref_h = np.max(mag_h)
    ref_l = np.mean(mag_l[:5])

    for f_check in [0.5, 1, 2, 5, 10, 15, 19, 25, 50, 100]:
        idx_h = np.argmin(np.abs(freq_h - f_check))
        idx_l = np.argmin(np.abs(freq_l - f_check))
        h_db = 20*np.log10(mag_h[idx_h]/ref_h) if ref_h > 0 else 0
        l_db = 20*np.log10(mag_l[idx_l]/ref_l) if ref_l > 0 else 0
        combined_db = h_db + l_db
        print(f"  At {f_check:>5.1f}Hz: HPF={h_db:+.1f}dB  BPF(cascade)={l_db:+.1f}dB")
except Exception as e:
    print(f"  ERROR: {e}")
