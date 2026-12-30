"""drawn front end against the schematic one, same beats: feature minus model at its own FIRE, mV; the difference is what the wiring itself does to the features (the later FIRE is taken out). Writes results/pexdiff.npz. usage: pexdiff.py"""
import os,sys; os.environ['TRIG']='first'; sys.argv=['x']; from cormodel import *
R={c:pairs(c) for c in('tt_v10','tt_v10_pex')}; import re
def rows(c): 
    o={}; fs=[q for q in sorted(glob.glob(f'{R_}/cor_*_{c}.npz'))]; S,W,D,G=R[c]; i=0
    for q in fs:
        z=np.load(q); 
        for b in range(len(z['idx'])): o[re.search(r'cor_(\d+_\d+)_',q)[1],b]=(S[i]-W[i],D[i],S[i]); i+=1
    return o
a,b=rows('tt_v10'),rows('tt_v10_pex'); K=[k for k in b if k in a]; E=np.array([b[k][0]-a[k][0] for k in K])*1e3; np.set_printoptions(precision=1,suppress=True,linewidth=160); print('beat, FIRE later by ms, feature error change mV',NMS)
for k,e in zip(K,E): print(k,round((b[k][1]-a[k][1])*1e3,2),e)
print('mean',E.mean(0)); np.savez(f'{R_}/pexdiff.npz',K=[f'{q[0]}:{q[1]}' for q in K],E=E,dt=[b[k][1]-a[k][1] for k in K])
