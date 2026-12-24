"""Re-trigger amplitude path: high-pass corner between beats (fq) vs clean / wander / electrode steps / noise. All records, every beat."""
from model9_final import *; UP=2; D=load_all(UP); [domref(d,UP) for d in D]; X=[d['x'].copy() for d in D]; n=max(x.shape[1] for x in X); t=np.arange(n)/(FS*UP); rng=np.random.default_rng(5)
w=np.zeros(n); k=np.arange(20*720,n,30*720); w[k]=rng.choice([-1,1],len(k))*2.; step=np.cumsum(w)
C=[('clean',lambda x:0*x),('wander .5 mV .3 Hz',lambda x:.5*np.sin(2*np.pi*.3*t[:x.shape[1]])[None]+0*x),('2 mV steps',lambda x:step[None,:x.shape[1]]+0*x)]
if __name__=='__main__':
    for c,f in C:
        for d,x in zip(D,X): d['x']=(x+f(x)).astype(np.float32)
        for fq in (.35,1.,2.,4.,8.): print('%-20s fq %.2f'%(c,fq),line(run9(D,{**F9,'fq':fq},UP,workers=1)),flush=True)
