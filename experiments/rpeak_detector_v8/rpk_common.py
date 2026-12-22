"""Shared data loading, upsampling and scoring for the v8 R-peak detector study."""
import os, tempfile
import numpy as np, wfdb
from numba import njit
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
DATA = os.path.join(ROOT, 'mitdb_data')
CACHE = os.path.join(tempfile.gettempdir(), 'rpk_v8_cache')   # outside OneDrive
FS = 360
DS1 = [101,106,108,109,112,114,115,116,118,119,122,124,201,203,205,207,208,209,215,220,223,230]
DS2 = [100,103,105,111,113,117,121,123,200,202,210,212,213,214,219,221,222,228,231,232,233,234]
ALL = sorted(DS1 + DS2)
BEATS = set('NLRBAaJSVrFejnE/fQ?')
SETTLE_S, TOL_S = 2.0, 0.150

def load(rec, up=1):
    """dict: x (2,n) float32 in mV at FS*up, ann (samples @360 Hz), sym, leads, vf spans [s]."""
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f'{rec}_u{up}.npz')
    if not os.path.exists(f):
        r = wfdb.rdrecord(os.path.join(DATA, str(rec)))
        a = wfdb.rdann(os.path.join(DATA, str(rec)), 'atr')
        x = r.p_signal.T
        if up > 1:
            m = x.mean(1, keepdims=True)
            x = resample_poly(x - m, up, 1, axis=1) + m
        s = np.array(a.symbol); keep = np.array([c in BEATS for c in s])
        op, cl = a.sample[s == '['], a.sample[s == ']']
        np.savez(f, x=x.astype(np.float32), ann=a.sample[keep], sym=s[keep],
                 leads=np.array(r.sig_name), vf=np.array(list(zip(op, cl))) / FS)
    with np.load(f) as d:
        return {k: d[k] for k in d.files} | {'rec': rec}

def load_all(up=1, recs=ALL):
    with ThreadPoolExecutor(4) as ex:
        return list(ex.map(lambda r: load(r, up), recs))

@njit(cache=True, nogil=True)
def match(det, ann, tol):
    """One-to-one in-order nearest matching. Returns det index per annotation or -1."""
    m = np.full(len(ann), -1, np.int64); j = 0
    for i in range(len(ann)):
        while j < len(det) and det[j] < ann[i] - tol: j += 1
        best = -1; bd = tol + 1e-12; k = j
        while k < len(det) and det[k] <= ann[i] + tol:
            d = abs(det[k] - ann[i])
            # leave a detection to the next beat if that beat is nearer to it
            if d < bd and not (i + 1 < len(ann) and abs(det[k] - ann[i+1]) < d):
                bd = d; best = k
            k += 1
        if best >= 0: m[i] = best; j = best + 1
    return m

def score(det_s, d):
    """det_s: detection times [s]. Returns TP, FN, FP, signed errors [s], match idx, scored ann [s]."""
    ann = d['ann'] / FS
    det_s = det_s[det_s >= SETTLE_S]
    a = ann[ann >= SETTLE_S]
    m = match(det_s, a, TOL_S)
    tp = int((m >= 0).sum())
    return tp, len(a) - tp, len(det_s) - tp, det_s[m[m >= 0]] - a[m >= 0], m, a

def summary(tp, fn, fp):
    return 100 * tp / (tp + fn), 100 * tp / (tp + fp)
