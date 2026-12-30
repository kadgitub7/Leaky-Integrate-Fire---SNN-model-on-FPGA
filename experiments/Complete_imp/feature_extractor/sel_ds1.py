"""issue O5: the greedy feature search of November (frontend_optimization.py) ranked its 38 candidates by accuracy on DS2. Here the same search, same random forest, but judged on held-out DS1 patients (4 folds); then the eight features of the circuit on the same folds. DS2 is locked (hook of train2.py).
Search: every third N beat, 60 trees, to keep it short; the comparison at the end uses all beats and 200 trees on fold sets the search has not seen (the patients are the same). usage: sel_ds1.py"""
import os,sys; sys.argv=['x']; from train2 import *; sys.addaudithook(hook); import time,warnings; warnings.filterwarnings('ignore'); from sklearn.ensemble import RandomForestClassifier as RF
FO=os.path.join(HERE,'..','frontend_optimization'); C_=f'{R_}/cand_DS1.npz'; NJ=int(os.environ.get('NJ','2'))
s=open(f'{FO}/frontend_optimization.py',encoding='utf8').read(); s=s[:s.index('# EXTRACT DATA')]; ns={'__name__':'cand'}
dd=next(d for d in (os.path.dirname(g.DATA+'/x'),) if os.path.exists(f'{d}/101.dat')).replace('\\','/'); exec(s.replace("'./mitdb_data'",repr(dd)),ns); NM=ns['ALL_FEATURE_NAMES']
if not os.path.exists(C_): y,x,r=ns['extract_all_features'](ns['DS1']); np.savez(C_,x=np.asarray(x,'f4'),y=y,r=np.array(r).astype(int))
z=np.load(C_); x,y,r=np.nan_to_num(z['x']),z['y'],z['r']; ids=np.array(ns['DS1']).astype(int); print(x.shape,np.bincount(y),flush=True)
folds=lambda part:[np.isin(r_,ids[np.random.default_rng(part).permutation(len(ids))%4==k]) for k in range(4)]
def score(X,parts,trees,thin):
    a=[]
    for part in parts:
        P,Y=[],[]
        for k in range(4):
            v=np.isin(R,ids[np.random.default_rng(part).permutation(len(ids))%4==k]); t=~v; t&=(L!=0)|(np.arange(len(L))%thin==0); m=RF(n_estimators=trees,max_depth=15,random_state=42,n_jobs=NJ,class_weight='balanced').fit(X[t],L[t]); P.append(m.predict(X[v])); Y.append(L[v])
        P,Y=np.concatenate(P),np.concatenate(Y); a.append([(P==Y).mean()*100]+[100*((P==c)&(Y==c)).sum()/(Y==c).sum() for c in (1,2,3)])
    return np.mean(a,0)
NC=('post_rr','rr_asymmetry','compensatory_ratio')      # need the next beat: not known 125 ms after the R peak, when this circuit decides
if os.environ.get('CAUSAL'): NM_=[c for c in NM if c not in NC]
else: NM_=NM
R,L=r,y; sel=[]; w=time.time()
for step in range(8):
    q={c:score(x[:,[NM.index(f) for f in sel+[c]]],[0],60,3)[0] for c in NM_ if c not in sel}; b=max(q,key=q.get); sel.append(b); o=sorted(q.values())[-2]; print(f'{step+1}. {b:22s} accuracy {q[b]:.2f} % (next best {o:.2f}) {time.time()-w:.0f} s',flush=True)
np.savez(f'{R_}/sel_ds1'+('_causal' if os.environ.get('CAUSAL') else '')+'.npz',sel=np.array(sel),names=np.array(NM)); f=lambda a:'accuracy %.2f, recall S %.1f V %.1f F %.1f %%'%tuple(a); print('fold sets 1 to 3, all beats, 200 trees'); print('  8 features found on DS1     ',f(score(x[:,[NM.index(q) for q in sel]],[1,2,3],200,1)),flush=True); print('  all 38 candidates           ',f(score(x,[1,2,3],200,1)),flush=True)
d=np.load(f'{R_}/ds1_inputs.npz'); R,L=d['r'],d['y']; print('  8 features of the circuit   ',f(score(d['x'],[1,2,3],200,1)),flush=True)
