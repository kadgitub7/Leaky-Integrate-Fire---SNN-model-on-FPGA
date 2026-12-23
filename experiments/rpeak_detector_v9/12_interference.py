"""Final v9 model under mains hum, electrode steps, muscle noise bursts and slow gain change. Every beat, clean-signal references."""
from model9_final import *; UP=2; D=load_all(UP); [domref(d,UP) for d in D]; X=[d['x'].copy() for d in D]; n=D[0]['x'].shape[1]; t=np.arange(n)/(FS*UP); rng=np.random.default_rng(5)
def t_(nm,f):
    for d,x in zip(D,X): d['x']=(x+f(x).astype(np.float32)).astype(np.float32)
    print('%-38s'%nm,line(run9(D,F9,UP,workers=1)),flush=True)
t_('clean',lambda x:0*x)
for a in (.01,.02,.05): t_('60 Hz hum %.0f uV peak'%(a*1e3),lambda x:a*np.sin(2*np.pi*60*t[:x.shape[1]])[None]+0*x)
w=np.zeros(n); k=np.arange(20*720,n,30*720); w[k]=rng.choice([-1,1],len(k))*2.; step=np.cumsum(w)
t_('2 mV electrode step every 30 s',lambda x:step[None,:x.shape[1]]+0*x)
t_('baseline wander 0.5 mV at 0.3 Hz',lambda x:.5*np.sin(2*np.pi*.3*t[:x.shape[1]])[None]+0*x)
