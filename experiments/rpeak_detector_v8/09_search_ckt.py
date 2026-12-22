"""usage: seed G secs. Optimises on DS1 only; DS2 only reported."""
import sys,time,json; from batch import *
seed,G,secs=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); rng=np.random.default_rng(seed); UP=2; K=16
D=with_ref(load_all(UP),UP); A=[d for d in D if d['rec'] in DS1]; B=[d for d in D if d['rec'] in DS2]; ex=ThreadPoolExecutor(2)
V=['f1','t2','SR','F','LK','t3','refr']
lo=dict(f1=3,t2=.002,SR=300,F=3,LK=2,t3=.03,refr=.18); hi=dict(f1=20,t2=.015,SR=30000,F=160,LK=400,t3=.8,refr=.3)
def costs(ps):
    T=np.sum(list(ex.map(lambda d:runK(d,ps,UP),A)),0); return 1.3*T[:,1]+T[:,2]+.05*T[:,3]
S={**C0,'G':G,'F':40*G/125}
fix=lambda q:{**q,**{k:min(max(q[k],lo[k]),hi[k]) for k in V}}
ps=[fix({**S,**{k:S[k]*math.exp(rng.normal(0,.4)) for k in V}}) for _ in range(48)]; pop=[]; n=0; t0=time.time()
for i in range(0,48,K): pop+=[(c,n+i+j,p) for j,(c,p) in enumerate(zip(costs(ps[i:i+K]),ps[i:i+K]))]
n=100; pop=sorted(pop,key=lambda z:z[:2])[:20]
while time.time()-t0<secs:
    Q=[]
    for _ in range(K):
        b,c=(pop[i][2] for i in rng.choice(len(pop),2,replace=False)); base=pop[int(rng.integers(6))][2]
        Q.append(fix({**base,**{k:base[k]*math.exp((rng.normal(0,.1)+.6*math.log(b[k]/c[k]))*(rng.random()<.6)) for k in V}}))
    for c,q in zip(costs(Q),Q): n+=1; pop.append((c,n,q))
    pop=sorted(pop,key=lambda z:z[:2])[:20]
p=pop[0][2]; go=lambda S:list(ex.map(lambda d:evc(d,p,UP),S)); ra,rb=go(A),go(B)
bt=np.sum([runK(d,[p],UP)[0] for d in A],0); print('### G',G,'evals',n-100,'batch-vs-scalar DS1 FN/FP',bt[1:3],np.sum([r[1:3] for r in ra],0))
print(rep(ra,'DS1'),own(ra)); print(rep(rb,'DS2'),own(rb)); print(rep(ra+rb,'ALL'),own(ra+rb)); print({k:round(p[k],4) for k in V})
print('worst',sorted([(r[1],r[2],d['rec']) for d,r in zip(A+B,ra+rb)],key=lambda z:-z[0]-z[1])[:8],flush=True)
json.dump(p,open(os.path.join(CACHE,f's9_{int(G)}.json'),'w'))
