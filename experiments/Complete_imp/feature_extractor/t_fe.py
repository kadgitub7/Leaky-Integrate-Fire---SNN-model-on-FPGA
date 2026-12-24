"""front-end amplifier of the frontend team (fe9) on real ECG, against the linear twin. usage: t_fe.py record start lead ..."""
from fx import *; from concurrent.futures import ThreadPoolExecutor
def one(a):
    k,t0,lead,T=a; t,x=ecg(k,t0,T,lead); vr=.391
    d=run(f'fe{k}_{lead}_{int(t0)}'+('' if T==int(T) else f'_{T*1000:.0f}'),f"""* fe
{lib('tt')}
{SLOW}
.temp 37
{v9('smt','nor2','nand2','inv','fe9')}
Vdd vdd 0 .9
I0 0 vb 95p
{DIO}
{pwl('ep','ep0',t,.3+x/2)}
{pwl('en','en0',t,.3-x/2)}
{front(0)}
Cl ecg0 0 12p
.ic v(vb)=.298 v(vdd)=.9
{ics(0,x[0])}
{FORCE}
{presets(0)}
.tran 1m {T} 0 1m uic
.control
run
wrdata @OUT@ v(ecg0) v(xfe0.out) v(rs0) v(vb) i(vdd) v(xfe0.vr)
quit
.endc
.end
""",timeout=int(os.environ.get('TO','1500'))); return a,d
if __name__=='__main__':
    J=[('100',60,0,5),('208',60,0,5),('207',200,0,5),('119',60,1,5)]
    for (k,t0,l,T),d in ThreadPoolExecutor(4).map(one,J):
        s,_,_=record(k); e=amp(s)[:,l]; t=d[:,0]; q=d[:,1::2]; u=np.arange(1,T-.01,.002); y=np.interp(u,t,q[:,0]); z=np.interp(u+t0,np.arange(len(e))/FU,e)*1e-3; A=np.c_[z,np.ones(len(z))]; c_,_,_,_=np.linalg.lstsq(A,y,rcond=None); r=y-A@c_
        print(k,t0,'lead',l,f'gain {c_[0]:.1f} centre {c_[1]*1e3:.0f} mV | input {z.min()*1e3:.2f} to {z.max()*1e3:.2f} mV, output {y.min():.3f} to {y.max():.3f} | misfit rms {r.std()*1e3:.1f} mV max {abs(r).max()*1e3:.1f} | reset active {np.mean(q[t>.1,2]>.45)*100:.1f} % | supply {-np.interp(u,t,q[:,4]).mean()*1e9:.2f} nA, vb {q[-1,3]*1e3:.0f} mV, vr {q[-1,5]*1e3:.0f}',flush=True)
