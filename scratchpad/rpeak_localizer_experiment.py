"""
R-Peak Localizer Experiment

Compares timing accuracy of different localization methods using
existing V6 SPICE waveform data (10s, 48 records).

Methods:
  Baseline: V6 MWI threshold crossing (existing rpeak_out)
  Test 1:   diff_out positive-to-negative zero crossing (pos R-wave peak)
  Test 2:   diff_out negative-to-positive zero crossing (neg R-wave trough)
  Test 3:   ecg_in local maximum near V6 detection
  Test 4:   ecg_in largest absolute extremum near V6 detection
  Test 5:   ecg_in qualified extremum (V6 opens search window)

For each: mean, median, std, p95, max timing error, % within 5ms and 10ms.
"""
import numpy as np
import os
import sys
import json

sys.path.insert(0, 'scratchpad')

DB_PATH = 'mitdb_data'
FS = 360
SETTLE_S = 2.0
QRS_MATCH_TOL_S = 0.150
VBIAS = 0.40

ALL_RECORDS = [
    '100','101','102','103','104','105','106','107','108','109',
    '111','112','113','114','115','116','117','118','119',
    '121','122','123','124',
    '200','201','202','203','205','207','208','209','210',
    '212','213','214','215','217','219','220','221','222','223',
    '228','230','231','232','233','234'
]

BEAT_TYPES = {'N','L','R','B','A','a','J','S','V','r',
              'F','e','j','n','E','/','f','Q','?'}


def parse_wrdata(data_file):
    if not os.path.exists(data_file):
        return None
    data = []
    with open(data_file, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('*') or line.startswith('#'):
                continue
            parts = line.split()
            try:
                vals = [float(x) for x in parts]
                data.append(vals)
            except ValueError:
                continue
    if not data:
        return None
    return np.array(data)


def find_v6_detections(data):
    """Find V6 threshold crossing times (baseline method)."""
    time = data[:, 0]
    rpeak = data[:, 3]
    dets = []
    was_high = rpeak[0] > 0.45
    for i in range(1, len(rpeak)):
        is_high = rpeak[i] > 0.45
        if is_high and not was_high:
            dets.append(i)
        was_high = is_high
    return [i for i in dets if time[i] > SETTLE_S]


def method_baseline(data, det_indices):
    """Baseline: V6 detection time as-is."""
    return [(i, data[i, 0]) for i in det_indices]


def method_diff_zero_cross_pos_to_neg(data, det_indices):
    """Test 1: diff_out crosses vbias going downward (positive R-peak)."""
    time = data[:, 0]
    diff = data[:, 11]
    results = []
    for det_idx in det_indices:
        # Search forward from detection for diff crossing vbias downward
        # (derivative goes from positive to negative = peak of ECG)
        search_start = max(0, det_idx - 100)  # look back 10ms too
        search_end = min(len(diff), det_idx + 300)  # up to 30ms forward
        best_cross = None
        for i in range(search_start, search_end - 1):
            if diff[i] > VBIAS and diff[i+1] <= VBIAS:
                best_cross = i
                # Take the first one after (or near) detection
                if i >= det_idx - 50:
                    break
        if best_cross is not None:
            results.append((best_cross, time[best_cross]))
        else:
            results.append((det_idx, time[det_idx]))
    return results


def method_diff_zero_cross_neg_to_pos(data, det_indices):
    """Test 2: diff_out crosses vbias going upward (negative R-trough)."""
    time = data[:, 0]
    diff = data[:, 11]
    results = []
    for det_idx in det_indices:
        search_start = max(0, det_idx - 100)
        search_end = min(len(diff), det_idx + 300)
        best_cross = None
        for i in range(search_start, search_end - 1):
            if diff[i] < VBIAS and diff[i+1] >= VBIAS:
                best_cross = i
                if i >= det_idx - 50:
                    break
        if best_cross is not None:
            results.append((best_cross, time[best_cross]))
        else:
            results.append((det_idx, time[det_idx]))
    return results


def method_ecg_local_max(data, det_indices):
    """Test 3: ECG local maximum in ±25ms window around V6 detection."""
    time = data[:, 0]
    ecg = data[:, 1]
    results = []
    for det_idx in det_indices:
        # Search ±25ms (250 samples at 0.1ms step)
        lo = max(0, det_idx - 250)
        hi = min(len(ecg), det_idx + 250)
        peak_idx = lo + np.argmax(ecg[lo:hi])
        results.append((peak_idx, time[peak_idx]))
    return results


def method_ecg_abs_extremum(data, det_indices):
    """Test 4: Largest absolute ECG deviation from baseline in ±25ms window."""
    time = data[:, 0]
    ecg = data[:, 1]
    ecg_baseline = np.median(ecg)
    results = []
    for det_idx in det_indices:
        lo = max(0, det_idx - 250)
        hi = min(len(ecg), det_idx + 250)
        abs_dev = np.abs(ecg[lo:hi] - ecg_baseline)
        peak_idx = lo + np.argmax(abs_dev)
        results.append((peak_idx, time[peak_idx]))
    return results


def method_qualified_extremum(data, det_indices):
    """Test 5: V6 opens search window, find ECG peak within it.

    Uses MWI > threshold to define the QRS active period,
    then finds the ECG maximum within that window extended by ±10ms.
    """
    time = data[:, 0]
    ecg = data[:, 1]
    mwi = data[:, 5]
    threshold = VBIAS + 0.005
    results = []
    for det_idx in det_indices:
        # Find MWI active window: where MWI > threshold around detection
        lo = det_idx
        while lo > 0 and mwi[lo] > threshold:
            lo -= 1
        hi = det_idx
        while hi < len(mwi) - 1 and mwi[hi] > threshold:
            hi += 1
        # Extend by ±100 samples (10ms)
        lo = max(0, lo - 100)
        hi = min(len(ecg), hi + 100)
        peak_idx = lo + np.argmax(ecg[lo:hi])
        results.append((peak_idx, time[peak_idx]))
    return results


def match_and_score(method_results, ann_times, method_name):
    """Match method outputs to annotations and compute timing stats."""
    det_times = [t for _, t in method_results]

    ref_matched = {}
    offsets_ms = []
    for di, dt in enumerate(det_times):
        best_dist, best_ri = float('inf'), -1
        for ri, rt in enumerate(ann_times):
            if ri in ref_matched:
                continue
            dist = abs(dt - rt)
            if dist < best_dist:
                best_dist, best_ri = dist, ri
        if best_ri >= 0 and best_dist <= QRS_MATCH_TOL_S:
            ref_matched[best_ri] = di
            offsets_ms.append((dt - ann_times[best_ri]) * 1000.0)

    if not offsets_ms:
        return None

    off = np.array(offsets_ms)
    abs_off = np.abs(off)
    return {
        'method': method_name,
        'n_matched': len(offsets_ms),
        'mean_ms': round(float(off.mean()), 2),
        'median_ms': round(float(np.median(off)), 2),
        'std_ms': round(float(off.std()), 2),
        'p95_abs_ms': round(float(np.percentile(abs_off, 95)), 2),
        'max_abs_ms': round(float(abs_off.max()), 2),
        'within_5ms': round(float(np.mean(abs_off <= 5.0)) * 100, 1),
        'within_10ms': round(float(np.mean(abs_off <= 10.0)) * 100, 1),
    }


def run_experiment():
    import wfdb

    methods = [
        ('Baseline (V6)', method_baseline),
        ('T1: diff zero-cross +/-', method_diff_zero_cross_pos_to_neg),
        ('T2: diff zero-cross -/+', method_diff_zero_cross_neg_to_pos),
        ('T3: ECG local max', method_ecg_local_max),
        ('T4: ECG abs extremum', method_ecg_abs_extremum),
        ('T5: Qualified extremum', method_qualified_extremum),
    ]

    # Aggregate stats across all records
    all_offsets = {name: [] for name, _ in methods}
    per_record = []

    for rec_id in ALL_RECORDS:
        data_file = f'scratchpad/_v6_data_{rec_id}.txt'
        data = parse_wrdata(data_file)
        if data is None:
            continue

        ann = wfdb.rdann(os.path.join(DB_PATH, rec_id), 'atr')
        n_samples = int(10.0 * FS)
        ann_times = [s / FS for s, sym in zip(ann.sample, ann.symbol)
                     if s < n_samples and sym in BEAT_TYPES and s / FS > SETTLE_S]

        if not ann_times:
            continue

        det_indices = find_v6_detections(data)
        if not det_indices:
            continue

        rec_results = {'record': rec_id}
        for name, method_fn in methods:
            results = method_fn(data, det_indices)
            score = match_and_score(results, ann_times, name)
            if score:
                rec_results[name] = score
                # Collect per-beat offsets
                det_times = [t for _, t in results]
                ref_matched = {}
                for di, dt in enumerate(det_times):
                    best_dist, best_ri = float('inf'), -1
                    for ri, rt in enumerate(ann_times):
                        if ri in ref_matched:
                            continue
                        dist = abs(dt - rt)
                        if dist < best_dist:
                            best_dist, best_ri = dist, ri
                    if best_ri >= 0 and best_dist <= QRS_MATCH_TOL_S:
                        ref_matched[best_ri] = di
                        all_offsets[name].append((dt - ann_times[best_ri]) * 1000.0)

        per_record.append(rec_results)

    # Print aggregate results
    print("=" * 100)
    print("R-PEAK LOCALIZER EXPERIMENT — AGGREGATE RESULTS (48 records, 10s each)")
    print("=" * 100)
    print(f"{'Method':<28} {'N':>5} {'Mean':>7} {'Med':>6} {'Std':>6} "
          f"{'P95':>6} {'Max':>6} {'<5ms':>6} {'<10ms':>6}")
    print("-" * 100)

    for name, _ in methods:
        offs = np.array(all_offsets[name])
        if len(offs) == 0:
            continue
        abs_offs = np.abs(offs)
        print(f"{name:<28} {len(offs):>5} {offs.mean():>+7.2f} "
              f"{np.median(offs):>+6.2f} {offs.std():>6.2f} "
              f"{np.percentile(abs_offs, 95):>6.1f} {abs_offs.max():>6.1f} "
              f"{np.mean(abs_offs <= 5.0)*100:>5.1f}% "
              f"{np.mean(abs_offs <= 10.0)*100:>5.1f}%")

    # Print per-record detail for the best candidates
    print("\n" + "=" * 100)
    print("PER-RECORD COMPARISON: Baseline vs Best Candidates")
    print("=" * 100)
    print(f"{'Rec':>5}  {'--- Baseline ---':^22}  {'--- T1: diff +/- ---':^22}  "
          f"{'--- T3: ECG max ---':^22}  {'--- T5: Qualified ---':^22}")
    print(f"{'':>5}  {'mean':>7} {'std':>5} {'<5ms':>6}  {'mean':>7} {'std':>5} {'<5ms':>6}  "
          f"{'mean':>7} {'std':>5} {'<5ms':>6}  {'mean':>7} {'std':>5} {'<5ms':>6}")
    print("-" * 100)

    for rec in per_record:
        rid = rec['record']
        cols = []
        for mname in ['Baseline (V6)', 'T1: diff zero-cross +/-',
                       'T3: ECG local max', 'T5: Qualified extremum']:
            if mname in rec:
                s = rec[mname]
                cols.append(f"{s['mean_ms']:>+7.1f} {s['std_ms']:>5.1f} {s['within_5ms']:>5.1f}%")
            else:
                cols.append(f"{'N/A':>7} {'':>5} {'':>6}")
        print(f"{rid:>5}  {'  '.join(cols)}")

    # Save full results
    out_path = 'scratchpad/v6_results/localizer_experiment.json'
    os.makedirs('scratchpad/v6_results', exist_ok=True)

    agg = {}
    for name, _ in methods:
        offs = np.array(all_offsets[name])
        if len(offs) > 0:
            abs_offs = np.abs(offs)
            agg[name] = {
                'n_beats': len(offs),
                'mean_ms': round(float(offs.mean()), 2),
                'median_ms': round(float(np.median(offs)), 2),
                'std_ms': round(float(offs.std()), 2),
                'p95_abs_ms': round(float(np.percentile(abs_offs, 95)), 2),
                'max_abs_ms': round(float(abs_offs.max()), 2),
                'within_5ms_pct': round(float(np.mean(abs_offs <= 5.0)) * 100, 1),
                'within_10ms_pct': round(float(np.mean(abs_offs <= 10.0)) * 100, 1),
            }

    with open(out_path, 'w') as f:
        json.dump({'aggregate': agg, 'per_record': per_record}, f, indent=2)
    print(f"\nFull results saved to {out_path}")


if __name__ == '__main__':
    run_experiment()
