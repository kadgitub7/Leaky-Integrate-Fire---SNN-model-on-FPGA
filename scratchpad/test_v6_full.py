"""
V6 Full-Length MIT-BIH Evaluation (M2)

Runs complete (~30 min) MIT-BIH recordings through frozen V6 detector.
Captures all metrics per the validation specification.

Usage:
  python scratchpad/test_v6_full.py --records 100       # single record
  python scratchpad/test_v6_full.py --full               # all 48 records
  python scratchpad/test_v6_full.py --duration 60        # custom duration
"""
import numpy as np
import subprocess
import os
import sys
import argparse
import json
import time as time_mod

sys.path.insert(0, 'scratchpad')

DB_PATH = 'mitdb_data'
FS = 360
QRS_MATCH_TOL_S = 0.150
RPEAK_MATCH_TOL_S = 0.050

NGSPICE = r'C:\Spice64\bin\ngspice.exe'
SKY130_LIB = 'C:/Users/kadhi/OneDrive/Desktop/amux/verilogLearning/Leaky-Integrate-Fire---SNN-model-on-FPGA/experiments/frontend_optimization/ngspice_frontend/sky130_minimal.lib.spice'
CIRCUIT_FILE = 'C:/Users/kadhi/OneDrive/Desktop/amux/verilogLearning/Leaky-Integrate-Fire---SNN-model-on-FPGA/experiments/frontend_optimization/complete_frontend_v9b/rpeak_detector_v6.spice'
OUT_DIR = 'scratchpad'
RESULTS_DIR = 'scratchpad/v6_full_results'
DIAG_DIR = 'scratchpad/v6_full_results/diagnostics'

VBIAS = 0.40
VBASE = 0.30
SETTLE_S = 2.0
END_MARGIN_S = 1.0
THRESHOLD_V = VBIAS + 0.005  # 0.405V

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


def format_pwl(times, voltages, max_per_line=8):
    lines = []
    buf = []
    for t, v in zip(times, voltages):
        buf.append(f"{t:.7f} {v:.6f}")
        if len(buf) >= max_per_line:
            lines.append("+ " + " ".join(buf))
            buf = []
    if buf:
        lines.append("+ " + " ".join(buf))
    return "\n".join(lines)


def ecg_to_pwl(ecg, fs, vbase=VBASE, vscale=0.200):
    ecg_min, ecg_max = ecg.min(), ecg.max()
    ecg_range = ecg_max - ecg_min
    if ecg_range < 1e-6:
        ecg_range = 1.0
    ecg_norm = (ecg - ecg_min) / ecg_range
    ecg_v = vbase + ecg_norm * vscale
    times = np.arange(len(ecg)) / fs
    return times, ecg_v


def generate_testbench(record_id, ecg, fs=360, duration_s=None):
    if duration_s is not None:
        n_samples = min(int(duration_s * fs), len(ecg))
        ecg = ecg[:n_samples]
    times, ecg_v = ecg_to_pwl(ecg, fs)
    pwl_str = format_pwl(times, ecg_v)
    sim_time = times[-1] + 1.0/fs
    tb_path = os.path.join(OUT_DIR, f'_tb_v6_{record_id}.spice')
    data_file = os.path.join(OUT_DIR, f'_v6_data_{record_id}.txt')
    data_file_fwd = data_file.replace('\\', '/')

    tstep = '0.1m'
    if sim_time > 120:
        tstep = '0.2m'
    if sim_time > 600:
        tstep = '0.5m'

    tb = f"""* V6 Full-Length Test -- MIT-BIH Record {record_id} ({sim_time:.1f}s)
.lib {SKY130_LIB} tt
.include {CIRCUIT_FILE}
.option scale=1.0u method=gear reltol=0.01 gmin=1e-15

Vdd vdd 0 0.9
Vss vss 0 0.0
Vbias vbias 0 {VBIAS}

Vecg ecg_in 0 pwl(
{pwl_str}
+ )

Xdet ecg_in rpeak_out vdd vss vbias
+ v_hpf v_bpf diff_out mwi_out slow_avg noise_gate_out
+ rpeak_detector_v6

.ic v(v_hpf)=0.40
.ic v(v_bpf)=0.40
.ic v(diff_out)=0.40
.ic v(mwi_out)=0.40
.ic v(slow_avg)=0.40

.save v(ecg_in) v(rpeak_out) v(mwi_out) v(slow_avg)
+ v(noise_gate_out) v(diff_out)

.tran {tstep} {sim_time:.4f} uic

.control
run
wrdata {data_file_fwd} v(ecg_in) v(rpeak_out) v(mwi_out) v(slow_avg) v(noise_gate_out) v(diff_out)
quit
.endc

.end
"""
    with open(tb_path, 'w') as f:
        f.write(tb)
    return tb_path, data_file, sim_time


def run_ngspice(tb_path, timeout=14400):
    log_file = tb_path.replace('.spice', '.log')
    try:
        result = subprocess.run(
            [NGSPICE, '-b', '-o', log_file, os.path.abspath(tb_path)],
            capture_output=True, text=True, timeout=timeout
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False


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


def detect_from_spice(data, threshold=0.45):
    time_col = data[:, 0]
    rpeak_col = 3
    rpeak = data[:, rpeak_col]
    detections = []
    was_high = rpeak[0] > threshold
    for i in range(1, len(rpeak)):
        is_high = rpeak[i] > threshold
        if is_high and not was_high:
            detections.append(i)
        was_high = is_high
    return detections, time_col


def save_event_window(data, time_arr, center_idx, record_id, event_type, event_num, window_s=0.5):
    """Save ±window_s of all signals around an event."""
    dt = np.median(np.diff(time_arr[:1000]))
    half_win = int(window_s / dt)
    lo = max(0, center_idx - half_win)
    hi = min(len(time_arr), center_idx + half_win)
    window = data[lo:hi, :]
    path = os.path.join(DIAG_DIR, f'{record_id}_{event_type}_{event_num}.npy')
    np.save(path, window)
    return path


def test_record(record_id, duration_s=None):
    import wfdb

    record = wfdb.rdrecord(os.path.join(DB_PATH, record_id))
    ann = wfdb.rdann(os.path.join(DB_PATH, record_id), 'atr')
    ecg = record.p_signal[:, 0]

    actual_duration = len(ecg) / FS
    if duration_s is not None:
        actual_duration = min(duration_s, actual_duration)
    n_samples = int(actual_duration * FS)
    ecg = ecg[:n_samples]

    ann_samples = [s for s, sym in zip(ann.sample, ann.symbol)
                   if s < n_samples and sym in BEAT_TYPES]
    ann_times = [s / FS for s in ann_samples]

    tb_path, data_file, sim_time = generate_testbench(
        record_id, ecg, duration_s=duration_s)

    if not run_ngspice(tb_path, timeout=14400):
        return {'record': record_id, 'status': 'NGSPICE_FAIL',
                'duration_s': actual_duration}

    data = parse_wrdata(data_file)
    if data is None:
        return {'record': record_id, 'status': 'NO_DATA',
                'duration_s': actual_duration}

    time_arr = data[:, 0]
    mwi = data[:, 5]
    ecg_spice = data[:, 1]

    # Scoring window: exclude settling AND end-of-record
    score_start = SETTLE_S
    score_end = actual_duration - END_MARGIN_S

    det_indices, _ = detect_from_spice(data)
    det_times = [time_arr[i] for i in det_indices
                 if score_start < time_arr[i] < score_end]
    det_indices_filt = [i for i in det_indices
                        if score_start < time_arr[i] < score_end]
    ann_times_filt = [t for t in ann_times
                      if score_start < t < score_end]

    # --- QRS detection matching (150ms tolerance) ---
    ref_matched = {}
    det_matched = {}
    offsets_ms = []

    for di, dt in enumerate(det_times):
        best_dist, best_ri = float('inf'), -1
        for ri, rt in enumerate(ann_times_filt):
            if ri in ref_matched:
                continue
            dist = abs(dt - rt)
            if dist < best_dist:
                best_dist, best_ri = dist, ri
        if best_ri >= 0 and best_dist <= QRS_MATCH_TOL_S:
            ref_matched[best_ri] = di
            det_matched[di] = best_ri
            offsets_ms.append((dt - ann_times_filt[best_ri]) * 1000.0)

    tp = len(offsets_ms)
    fn = len(ann_times_filt) - tp
    fp = len(det_times) - tp
    n_ref = len(ann_times_filt)
    sens = tp / n_ref if n_ref > 0 else 0
    ppv = tp / (tp + fp) if (tp + fp) > 0 else 0
    f1 = 2 * sens * ppv / (sens + ppv) if (sens + ppv) > 0 else 0
    off_arr = np.array(offsets_ms) if offsets_ms else np.array([0.0])

    # --- R-peak localization (50ms tolerance) ---
    rpeak_tp = sum(1 for o in offsets_ms if abs(o) <= RPEAK_MATCH_TOL_S * 1000)
    rpeak_sens = rpeak_tp / n_ref if n_ref > 0 else 0

    # --- Margin analysis ---
    tp_margins = []
    for ri, di in ref_matched.items():
        idx = det_indices_filt[di]
        lo = max(0, idx - 50)
        hi = min(len(mwi), idx + 50)
        mwi_peak = float(mwi[lo:hi].max())
        margin_mv = (mwi_peak - THRESHOLD_V) * 1000.0
        tp_margins.append(round(margin_mv, 2))

    fp_details = []
    for di, dt in enumerate(det_times):
        if di not in det_matched:
            idx = det_indices_filt[di]
            lo = max(0, idx - 50)
            hi = min(len(mwi), idx + 50)
            mwi_peak = float(mwi[lo:hi].max())
            margin_mv = (mwi_peak - THRESHOLD_V) * 1000.0
            fp_details.append({
                'det_time': round(dt, 4),
                'mwi_peak': round(mwi_peak, 6),
                'margin_mv': round(margin_mv, 2)
            })
            save_event_window(data, time_arr, idx, record_id, 'FP', len(fp_details))

    fn_details = []
    for ri, rt in enumerate(ann_times_filt):
        if ri not in ref_matched:
            idx = np.argmin(np.abs(time_arr - rt))
            lo = max(0, idx - 50)
            hi = min(len(mwi), idx + 50)
            mwi_peak = float(mwi[lo:hi].max())
            margin_mv = (mwi_peak - THRESHOLD_V) * 1000.0
            fn_details.append({
                'ann_time': round(rt, 4),
                'mwi_peak': round(mwi_peak, 6),
                'margin_mv': round(margin_mv, 2)
            })
            save_event_window(data, time_arr, idx, record_id, 'FN', len(fn_details))

    # Save full waveform for any record with errors
    if fp_details or fn_details:
        diag_path = os.path.join(DIAG_DIR, f'{record_id}_full.npz')
        np.savez_compressed(diag_path,
                            time=time_arr,
                            ecg_in=data[:, 1],
                            rpeak_out=data[:, 3],
                            mwi_out=data[:, 5],
                            slow_avg=data[:, 7],
                            noise_gate_out=data[:, 9],
                            diff_out=data[:, 11])

    fp_margin_max = max(d['margin_mv'] for d in fp_details) if fp_details else None

    result = {
        'record': record_id,
        'status': 'OK',
        'duration_s': round(actual_duration, 1),
        'scoring_window': f'{score_start}-{score_end:.1f}s',
        'n_beats_total': len(ann_times),
        'n_beats_scored': n_ref,
        'n_detections': len(det_times),
        'tp': tp, 'fn': fn, 'fp': fp,
        'sensitivity': round(sens, 4),
        'ppv': round(ppv, 4),
        'f1': round(f1, 4),
        'timing_mean_ms': round(float(off_arr.mean()), 1),
        'timing_std_ms': round(float(off_arr.std()), 1),
        'timing_max_abs_ms': round(float(np.max(np.abs(off_arr))), 1),
        'rpeak_localization_se': round(rpeak_sens, 4),
        'rpeak_tp_at_50ms': rpeak_tp,
        'qrs_margin_min_mv': round(min(tp_margins), 2) if tp_margins else None,
        'qrs_margin_median_mv': round(float(np.median(tp_margins)), 2) if tp_margins else None,
        'fp_margin_max_mv': fp_margin_max,
        'fp_details': fp_details,
        'fn_details': fn_details,
    }
    return result


def print_summary(results):
    print(f"\n{'='*110}")
    print("V6 FROZEN — FULL-LENGTH MIT-BIH EVALUATION (M2)")
    print(f"{'='*110}")
    print(f"{'Rec':>5} {'Dur':>6} {'Beats':>5} {'Dets':>5} {'TP':>4} {'FN':>4} {'FP':>4} "
          f"{'Se%':>7} {'PPV%':>7} {'F1':>6} {'dt_mean':>8} {'dt_std':>7} {'dt_max':>7} "
          f"{'Rpk50':>6} {'MarMin':>7}")
    print("-" * 110)

    total_tp = total_fn = total_fp = total_ref = 0
    total_rpk = 0
    pass_count = 0
    fail_records = []

    for r in results:
        if r['status'] != 'OK':
            print(f"{r['record']:>5} {'FAIL':>6} — {r['status']}")
            fail_records.append(r['record'])
            continue

        se = r['sensitivity'] * 100
        ppv = r['ppv'] * 100
        rpk = r['rpeak_localization_se'] * 100
        margin = r['qrs_margin_min_mv']
        margin_str = f"{margin:.1f}" if margin is not None else "N/A"

        status = "PASS" if se >= 99.5 and ppv >= 99.5 else ""
        if se >= 99.5 and ppv >= 99.5:
            pass_count += 1
        else:
            fail_records.append(r['record'])

        print(f"{r['record']:>5} {r['duration_s']:>5.0f}s {r['n_beats_scored']:>5} "
              f"{r['n_detections']:>5} "
              f"{r['tp']:>4} {r['fn']:>4} {r['fp']:>4} "
              f"{se:>7.1f} {ppv:>7.1f} {r['f1']:>6.3f} "
              f"{r['timing_mean_ms']:>+7.1f} {r['timing_std_ms']:>6.1f} "
              f"{r['timing_max_abs_ms']:>6.1f} "
              f"{rpk:>5.1f}% {margin_str:>7} {status}")

        total_tp += r['tp']
        total_fn += r['fn']
        total_fp += r['fp']
        total_ref += r['n_beats_scored']
        total_rpk += r['rpeak_tp_at_50ms']

    print("-" * 110)
    total_se = total_tp / total_ref * 100 if total_ref > 0 else 0
    total_ppv = total_tp / (total_tp + total_fp) * 100 if (total_tp + total_fp) > 0 else 0
    total_f1 = 2 * total_se * total_ppv / (total_se + total_ppv) if (total_se + total_ppv) > 0 else 0
    total_rpk_se = total_rpk / total_ref * 100 if total_ref > 0 else 0
    print(f"{'TOTAL':>5} {'':>6} {total_ref:>5} {'':>5} "
          f"{total_tp:>4} {total_fn:>4} {total_fp:>4} "
          f"{total_se:>7.2f} {total_ppv:>7.2f} {total_f1/100:>6.3f} "
          f"{'':>8} {'':>7} {'':>7} {total_rpk_se:>5.1f}%")
    print(f"\nPassed: {pass_count}/{len(results)} records (>= 99.5% Se AND PPV)")
    if fail_records:
        print(f"Failed: {', '.join(fail_records)}")

    # Failure summaries
    all_fn = [dict(fn, record=r['record'])
              for r in results if r['status'] == 'OK'
              for fn in r['fn_details']]
    all_fp = [dict(fp, record=r['record'])
              for r in results if r['status'] == 'OK'
              for fp in r['fp_details']]
    if all_fn:
        print(f"\nFALSE NEGATIVES: {len(all_fn)} total")
        for fn in all_fn:
            print(f"  Rec {fn['record']} t={fn['ann_time']:.3f}s  "
                  f"MWI_peak={fn['mwi_peak']:.4f}V  "
                  f"margin={fn['margin_mv']:+.2f}mV vs threshold")
    if all_fp:
        print(f"\nFALSE POSITIVES: {len(all_fp)} total")
        for fp in all_fp:
            print(f"  Rec {fp['record']} t={fp['det_time']:.3f}s  "
                  f"MWI_peak={fp['mwi_peak']:.4f}V  "
                  f"margin={fp['margin_mv']:+.2f}mV vs threshold")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='V6 Full-Length MIT-BIH Evaluation')
    parser.add_argument('--records', nargs='+', default=None)
    parser.add_argument('--full', action='store_true',
                       help='Run all 48 records at full length')
    parser.add_argument('--duration', type=float, default=None,
                       help='Duration in seconds (default: full record)')
    parser.add_argument('--save', action='store_true', default=True)
    args = parser.parse_args()

    records = args.records if args.records else (ALL_RECORDS if args.full else ['100'])
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(DIAG_DIR, exist_ok=True)

    dur_str = f"{args.duration:.0f}s" if args.duration else "full-length"
    print(f"V6 Full Evaluation: {len(records)} records, {dur_str}")
    print(f"Scoring: {SETTLE_S}s settle, {END_MARGIN_S}s end margin")
    print(f"QRS match: {QRS_MATCH_TOL_S*1000:.0f}ms | R-peak: {RPEAK_MATCH_TOL_S*1000:.0f}ms")
    print(f"Threshold: vbias + 5mV = {THRESHOLD_V:.3f}V")

    results = []
    results_path = os.path.join(RESULTS_DIR, 'v6_full_results.json')

    for i, rec in enumerate(records):
        print(f"\n[{i+1}/{len(records)}] Record {rec}...", end=" ", flush=True)
        t0 = time_mod.time()
        r = test_record(rec, duration_s=args.duration)
        elapsed = time_mod.time() - t0
        if r['status'] == 'OK':
            se = r['sensitivity'] * 100
            ppv = r['ppv'] * 100
            print(f"Se={se:.1f}% PPV={ppv:.1f}% "
                  f"({r['tp']}TP {r['fn']}FN {r['fp']}FP) "
                  f"[{elapsed:.0f}s / {elapsed/60:.1f}min]")
        else:
            print(f"{r['status']} [{elapsed:.0f}s]")
        results.append(r)

        # Incremental save after each record
        with open(results_path, 'w') as f:
            json.dump(results, f, indent=2)

    print_summary(results)
    print(f"\nResults saved to {results_path}")
    print(f"Diagnostic waveforms in {DIAG_DIR}/")
