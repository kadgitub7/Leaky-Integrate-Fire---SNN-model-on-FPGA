"""usage: seed mode timing_weight secs. Optimises on DS1 only."""
import sys,time; from full import *
seed,mode,wt,secs=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]); rng=np.random.default_rng(seed); UP=2
D=with_ref(load_all(UP),UP); A=[d for d in D if d['rec'] in DS1]; B=[d for d in D if d['rec'] in DS2]; ex=ThreadPoolExecutor(2)
go=lambda S,p:list(ex.map(lambda d:ev(d,p,UP,mode),S))
def cost(p):
    R=go(A,p); t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); return 1.3*t[1]+t[2]+wt*(abs(e-np.median(e))>4).sum()
clip=lambda p:{k:min(max(p[k],LO[k]),HI[k]) for k in KEYS}
pop=[clip({k:P0[k]*math.exp(rng.normal(0,.3*(i>0))) for k in KEYS}) for i in range(14)]
pop=sorted(((cost(p),i,p) for i,p in enumerate(pop)),key=lambda z:z[:2]); t0=time.time(); n=100
while time.time()-t0<secs:
    b,c=(pop[i][2] for i in rng.choice(len(pop),2,replace=False)); base=pop[int(rng.integers(4))][2]
    q=clip({k:base[k]*math.exp((rng.normal(0,.12)+.5*math.log(b[k]/c[k]))*(rng.random()<.45)) for k in KEYS}) if min(min(b.values()),min(c.values()))>0 else clip({k:base[k]*math.exp(rng.normal(0,.12)) for k in KEYS})
    v=cost(q); n+=1
    if v<pop[-1][0]: pop=sorted(pop[:-1]+[(v,n,q)],key=lambda z:z[:2])
p=pop[0][2]; ra,rb=go(A,p),go(B,p)
print('### seed',seed,'mode',mode,'wt',wt,'evals',n-100); print(rep(ra,'DS1')); print(rep(rb,'DS2')); print({k:round(x,4) for k,x in p.items()})
print('worst',sorted([(r[1],r[2],round(float((abs(r[3]-np.median(np.concatenate([q[3] for q in ra+rb])))>4).mean()*100),1),d['rec']) for d,r in zip(A+B,ra+rb)],key=lambda z:-z[0]-z[1])[:8],'(FN,FP,%>4ms,rec)',flush=True)
