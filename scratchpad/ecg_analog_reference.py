#!/usr/bin/env python3
"""Stage-by-stage behavioural reference model for an analog ECG R-peak detector.

This is an ideal/behavioural signal-processing model for comparison with SKY130
SPICE blocks, not a transistor simulator.

Default chain:
  input scaling -> causal 2nd-order 1-110 Hz BPF -> leaky differentiator
  -> polarity-symmetric square-law stage -> leaky MWI -> threshold comparator
  -> refractory event selection -> optional R-peak localization.

Profiles:
  paper_fixed : fixed threshold after the energy/MWI chain.
  adaptive    : experimental slow-average + offset threshold.

All intermediate arrays are returned and can be exported to CSV. Filters are
causal; no zero-phase filtering is used.

Dependencies: numpy, scipy. Plotting requires matplotlib. WFDB input requires
`pip install wfdb`; CSV input requires pandas.

Examples:
  python ecg_analog_reference.py --demo --profile paper_fixed --plot
  python ecg_analog_reference.py --csv record.csv --signal-col ecg_v --time-col time_s --profile adaptive --plot
  python ecg_analog_reference.py --wfdb 100 --profile paper_fixed --evaluate --plot
  python ecg_analog_reference.py --wfdb 100 --save-csv record100_stages.csv
"""

from __future__ import annotations
import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import numpy as np
from scipy import signal


@dataclass
class Config:
    # Input voltage definition. input_bias_v is subtracted before gain.
    fs_hz: float = 360.0
    input_gain: float = 1.0
    input_bias_v: float = 0.0
    input_offset_v: float = 0.0

    # Signal conditioning
    bpf_low_hz: float = 1.0
    bpf_high_hz: float = 110.0
    bpf_order: int = 2

    # Bounded differentiator H(s) = s/(s + wc)
    differentiator_corner_hz: float = 152.0
    differentiator_gain: float = 1.0

    # Ideal square-law stage and MWI current-to-voltage scale
    squarer_gain: float = 1.0
    mwi_gain: float = 1.0
    mwi_tau_s: float = 0.0183
    mwi_initial_v: float = 0.0

    # Adaptive branch
    slow_average_tau_s: float = 1.5
    adaptive_offset_v: float = 0.005
    adaptive_threshold_scale: float = 1.0

    # Fixed threshold branch; units are the MWI output units
    fixed_threshold_v: float = 0.001

    # Decision and localization
    comparator_hysteresis_v: float = 0.0
    refractory_s: float = 0.200
    localize_pre_s: float = 0.080
    localize_post_s: float = 0.040
    localize_absolute_peak: bool = False


def validate_config(c: Config) -> None:
    if c.fs_hz <= 0:
        raise ValueError("Sampling rate must be positive.")
    if not (0 < c.bpf_low_hz < c.bpf_high_hz < c.fs_hz / 2):
        raise ValueError("Require 0 < BPF low < BPF high < Nyquist.")
    if c.bpf_order < 1 or c.mwi_tau_s <= 0 or c.slow_average_tau_s <= 0:
        raise ValueError("Filter order and time constants must be positive.")
    if c.refractory_s < 0:
        raise ValueError("Refractory interval cannot be negative.")


def causal_bandpass(x: np.ndarray, c: Config) -> np.ndarray:
    """Causal Butterworth BPF. Its phase/group delay is retained."""
    sos = signal.butter(
        c.bpf_order, [c.bpf_low_hz, c.bpf_high_hz],
        btype="bandpass", fs=c.fs_hz, output="sos"
    )
    return signal.sosfilt(sos, x)


def leaky_differentiator(x: np.ndarray, c: Config) -> np.ndarray:
    """Bilinear-transform implementation of H(s)=s/(s+2*pi*fc)."""
    wc = 2.0 * np.pi * c.differentiator_corner_hz
    b, a = signal.bilinear([1.0, 0.0], [1.0, wc], fs=c.fs_hz)
    return c.differentiator_gain * signal.lfilter(b, a, x)


def square_law(x: np.ndarray, c: Config) -> np.ndarray:
    """Ideal full-wave square-law: both derivative polarities contribute."""
    return c.squarer_gain * x * x


def leaky_mwi(x: np.ndarray, c: Config) -> np.ndarray:
    """First-order leaky integrator; not a rectangular moving average.

    y[n] = alpha*y[n-1] + (1-alpha)*mwi_gain*x[n]
    alpha = exp(-Ts/tau).
    """
    alpha = np.exp(-1.0 / (c.fs_hz * c.mwi_tau_s))
    b, a = [c.mwi_gain * (1.0 - alpha)], [1.0, -alpha]
    zi = signal.lfilter_zi(b, a) * c.mwi_initial_v
    y, _ = signal.lfilter(b, a, x, zi=zi)
    return y


def slow_average(x: np.ndarray, c: Config) -> np.ndarray:
    """First-order slow envelope/baseline estimator for adaptive mode."""
    alpha = np.exp(-1.0 / (c.fs_hz * c.slow_average_tau_s))
    return signal.lfilter([1.0 - alpha], [1.0, -alpha], x)


def comparator_state(x: np.ndarray, threshold: np.ndarray, hyst: float) -> np.ndarray:
    """Ideal stateful comparator with optional symmetric hysteresis."""
    q = False
    half = max(0.0, hyst) / 2.0
    out = np.zeros(x.size, dtype=bool)
    for i, value in enumerate(x):
        if not q and value >= threshold[i] + half:
            q = True
        elif q and value <= threshold[i] - half:
            q = False
        out[i] = q
    return out


def rising_edges(state: np.ndarray) -> np.ndarray:
    return np.flatnonzero(state & ~np.r_[False, state[:-1]])


def apply_refractory(candidates: np.ndarray, fs: float, refractory_s: float) -> np.ndarray:
    """Keep the first event and suppress later events within the lockout."""
    if candidates.size == 0:
        return np.asarray([], dtype=int)
    lockout = int(round(fs * refractory_s))
    kept = [int(candidates[0])]
    for n in candidates[1:]:
        if int(n) - kept[-1] >= lockout:
            kept.append(int(n))
    return np.asarray(kept, dtype=int)


def localize_peaks(events: np.ndarray, bpf: np.ndarray, c: Config) -> np.ndarray:
    """Find a local BPF maximum near each energy-detector event.

    This is a separate timing/localization operation; it is not part of the
    fixed-threshold analog detector itself and is not full Pan-Tompkins
    search-back or T-wave discrimination.
    """
    pre = int(round(c.localize_pre_s * c.fs_hz))
    post = int(round(c.localize_post_s * c.fs_hz))
    result = []
    for event in events:
        lo, hi = max(0, int(event) - pre), min(len(bpf), int(event) + post + 1)
        segment = bpf[lo:hi]
        if segment.size:
            k = np.argmax(np.abs(segment)) if c.localize_absolute_peak else np.argmax(segment)
            result.append(lo + int(k))
    return np.asarray(result, dtype=int)


def run_pipeline(ecg_v: np.ndarray, c: Config, profile: str = "paper_fixed") -> dict:
    """Run all stages. ecg_v is the sampled input voltage."""
    validate_config(c)
    x = np.asarray(ecg_v, dtype=float).reshape(-1)
    if x.size < 4 or not np.all(np.isfinite(x)):
        raise ValueError("Input must have >=4 finite samples.")

    centered = x - c.input_bias_v
    scaled = c.input_gain * centered + c.input_offset_v
    bpf = causal_bandpass(scaled, c)
    diff = leaky_differentiator(bpf, c)
    squared = square_law(diff, c)
    mwi = leaky_mwi(squared, c)
    slow = slow_average(mwi, c)

    if profile == "paper_fixed":
        threshold = np.full_like(mwi, c.fixed_threshold_v)
    elif profile == "adaptive":
        threshold = c.adaptive_threshold_scale * slow + c.adaptive_offset_v
    else:
        raise ValueError("profile must be 'paper_fixed' or 'adaptive'")

    comp = comparator_state(mwi, threshold, c.comparator_hysteresis_v)
    raw = rising_edges(comp)
    accepted = apply_refractory(raw, c.fs_hz, c.refractory_s)
    localized = localize_peaks(accepted, bpf, c)

    raw_pulse = np.zeros(x.size)
    accepted_pulse = np.zeros(x.size)
    localized_pulse = np.zeros(x.size)
    raw_pulse[raw] = 1.0
    accepted_pulse[accepted] = 1.0
    localized_pulse[localized] = 1.0

    return {
        "input_raw_v": x, "input_centered_v": centered, "input_scaled_v": scaled,
        "bpf_v": bpf, "differentiator_out": diff, "squarer_out": squared,
        "mwi_v": mwi, "slow_average_v": slow, "threshold_v": threshold,
        "comparator_state": comp.astype(float), "raw_candidate_pulses": raw_pulse,
        "accepted_event_pulses": accepted_pulse,
        "localized_r_peak_pulses": localized_pulse,
        "raw_candidate_samples": raw, "event_samples": accepted,
        "localized_r_peak_samples": localized,
    }


def evaluate_events(detected: np.ndarray, reference: np.ndarray,
                    fs: float, tolerance_s: float = 0.150) -> dict:
    """Greedy one-to-one matching; reports Se, PPV, F1 and timing error."""
    det, ref = np.sort(np.asarray(detected, int)), np.sort(np.asarray(reference, int))
    tol = int(round(tolerance_s * fs))
    used = np.zeros(det.size, dtype=bool)
    errors = []
    for r in ref:
        candidates = np.flatnonzero((~used) & (np.abs(det - r) <= tol))
        if candidates.size:
            j = candidates[np.argmin(np.abs(det[candidates] - r))]
            used[j] = True
            errors.append(int(det[j] - r))
    tp, fn = len(errors), int(ref.size - len(errors))
    fp = int(det.size - tp)
    se = tp / (tp + fn) if tp + fn else float("nan")
    ppv = tp / (tp + fp) if tp + fp else float("nan")
    f1 = 2 * se * ppv / (se + ppv) if np.isfinite(se + ppv) and se + ppv else float("nan")
    e_ms = np.asarray(errors, float) * 1000.0 / fs
    return {
        "TP": tp, "FP": fp, "FN": fn, "sensitivity": se, "PPV": ppv, "F1": f1,
        "mean_timing_error_ms": float(np.mean(e_ms)) if e_ms.size else float("nan"),
        "std_timing_error_ms": float(np.std(e_ms)) if e_ms.size else float("nan"),
        "median_absolute_timing_error_ms": float(np.median(np.abs(e_ms))) if e_ms.size else float("nan"),
    }


def load_wfdb(name: str, directory: str):
    try:
        import wfdb
    except ImportError as e:
        raise RuntimeError("Install WFDB support with: pip install wfdb") from e
    rec_name = str(Path(directory) / name) if directory else name
    rec = wfdb.rdrecord(rec_name, pn_dir=None if directory else "mitdb")
    ann = wfdb.rdann(rec_name, "atr", pn_dir=None if directory else "mitdb")
    # Channel 0 is selected deliberately; verify the lead for each record.
    x = np.asarray(rec.p_signal[:, 0], dtype=float)
    beat_symbols = {"N", "L", "R", "A", "a", "J", "S", "V", "F", "e", "j", "E", "/", "f", "Q", "?"}
    refs = np.asarray([s for s, sym in zip(ann.sample, ann.symbol) if sym in beat_symbols], int)
    return x, float(rec.fs), refs


def make_demo(fs: float, duration: float = 12.0) -> np.ndarray:
    """Simple synthetic ECG-like waveform for code-path testing only."""
    t = np.arange(int(fs * duration)) / fs
    x = 0.015 * np.sin(2 * np.pi * 0.25 * t)
    rng = np.random.default_rng(7)
    for tb in np.arange(0.8, duration - 0.4, 0.9):
        x += 0.08 * np.exp(-0.5 * ((t - (tb - 0.18)) / 0.035) ** 2)
        x += -0.12 * np.exp(-0.5 * ((t - (tb - 0.018)) / 0.008) ** 2)
        x += 0.90 * np.exp(-0.5 * ((t - tb) / 0.010) ** 2)
        x += -0.22 * np.exp(-0.5 * ((t - (tb + 0.025)) / 0.012) ** 2)
        x += 0.25 * np.exp(-0.5 * ((t - (tb + 0.25)) / 0.075) ** 2)
    return x + 0.004 * rng.normal(size=t.size)


def save_csv(path: Path, stages: dict, fs: float) -> None:
    n = len(stages["input_raw_v"])
    keys = ["input_raw_v", "input_centered_v", "input_scaled_v", "bpf_v",
            "differentiator_out", "squarer_out", "mwi_v", "slow_average_v",
            "threshold_v", "comparator_state", "raw_candidate_pulses",
            "accepted_event_pulses", "localized_r_peak_pulses"]
    arr = np.column_stack([np.arange(n) / fs] + [stages[k] for k in keys])
    np.savetxt(path, arr, delimiter=",", comments="",
               header="time_s," + ",".join(keys))


def plot_results(stages: dict, fs: float, profile: str) -> None:
    import matplotlib.pyplot as plt
    t = np.arange(len(stages["input_raw_v"])) / fs
    fig, ax = plt.subplots(6, 1, figsize=(14, 12), sharex=True)
    for a, key, label in [
        (ax[0], "input_scaled_v", "Input (V)"),
        (ax[1], "bpf_v", "BPF output (V)"),
        (ax[2], "differentiator_out", "Differentiator output"),
        (ax[3], "squarer_out", "Square-law output"),
    ]:
        a.plot(t, stages[key], lw=0.8); a.set_ylabel(label)
    ax[4].plot(t, stages["mwi_v"], label="MWI")
    ax[4].plot(t, stages["threshold_v"], label="Threshold")
    ax[4].set_ylabel("MWI / threshold"); ax[4].legend()
    ax[5].plot(t, stages["input_scaled_v"], lw=0.7, label="Input")
    for key, label, marker in [
        ("accepted_event_pulses", "MWI event", "x"),
        ("localized_r_peak_pulses", "Localized peak", "o")
    ]:
        idx = np.flatnonzero(stages[key])
        if idx.size:
            ax[5].scatter(t[idx], stages["input_scaled_v"][idx], marker=marker, label=label)
    ax[5].set_ylabel("Events"); ax[5].set_xlabel("Time (s)"); ax[5].legend()
    fig.suptitle("ECG behavioural reference — " + profile)
    fig.tight_layout()
    plt.show()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--demo", action="store_true")
    src.add_argument("--csv", type=Path)
    src.add_argument("--wfdb", type=str, help="MIT-BIH record name, e.g. 100")
    p.add_argument("--signal-col", default="ecg_v")
    p.add_argument("--time-col", default=None)
    p.add_argument("--fs", type=float, default=None)
    p.add_argument("--wfdb-dir", default="")
    p.add_argument("--profile", choices=["paper_fixed", "adaptive"], default="paper_fixed")
    p.add_argument("--threshold", type=float, default=0.001)
    p.add_argument("--adaptive-offset", type=float, default=0.005)
    p.add_argument("--mwi-tau-ms", type=float, default=18.3)
    p.add_argument("--diff-corner-hz", type=float, default=152.0)
    p.add_argument("--input-gain", type=float, default=1.0)
    p.add_argument("--input-bias-v", type=float, default=0.0)
    p.add_argument("--refractory-ms", type=float, default=200.0)
    p.add_argument("--evaluate", action="store_true")
    p.add_argument("--match-tolerance-ms", type=float, default=150.0)
    p.add_argument("--save-csv", type=Path, default=None)
    p.add_argument("--plot", action="store_true")
    a = p.parse_args()

    refs = None
    if a.demo:
        fs = a.fs or 360.0
        x = make_demo(fs)
    elif a.wfdb:
        x, fs, refs = load_wfdb(a.wfdb, a.wfdb_dir)
    else:
        import pandas as pd
        df = pd.read_csv(a.csv)
        if a.signal_col not in df.columns:
            p.error(f"Signal column '{a.signal_col}' not found.")
        x = df[a.signal_col].to_numpy(float)
        if a.time_col:
            t = df[a.time_col].to_numpy(float)
            dt = np.diff(t)
            if np.any(dt <= 0):
                p.error("CSV time values must be strictly increasing.")
            fs = 1.0 / np.median(dt)
        elif a.fs:
            fs = a.fs
        else:
            p.error("CSV input requires --time-col or --fs.")

    c = Config(
        fs_hz=float(fs), input_gain=a.input_gain, input_bias_v=a.input_bias_v,
        differentiator_corner_hz=a.diff_corner_hz,
        mwi_tau_s=a.mwi_tau_ms / 1000.0,
        fixed_threshold_v=a.threshold, adaptive_offset_v=a.adaptive_offset,
        refractory_s=a.refractory_ms / 1000.0
    )
    s = run_pipeline(x, c, a.profile)
    print("\\n=== Behavioural ECG pipeline ===")
    print(f"Profile: {a.profile} | Samples: {len(x)} | fs: {fs:.4f} Hz | duration: {len(x)/fs:.3f} s")
    print(f"BPF: {c.bpf_low_hz:g}-{c.bpf_high_hz:g} Hz, order {c.bpf_order}")
    print(f"Differentiator corner: {c.differentiator_corner_hz:g} Hz")
    print(f"MWI tau: {c.mwi_tau_s*1000:.3f} ms")
    print(f"Fixed threshold: {c.fixed_threshold_v:g}; adaptive offset: {c.adaptive_offset_v:g}")
    print(f"Raw comparator crossings: {len(s['raw_candidate_samples'])}")
    print(f"Accepted events: {len(s['event_samples'])}")
    print(f"Localized peaks: {len(s['localized_r_peak_samples'])}")
    if a.evaluate:
        if refs is None:
            p.error("--evaluate is only available with --wfdb input.")
        metrics = evaluate_events(s["localized_r_peak_samples"], refs, fs, a.match_tolerance_ms/1000)
        print("\\n=== Annotation metrics (localized peaks) ===")
        for k, v in metrics.items():
            print(f"{k}: {v}")
    if a.save_csv:
        save_csv(a.save_csv, s, fs)
        print(f"Saved stage traces to {a.save_csv}")
    if a.plot:
        plot_results(s, fs, a.profile)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
