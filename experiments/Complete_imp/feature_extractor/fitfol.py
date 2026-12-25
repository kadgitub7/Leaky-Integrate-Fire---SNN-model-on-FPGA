"""refit of the follower of each lead in the twin on the transistor end-to-end runs (real amplifiers, final capacitors). usage: fitfol.py run ..."""
from sc import *; import json; from scipy.optimize import minimize
SV='trig go vcm vb f0 f1 f2 f3 f4 f5 f6 f7 e0 e1'.split(); W=[]
def STATE(k,k0):   # follower level the run was started from (twin at the time the run was made: old amplifier files)
    return fbase(k,'final',0.)[k0]
for tag in sys.argv[1:]:
    z=np.load(f'{R_}/{tag}.npz'); k=str(z['rec']); t0=float(z['t0']); d=np.loadtxt(f"{os.environ['TEMP']}/clf2/{tag}.txt",skiprows=1); t=d[:,0]; k0=int(t0*FU); n=int((float(z['go'][0])+5e-5)*FU); u=np.arange(n)/FU
    src=open('e2e.py').read(); i=src.index('SV=['); SVx=eval(src[i+3:src.index('\n',i)]); R=record(k)[1]; j=int(np.searchsorted(R,t0)); I=STATE(k,k0)
    for l,q in ((0,'v(ecg0)'),(1,'v(o1)')): W.append((tag,l,np.interp(u,t,d[:,1+SVx.index(q)]),n,np.interp(u,t,d[:,13+l]-d[:,3]),busy_(k,k0+n)[k0:],I[l]/.973))
def res(l,p):   # each window starts from a guessed high-pass state, so a decaying start-up error (114 ms) is fitted per run and taken out
    s0,s1,v,g,of=p; o=[]
    for tag,l_,o1,n,y,b,h0 in W:
        if l_==l: e=(g*fol2(hp3(o1,1/FU,.652,.0742,.9894,0.,h0),1/FU,s0,s1,v,b)+of-y)[int(.06*FU):]; x=np.exp(-np.arange(len(e))/FU/.114); A=(e@x-e.mean()*0)/(x@x); A=np.polyfit(x,e,1)[0]; o.append((tag,e-A*x))
    return o
U=np.array([20,20,.03,1.,.01])
for l in (0,1):
    f=lambda q:np.mean([np.mean(e**2) for _,e in res(l,q*U)])*1e6+(1e4 if min(q[:3])<.1 else 0); p=min((minimize(f,x0,method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-4,maxiter=700)) for x0 in ((1.5,2.5,1.1,.97,0),(3,6,1.1,.97,.1),(2,8,1,.97,0))),key=lambda q:q.fun)
    print('lead',l,'(slew idle, slew busy, nVt, gain, offset) =',(p.x*U).round(4).tolist(),'rms mV',round(p.fun**.5,2)); print('   per run rms, mean, max',[(t[4:-3],round(e.std()*1e3,2),round(e.mean()*1e3,1),round(abs(e).max()*1e3,1)) for t,e in res(l,p.x*U)],flush=True)
