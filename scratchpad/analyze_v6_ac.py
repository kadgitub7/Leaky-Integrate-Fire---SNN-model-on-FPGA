# -*- coding: utf-8 -*-
"""Compare v5 and v6 AC transfer functions."""
import numpy as np
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def load_wrdata_ac(path):
    data = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('*'): continue
            parts = line.split()
            try: data.append([float(x) for x in parts])
            except ValueError: continue
    data = np.array(data)
    n = (len(data) // 2) * 2
    data = data[:n]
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
print("V5 vs V6 AC COMPARISON")
print("=" * 70)

for ver, prefix in [("V5", "_ac"), ("V6", "_v6_ac")]:
    print(f"\n{'='*35} {ver} {'='*35}")

    for name, suffix, is_hpf in [
        ("HPF", "_hpf.txt", True),
        ("BPF (HPF+LPF)", "_bpf.txt", False),
        ("After Differentiator", "_diff.txt", True),
    ]:
        path = f"{prefix}{suffix}"
        try:
            freq, mag = load_wrdata_ac(path)
        except:
            print(f"  {name}: MISSING")
            continue

        f3db, ref = find_3db(freq, mag, hpf=is_hpf)
        fc_str = f"{f3db:.1f}Hz" if f3db else "N/A"

        print(f"\n  {name}: fc={fc_str}, peak={ref:.4f}")

        for f_check in [1, 2, 5, 10, 15, 25, 50, 100, 200]:
            idx = np.argmin(np.abs(freq - f_check))
            if idx < len(mag) and ref > 0:
                gain_db = 20*np.log10(mag[idx]/ref)
                print(f"    {f_check:>5}Hz: {mag[idx]:.6f} ({gain_db:+.1f}dB)")

print("\n" + "=" * 70)
print("V6 DIFFERENTIATOR SLOPE VERIFICATION")
print("=" * 70)

# Compute differentiator-only response by dividing diff by bpf
try:
    freq_b, mag_b = load_wrdata_ac("_v6_ac_bpf.txt")
    freq_d, mag_d = load_wrdata_ac("_v6_ac_diff.txt")

    print("\n  Differentiator isolated gain (diff_out / bpf_out):")
    freqs_check = [1, 2, 5, 10, 15, 20, 25, 50, 100, 200, 500]
    gains = {}
    for f in freqs_check:
        idx_b = np.argmin(np.abs(freq_b - f))
        idx_d = np.argmin(np.abs(freq_d - f))
        if mag_b[idx_b] > 1e-10:
            g = mag_d[idx_d] / mag_b[idx_b]
            gains[f] = g
            print(f"    {f:>5}Hz: {g:.4f}")

    print(f"\n  Slope ratios (ideal = frequency ratio for differentiator):")
    pairs = [(1,2), (2,5), (5,10), (10,25), (25,50), (50,100), (100,200)]
    for f1, f2 in pairs:
        if f1 in gains and f2 in gains and gains[f1] > 0:
            ratio = gains[f2] / gains[f1]
            ideal = f2 / f1
            status = "OK" if abs(ratio/ideal - 1) < 0.3 else "FLAT" if ratio < ideal*0.5 else "?"
            print(f"    {f1:>5} -> {f2:>5}Hz: {ratio:.2f}x (ideal {ideal:.1f}x) [{status}]")

    # Find where it goes flat (fc of differentiator)
    for i in range(len(freqs_check)-1):
        f1, f2 = freqs_check[i], freqs_check[i+1]
        if f1 in gains and f2 in gains and gains[f1] > 0:
            ratio = gains[f2] / gains[f1]
            ideal = f2 / f1
            if ratio < ideal * 0.5:
                print(f"\n  Differentiator fc estimate: ~{f1}-{f2}Hz (slope breaks down)")
                break

except Exception as e:
    print(f"  ERROR: {e}")
    import traceback; traceback.print_exc()
