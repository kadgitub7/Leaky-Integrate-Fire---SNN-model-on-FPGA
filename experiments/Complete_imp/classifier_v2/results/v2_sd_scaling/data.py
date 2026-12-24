"""Features for the classifier: same definitions as validation/generate_circuit_feature_cache.py, plus the record of each beat."""
import os,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); VAL=os.path.join(HERE,'..','validation'); sys.path.insert(0,VAL)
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
    r=np.load(f); m,s=z['scaler_mean'],z['scaler_scale']
    return ((z['X_tr']-m)/s).astype('f4'),z['y_tr'],r['tr'],((z['X_te']-m)/s).astype('f4'),z['y_te'],r['te']
