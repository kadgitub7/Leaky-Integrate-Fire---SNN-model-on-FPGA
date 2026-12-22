"""Robust, cross-validated tuning of the circuit-equation model.
5 independent lineages: 4 folds (each never sees its held-out patients) + 'all' (the design that is built).
Every candidate is scored at nominal and 3 mismatch corners. usage: secs threads"""
import sys,time,json; from batch import *
secs,thr=float(sys.argv[1]),int(sys.argv[2]); UP=1; rng=np.random.default_rng(7)
D=with_ref(load_all(UP),UP); R=[d['rec'] for d in D]; ex=ThreadPoolExecutor(thr)
grp=[r for r in R if r!=202]; perm=np.random.default_rng(0).permutation(grp); fold={int(r):i%4 for i,r in enumerate(perm)}; fold[202]=fold[201]; fv=np.array([fold[r] for r in R])
V=['f1','t2','SR','F','LK','t3','refr','k0']  # SR>=20*G is the tall-T rule (record 113)
lo=dict(k0=.7,f1=3,t2=.003,SR=2000,F=5,LK=5,t3=.03,refr=.18); hi=dict(k0=1.3,f1=15,t2=.012,SR=20000,F=60,LK=250,t3=.8,refr=.3)
def corners(p): return [p,{**p,'oc':2.5,'f1':p['f1']*1.2,'t3':p['t3']*.8,'ol':1.},{**p,'oc':-2.5,'f1':p['f1']*.8,'SR':p['SR']*.75,'on':3.},{**p,'G':p['G']*.8,'LK':p['LK']*1.3,'t2':p['t2']*1.25,'ol':-1.}]
def evalb(ps):   # 8 candidates -> (8,4,44,6)
    q=[c for p in ps for c in corners(p)]; A=np.array(list(ex.map(lambda d:runK(d,q,UP),D))); return A.transpose(1,0,2).reshape(8,4,len(D),6)
def cost(A,mask): c=(1.3*A[...,1]+A[...,2]+.05*A[...,3])[...,mask].sum(-1); return (2*c[:,0]+c[:,1:].sum(1))/5
fix=lambda q:{**q,**{k:float(min(max(q[k],lo[k]),hi[k])) for k in V}}
S={**C0,'G':100.,'phi':39.,'f1':5.1,'t2':.004,'F':12.,'SR':2300.,'LK':65.,'t3':.165,'refr':.21}
L=[dict(mask=(fv!=f) if f<4 else np.ones(len(R),bool),pop=[]) for f in range(5)]; t0=time.time(); n=0
init=[[fix({**S,**{k:S[k]*math.exp(rng.normal(0,.35)) for k in V}}) for _ in range(8)] for _ in range(3)]
for b in init:
    A=evalb(b)
    for l in L: l['pop']+=[(c,n+i,p,A[i]) for i,(c,p) in enumerate(zip(cost(A,l['mask']),b))]
    n+=8
it=0
while time.time()-t0<secs:
    l=L[it%5]; it+=1; l['pop']=pop=sorted(l['pop'],key=lambda z:z[:2])[:12]; Q=[]
    for _ in range(8):
        i,j=rng.choice(len(pop),2,replace=False); base=pop[int(rng.integers(4))][2]
        Q.append(fix({**base,**{k:base[k]*math.exp((rng.normal(0,.1)+.6*math.log(pop[i][2][k]/pop[j][2][k]))*(rng.random()<.6)) for k in V}}))
    A=evalb(Q); l['pop']+=[(c,n+i,q,A[i]) for i,(c,q) in enumerate(zip(cost(A,l['mask']),Q))]; n+=8
print('evaluated',n,'candidates x4 corners'); T=np.zeros(3)
for f,l in enumerate(L):
    c,_,p,A=min(l['pop'],key=lambda z:z[:2]); te=~l['mask']
    if f<4:
        t=A[0][te].sum(0)[:3]; T+=t; print('fold',f,'held-out',[r for r,m in zip(R,te) if m],'Se %.2f PPV %.2f'%summary(*t),{k:round(p[k],4) for k in V})
    else:
        print('CROSS-VALIDATED Se %.2f PPV %.2f'%summary(*T))
        for i,nm in enumerate(['nominal','corner1','corner2','corner3']): print('ALL-fit',nm,'Se %.2f PPV %.2f'%summary(*A[i].sum(0)[:3]))
        print({k:round(p[k],4) for k in V}); print('worst nominal',sorted([(int(a[1]),int(a[2]),r) for a,r in zip(A[0],R)],key=lambda z:-z[0]-z[1])[:8]); json.dump(p,open(os.path.join(HERE,'design_params.json'),'w'),indent=1)
