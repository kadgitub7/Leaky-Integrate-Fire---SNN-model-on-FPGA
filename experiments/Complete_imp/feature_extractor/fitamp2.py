"""fit of the amplifier model (stray input capacitance, feedback capacitor, bandwidth) to the transistor end-to-end runs, both leads. usage: fitamp2.py run ..."""
from sc import *; import amp; from scipy.optimize import minimize
src=open('e2e.py').read(); i=src.index('SV=['); SVx=eval(src[i+3:src.index('\n',i)]); D=([],[])
for tag in sys.argv[1:]:
    z=np.load(f'{R_}/{tag}.npz'); k=str(z['rec']); t0=float(z['t0']); d=np.loadtxt(f"{os.environ['TEMP']}/clf2/{tag}.txt",skiprows=1); t=d[:,0]; k0=int(t0*FU); n=int(t[-1]*FU)-2; u=np.arange(n)/FU; s=record(k)[0][k0:k0+n]*1e-3
    for l,q in ((0,'v(ecg0)'),(1,'v(o1)')): D[l].append((k,s[:,l],np.interp(u,t,d[:,1+SVx.index(q)])))
def err(p,l,show=False):
    o=[]
    for k,x,y in D[l]:
        m=amp.fe(x,1/FU,amp.CIN,p[2]*amp.CF,p[0]*1e-12,amp.PV,amp.PI,amp.OD,(amp.OV,amp.OV2)[l],.391,p[1],False,15e-12,2e-15*140*140,.108,0)[0]*(.985 if l==0 else 1); e=(y-m)[int(.1*FU):int(.48*FU)]; o.append((k,round(e.std()*1e3,2),round(np.polyfit(m[int(.1*FU):int(.48*FU)],y[int(.1*FU):int(.48*FU)],1)[0],3)))
    if show: print('lead',l+1,'Cp %.2f pF, bandwidth %.0f Hz, Cf x %.3f'%tuple(p),'| run, rms mV, gain ratio',o,flush=True)
    return np.sqrt(np.mean([a[1]**2 for a in o]))
for l in (0,1):
    err((5.31,157. if l==0 else 80.,1.),l,True); r=minimize(err,(5.3,100,1.),args=(l,),method='Nelder-Mead',options=dict(maxiter=70,xatol=1e-2,fatol=1e-3,initial_simplex=[(5.3,100,1.),(3,100,1.),(5.3,160,1.),(5.3,100,1.1)])); err(r.x,l,True)
