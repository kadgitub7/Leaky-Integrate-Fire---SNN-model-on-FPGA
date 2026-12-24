"""Features for the classifier: same definitions as validation/generate_circuit_feature_cache.py, plus the record of each beat."""
import os,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); VAL=os.path.join(HERE,'..','validation'); sys.path.insert(0,VAL)
# input conditioning, fixed from the DS1 patients: channel full scale = where 99 % of the beats lie (+10 %), not +-4 sd: the 99 s gap left by the unannotated flutter in record 207 had stretched F1 and F2 tenfold
CENT=np.array([0,0,0,-.04,-.68,0,.96,.34]); HALF=np.array([.58,1.5,.90,.46,1.04,2.94,2.35,2.45])   # seconds for channels 0 and 2, mV at the electrodes for the others
RECT=(1,)                                                       # F4 enters as a magnitude, as in the original feature definition; the sign carried patient-specific noise
def prep(raw):
    x=(raw-CENT)/HALF*4
    for i in RECT: x[:,i]=2*np.minimum(abs(x[:,i]),4)-4         # full-wave rectified and shifted, so that 0..full scale uses the whole row range
    return np.clip(x,-4,4).astype('f4')
def load():
    f=os.path.join(HERE,'results','beat_records.npz'); z=np.load(os.path.join(VAL,'circuit_features_cache.npz'))
    if not os.path.exists(f):
        import generate_circuit_feature_cache as g
        r=[]
        for recs,y in ((g.DS1,z['y_tr']),(g.DS2,z['y_te'])):
            ids=[]
            for k in recs: ids+= [int(k)]*len(g.extract_circuit_matched_features([k],g.DATA)[0])
            assert len(ids)==len(y); r.append(np.array(ids))
        np.savez(f,tr=r[0],te=r[1])
    r=np.load(f)
    return prep(z['X_tr']),z['y_tr'].astype('i8'),r['tr'],prep(z['X_te']),z['y_te'].astype('i8'),r['te']
