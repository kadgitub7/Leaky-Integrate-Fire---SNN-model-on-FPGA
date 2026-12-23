"""Monte Carlo of the v9 model, every beat, SKY130 mismatch from the real netlist areas. usage: chips"""
from model9_final import *
AN,AP=math.hypot(3.356,7.0),math.hypot(5.856,8.0); ota=lambda wn,wp:math.sqrt(2)*math.hypot(AN/math.sqrt(wn),AP/math.sqrt(wp))   # mV, areas in um2
s5,sh,sm=ota(144,144),ota(100,80),ota(140,144); foll=AN/12
SIG=dict(oh=sh,on=sh*2**.5,oc=math.sqrt(1.5*s5**2+2*foll**2),ow=math.sqrt(sm**2+2*foll**2+sh**2),os=.5)   # os: residual after auto-zero (assumed)
sI=math.hypot(AN/math.sqrt(5.3*2),AN/math.sqrt(4*2))/35
def chip(rng):
    g=rng.normal(0,.1); q=dict(F9)
    for k,s in (('f1',1),('t2',-1),('SR',1),('LK',1),('t3',-1),('refr',-1),('fh',1),('tw',-1),('Tw',-1),('I0',1)): q[k]=F9[k]*math.exp(s*g+rng.normal(0,.06))
    q['I0']*=math.exp(rng.normal(0,sI)); q['F']=max(F9['F']+rng.normal(0,foll*1.6),1.); q['k0']*=math.exp(rng.normal(0,.05)); q['G']*=1+rng.normal(0,.02)
    for k,s in SIG.items(): q[k]=rng.normal(0,s)
    return q
if __name__=='__main__':
    UP=2; D=load_all(UP); rng=np.random.default_rng(11); O=[]; print('sigma [mV]',{k:round(v,2) for k,v in SIG.items()},'I0 %.0f%%'%(sI*100),flush=True); L0=None
    for i in range(int(sys.argv[1])+1):
        R=run9(D,F9 if i==0 else chip(rng),UP,workers=1); t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); m=np.median(e); L0=L0 or m
        O.append((*summary(*t),m,(abs(e-m)<=1).mean()*100,(abs(e-L0)<=1).mean()*100))
    print('nominal',np.round(O[0],2)); o=np.array(O[1:]); print('%d chips: Se&PPV pass %.0f%% | Se min %.2f PPV min %.2f | lag %.2f..%.2f ms | within 1 ms: trimmed lag mean %.1f p5 %.1f min %.1f; one common lag mean %.1f p5 %.1f'%(len(o),((o[:,0]>=99.4)&(o[:,1]>=99)).mean()*100,*o[:,:2].min(0),o[:,2].min(),o[:,2].max(),o[:,3].mean(),np.percentile(o[:,3],5),o[:,3].min(),o[:,4].mean(),np.percentile(o[:,4],5)))
