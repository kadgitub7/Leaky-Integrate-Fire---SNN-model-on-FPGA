"""usage: seed timing_weight secs lead_amp(0/1). DS1 only."""
import sys,time,json; from v8 import *
seed,wt,secs,ua=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); rng=np.random.default_rng(seed); UP=2
D=with_ref(load_all(UP),UP); A=[d for d in D if d['rec'] in DS1]; B=[d for d in D if d['rec'] in DS2]; ex=ThreadPoolExecutor(2)
go=lambda S,p:list(ex.map(lambda d:ev8(d,p,UP),S))
def cost(p):
    R=go(A,p); t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); return 1.3*t[1]+t[2]+wt*(abs(e-np.median(e))>4).sum()
P0['a']=.09*ua
clip=lambda p:{k:min(max(p[k],LO[k]),HI[k]) for k in KEYS}
pop=[clip({k:P0[k]*math.exp(rng.normal(0,.25*(i>0))) for k in KEYS}) for i in range(14)]
pop=sorted(((cost(p),i,p) for i,p in enumerate(pop)),key=lambda z:z[:2]); t0=time.time(); n=100
while time.time()-t0<secs:
    b,c=(pop[i][2] for i in rng.choice(len(pop),2,replace=False)); base=pop[int(rng.integers(4))][2]
    q=clip({k:base[k]*math.exp((rng.normal(0,.12)+.5*math.log((b[k]+1e-9)/(c[k]+1e-9)))*(rng.random()<.35)) for k in KEYS})
    v=cost(q); n+=1
    if v<pop[-1][0]: pop=sorted(pop[:-1]+[(v,n,q)],key=lambda z:z[:2])
p=pop[0][2]; ra,rb=go(A,p),go(B,p); m=np.median(np.concatenate([q[3] for q in ra+rb]))
print('### seed',seed,'wt',wt,'amp',ua,'evals',n-100); print(rep(ra,'DS1')); print(rep(rb,'DS2')); print({k:round(x,4) for k,x in p.items()})
print('worst det',sorted([(r[1],r[2],d['rec']) for d,r in zip(A+B,ra+rb)],key=lambda z:-z[0]-z[1])[:7],'worst timing',sorted([(round(float((abs(r[3]-m)>4).mean()*100),1),d['rec']) for d,r in zip(A+B,ra+rb)])[::-1][:8],flush=True)
json.dump(p,open(os.path.join(CACHE,f's6_{seed}.json'),'w'))
