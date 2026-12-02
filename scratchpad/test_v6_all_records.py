"""
Frozen V6 evaluation across all 48 MIT-BIH records.

Captures per-record: TP, FP, FN, Se, PPV, F1, timing stats,
threshold margin for every detection and missed beat.

Usage:
  python scratchpad/test_v6_all_records.py
  python scratchpad/test_v6_all_records.py --duration 30
  python scratchpad/test_v6_all_records.py --records 100 108 200
  python scratchpad/test_v6_all_records.py --settle 3.0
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
MATCH_TOL_S = 0.150

NGSPICE = r'C:\Spice64\bin\ngspice.exe'
SKY130_LIB = 'C:/Users/kadhi/OneDrive/Desktop/amux/verilogLearning/Leaky-Integrate-Fire---SNN-model-on-FPGA/experiments/frontend_optimization/ngspice_frontend/sky130_minimal.lib.spice'
CIRCUIT_FILE = 'C:/Users/kadhi/OneDrive/Desktop/amux/verilogLearning/Leaky-Integrate-Fire---SNN-model-on-FPGA/experiments/frontend_optimization/complete_frontend_v9b/rpeak_detector_v6.spice'
OUT_DIR = 'scratchpad'
RESULTS_DIR = 'scratchpad/v6_results'

VBIAS = 0.40
VBASE = 0.30
SETTLE_S = 2.0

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


def format_pwl(times, voltages, max_per_line=4):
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


def generate_testbench(record_id, ecg, fs=360, duration_s=10.0):
    n_samples = int(duration_s * fs)
    ecg = ecg[:n_samples]
    times, ecg_v = ecg_to_pwl(ecg, fs)
    pwl_str = format_pwl(times, ecg_v)
    sim_time = times[-1] + 1.0/fs
    tb_path = os.path.join(OUT_DIR, f'_tb_v6_{record_id}.spice')
    data_file = os.path.join(OUT_DIR, f'_v6_data_{record_id}.txt')
    data_file_fwd = data_file.replace('\\', '/')
    tb = f"""* V6 Detector Test -- MIT-BIH Record {record_id}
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

.tran 0.1m {sim_time:.4f} uic

.control
run
wrdata {data_file_fwd} v(ecg_in) v(rpeak_out) v(mwi_out) v(slow_avg) v(noise_gate_out) v(diff_out)
quit
.endc

.end
"""
    with open(tb_path, 'w') as f:
        f.write(tb)
    return tb_path, data_file


def run_ngspice(tb_path, timeout=1200):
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
    rpeak_col = 3  # col index for rpeak_out
    rpeak = data[:, rpeak_col]
    detections = []
    was_high = rpeak[0] > threshold
    for i in range(1, len(rpeak)):
        is_high = rpeak[i] > threshold
        if is_high and not was_high:
            detections.append(i)
        was_high = is_high
    return detections, time_col


def test_record(record_id, duration_s=10.0, settle_s=None):
    if settle_s is None:
        settle_s = SETTLE_S
    import wfdb

    record = wfdb.rdrecord(os.path.join(DB_PATH, record_id))
    ann = wfdb.rdann(os.path.join(DB_PATH, record_id), 'atr')
    ecg = record.p_signal[:, 0]
    n_samples = int(duration_s * FS)
    ecg = ecg[:n_samples]

    ann_samples = [s for s, sym in zip(ann.sample, ann.symbol)
                   if s < n_samples and sym in BEAT_TYPES]
    ann_times = [s / FS for s in ann_samples]

    tb_path, data_file = generate_testbench(record_id, ecg, duration_s=duration_s)

    if not run_ngspice(tb_path, timeout=1200):
        return {'record': record_id, 'status': 'NGSPICE_FAIL'}

    data = parse_wrdata(data_file)
    if data is None:
        return {'record': record_id, 'status': 'NO_DATA'}

    time_arr = data[:, 0]
    mwi = data[:, 5]      # mwi_out
    savg = data[:, 7]     # slow_avg

    det_indices, _ = detect_from_spice(data)
    det_times = [time_arr[i] for i in det_indices if time_arr[i] > settle_s]
    det_indices_filt = [i for i in det_indices if time_arr[i] > settle_s]
    ann_times_filt = [t for t in ann_times if t > settle_s]

    # One-to-one greedy matching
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
        if best_ri >= 0 and best_dist <= MATCH_TOL_S:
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

    # Threshold margin analysis
    # For each TP: MWI peak value and margin above vbias
    tp_details = []
    for ri, di in ref_matched.items():
        t = det_times[di]
        idx = det_indices_filt[di]
        # Find MWI peak in ±50ms window around detection
        lo = max(0, idx - 18)  # ~50ms at 0.1ms step
        hi = min(len(mwi), idx + 18)
        mwi_peak = mwi[lo:hi].max()
        margin_mv = (mwi_peak - VBIAS) * 1000.0
        tp_details.append({
            'det_time': round(t, 4),
            'ann_time': round(ann_times_filt[ri], 4),
            'dt_ms': round((t - ann_times_filt[ri]) * 1000, 1),
            'mwi_peak': round(float(mwi_peak), 6),
            'margin_mv': round(margin_mv, 2)
        })

    # For each FP: what caused it
    fp_details = []
    for di, dt in enumerate(det_times):
        if di not in det_matched:
            idx = det_indices_filt[di]
            lo = max(0, idx - 18)
            hi = min(len(mwi), idx + 18)
            mwi_peak = mwi[lo:hi].max()
            margin_mv = (mwi_peak - VBIAS) * 1000.0
            fp_details.append({
                'det_time': round(dt, 4),
                'mwi_peak': round(float(mwi_peak), 6),
                'margin_mv': round(margin_mv, 2)
            })

    # For each FN: why was it missed
    fn_details = []
    for ri, rt in enumerate(ann_times_filt):
        if ri not in ref_matched:
            # Find MWI peak near the annotation time
            idx = np.argmin(np.abs(time_arr - rt))
            lo = max(0, idx - 50)
            hi = min(len(mwi), idx + 50)
            mwi_peak = mwi[lo:hi].max()
            margin_mv = (mwi_peak - VBIAS) * 1000.0
            fn_details.append({
                'ann_time': round(rt, 4),
                'mwi_peak': round(float(mwi_peak), 6),
                'margin_mv': round(margin_mv, 2)
            })

    # QRS margin distribution
    qrs_margins = [d['margin_mv'] for d in tp_details]
    noise_margins = [d['margin_mv'] for d in fp_details]

    result = {
        'record': record_id,
        'status': 'OK',
        'duration_s': duration_s,
        'n_beats_total': len(ann_times),
        'n_beats_tested': n_ref,
        'n_detections': len(det_times),
        'tp': tp, 'fn': fn, 'fp': fp,
        'sensitivity': round(sens, 4),
        'ppv': round(ppv, 4),
        'f1': round(f1, 4),
        'timing_mean_ms': round(float(off_arr.mean()), 1),
        'timing_std_ms': round(float(off_arr.std()), 1),
        'timing_max_abs_ms': round(float(np.max(np.abs(off_arr))), 1),
        'qrs_margin_min_mv': round(min(qrs_margins), 2) if qrs_margins else None,
        'qrs_margin_median_mv': round(float(np.median(qrs_margins)), 2) if qrs_margins else None,
        'fp_details': fp_details,
        'fn_details': fn_details,
    }
    return result


def print_summary(results):
    print(f"\n{'='*90}")
    print("V6 FROZEN CONFIGURATION — MIT-BIH EVALUATION")
    print(f"{'='*90}")
    print(f"{'Rec':>5} {'Beats':>5} {'Dets':>5} {'TP':>4} {'FN':>4} {'FP':>4} "
          f"{'Se%':>7} {'PPV%':>7} {'F1':>6} {'dt(ms)':>10} {'MarginMin':>10}")
    print("-" * 90)

    total_tp = total_fn = total_fp = total_ref = 0
    pass_count = 0
    fail_records = []

    for r in results:
        if r['status'] != 'OK':
            print(f"{r['record']:>5} {'FAIL':>5} — {r['status']}")
            fail_records.append(r['record'])
            continue

        se = r['sensitivity'] * 100
        ppv = r['ppv'] * 100
        f1 = r['f1']
        margin = r['qrs_margin_min_mv']
        margin_str = f"{margin:.1f}mV" if margin is not None else "N/A"
        timing = f"{r['timing_mean_ms']:+.1f}±{r['timing_std_ms']:.1f}"

        status = "PASS" if se >= 99.5 and ppv >= 99.5 else ""
        if se >= 99.5 and ppv >= 99.5:
            pass_count += 1
        else:
            fail_records.append(r['record'])

        print(f"{r['record']:>5} {r['n_beats_tested']:>5} {r['n_detections']:>5} "
              f"{r['tp']:>4} {r['fn']:>4} {r['fp']:>4} "
              f"{se:>7.1f} {ppv:>7.1f} {f1:>6.3f} {timing:>10} {margin_str:>10} {status}")

        total_tp += r['tp']
        total_fn += r['fn']
        total_fp += r['fp']
        total_ref += r['n_beats_tested']

    print("-" * 90)
    total_se = total_tp / total_ref * 100 if total_ref > 0 else 0
    total_ppv = total_tp / (total_tp + total_fp) * 100 if (total_tp + total_fp) > 0 else 0
    total_f1 = 2 * total_se * total_ppv / (total_se + total_ppv) if (total_se + total_ppv) > 0 else 0
    print(f"{'TOTAL':>5} {total_ref:>5} {'':>5} "
          f"{total_tp:>4} {total_fn:>4} {total_fp:>4} "
          f"{total_se:>7.2f} {total_ppv:>7.2f} {total_f1/100:>6.3f}")
    print(f"\nPassed: {pass_count}/{len(results)} records")
    if fail_records:
        print(f"Failed/needs work: {', '.join(fail_records)}")

    # FN analysis summary
    all_fn = []
    for r in results:
        if r['status'] == 'OK':
            for fn in r['fn_details']:
                fn['record'] = r['record']
                all_fn.append(fn)
    if all_fn:
        print(f"\n{'='*60}")
        print(f"FALSE NEGATIVES (missed beats): {len(all_fn)} total")
        print(f"{'='*60}")
        fn_margins = [fn['margin_mv'] for fn in all_fn]
        print(f"  MWI margin distribution (mV above vbias):")
        print(f"    min={min(fn_margins):.2f}, median={np.median(fn_margins):.2f}, max={max(fn_margins):.2f}")
        below_5 = sum(1 for m in fn_margins if m < 5.0)
        below_0 = sum(1 for m in fn_margins if m < 0.0)
        print(f"    Below 5mV threshold: {below_5}/{len(fn_margins)}")
        print(f"    Below vbias (0mV): {below_0}/{len(fn_margins)}")

    # FP analysis summary
    all_fp = []
    for r in results:
        if r['status'] == 'OK':
            for fp in r['fp_details']:
                fp['record'] = r['record']
                all_fp.append(fp)
    if all_fp:
        print(f"\n{'='*60}")
        print(f"FALSE POSITIVES: {len(all_fp)} total")
        print(f"{'='*60}")
        fp_margins = [fp['margin_mv'] for fp in all_fp]
        print(f"  MWI margin distribution (mV above vbias):")
        print(f"    min={min(fp_margins):.2f}, median={np.median(fp_margins):.2f}, max={max(fp_margins):.2f}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--records', nargs='+', default=None,
                       help='Specific records to test (default: all 48)')
    parser.add_argument('--duration', type=float, default=10.0,
                       help='Test duration in seconds (default: 10)')
    parser.add_argument('--settle', type=float, default=2.0,
                       help='Settling time in seconds (default: 2.0)')
    parser.add_argument('--save', action='store_true',
                       help='Save detailed results to JSON')
    args = parser.parse_args()

    records = args.records if args.records else ALL_RECORDS
    os.makedirs(RESULTS_DIR, exist_ok=True)

    print(f"V6 Frozen Evaluation: {len(records)} records, {args.duration}s each, settle={args.settle}s")
    print(f"Config: vbias+5mV fixed threshold, tau~68ms, LPF~110Hz")

    results = []
    for i, rec in enumerate(records):
        print(f"\n[{i+1}/{len(records)}] Record {rec}...", end=" ", flush=True)
        t0 = time_mod.time()
        r = test_record(rec, args.duration, settle_s=args.settle)
        elapsed = time_mod.time() - t0
        if r['status'] == 'OK':
            print(f"Se={r['sensitivity']*100:.1f}% PPV={r['ppv']*100:.1f}% "
                  f"({r['tp']}TP {r['fn']}FN {r['fp']}FP) [{elapsed:.0f}s]")
        else:
            print(f"{r['status']} [{elapsed:.0f}s]")
        results.append(r)

    print_summary(results)

    if args.save:
        settle_tag = f"_settle{args.settle:.0f}s" if args.settle != 2.0 else ""
        dur_tag = f"_{args.duration:.0f}s" if args.duration != 10.0 else ""
        out_path = os.path.join(RESULTS_DIR, f'v6_evaluation{settle_tag}{dur_tag}.json')
        with open(out_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nDetailed results saved to {out_path}")
