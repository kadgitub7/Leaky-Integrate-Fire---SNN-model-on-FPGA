"""Random-restart evolutionary search on DS1 only; DS2 is reported, never optimised. usage: 03_search.py seed one|two secs"""
import sys,time; from model import *
seed,two,secs=int(sys.argv[1]),sys.argv[2]=='two',float(sys.argv[3]); rng=np.random.default_rng(seed); UP=1
D=load_all(UP); A=[d for d in D if d['rec'] in DS1]; B=[d for d in D if d['rec'] in DS2]
ex=ThreadPoolExecutor(2)
def tot(R): return np.sum([r[:3] for r in R],0)
def cost(p): t=tot(run(A,p,ex,UP)); return 1.3*t[1]+t[2]
def clip(p):
    if not two: p['g2']=0.
    return {k:min(max(p[k],LO[k]),HI[k]) if not(k=='g2' and not two) else 0. for k in KEYS}
pop=[clip({k:P0[k]*math.exp(rng.normal(0,.5)) for k in KEYS}) for _ in range(14)]
pop=sorted(((cost(p),i,p) for i,p in enumerate(pop)),key=lambda z:z[:2]); t0=time.time(); n=100
while time.time()-t0<secs:
    a,b,c=(pop[i][2] for i in rng.choice(len(pop),3,replace=False)); base=pop[int(rng.integers(4))][2]
    q={k:base[k]*math.exp((rng.normal(0,.15)+.5*math.log((b[k]+1e-6)/(c[k]+1e-6)))*(rng.random()<.5)) for k in KEYS}
    q=clip(q); v=cost(q); n+=1
    if v<pop[-1][0]: pop=sorted(pop[:-1]+[(v,n,q)],key=lambda z:z[:2])
v,_,p=pop[0]; ra,rb=run(A,p,ex,UP),run(B,p,ex,UP); a,b=tot(ra),tot(rb)
print('seed',seed,sys.argv[2],'evals',n-100,'DS1 Se %.2f PPV %.2f'%summary(*a),'| DS2 Se %.2f PPV %.2f'%summary(*b),'| ALL Se %.2f PPV %.2f'%summary(*(a+b)))
print({k:round(x,4) for k,x in p.items()})
print('worst',sorted([(int(r[1]),int(r[2]),d['rec']) for d,r in zip(A+B,ra+rb)],key=lambda z:-z[0]-z[1])[:9],'(FN,FP,rec)',flush=True)
