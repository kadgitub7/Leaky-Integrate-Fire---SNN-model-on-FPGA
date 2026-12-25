"""random beats of DS2 for the transistor-level end-to-end run: 4 per class N S V F, from different patients where possible (seed 1, no look at any result). prints: record t0 T"""
from sc import *
q=np.random.default_rng(1); C=[(k,i,int(y)) for k in map(str,g.DS2) for r,y_ in [record(k)[1:3]] for i,y in enumerate(y_) if 20<i<len(r)-3 and r[i]-r[i-1]>.42 and r[i+1]-r[i]>.2]
for c in range(4):
    P=[x for x in C if x[2]==c]; used=set(); n=0
    for j in q.permutation(len(P)):
        if P[j][0] in used and len({p[0] for p in P})>len(used): continue
        used.add(P[j][0]); print(P[j][0],round(float(record(P[j][0])[1][P[j][1]])-.40,4),.51,'NSVFQ'[c]); n+=1
        if n==4: break
