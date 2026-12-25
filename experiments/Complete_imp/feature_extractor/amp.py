"""Physical model of the frontend amplifier fe9: capacitor charge balance, measured OTA curve and pseudo-resistor current, output pole, saturation recovery. Then the feature path's own high-pass and follower."""
from ftwin import *; from numba import njit
R_=os.path.join(HERE,'results'); _pr=np.load(f'{R_}/pr_tt_37.npy'); _o=np.load(f'{R_}/otadc.npy'); _o2=np.load(f'{R_}/otadc2.npy')
PV=np.linspace(-.6,.6,1201); PI=-np.interp(PV,_pr[:,0],_pr[:,1]); PI[PV>.3]=PI[np.searchsorted(PV,.3)]*np.exp((PV[PV>.3]-.3)/.12); PI[PV<-.3]=PI[np.searchsorted(PV,-.3)]*np.exp((-.3-PV[PV<-.3])/.12)
OD=np.linspace(-4e-3,4e-3,1601); OV=np.interp(OD,_o[:,0],_o[:,1]); OV2=np.interp(OD,_o2[:,0],_o2[:,1])     # out against ip-im
fp=lambda w:2e-15*w*w+.38e-15*2*w+.38e-15*2*w*0
CIN,CF=2e-15*120*120+.38e-15*240,2e-15*49+.38e-15*14      # feedback capacitor 7x7 um since the detector team's change of 24 December (gain 80 -> 95)
PAR=((5.67e-12,153.,.985),(7.88e-12,97.,1.124))      # stray capacitance at the OTA input, bandwidth Hz, feedback-capacitor factor, of lead 1 and lead 2: fitamp2.py, 0.1-0.35 and 0.6-1.1 mV rms against transistor runs
@njit(cache=True)
def fe(x,dt,Cin,Cf,Cp,PV,PI,OD,OV,vr,fl,rec,Im,Cl,vm,start):
    n=len(x); out=np.empty(n); rst=np.zeros(n,np.uint8); a=np.exp(-2*np.pi*fl*dt); dv=PV[1]-PV[0]; do=OD[1]-OD[0]
    ip=im=vr; o=vr; y=vr; lp=vr; r=False
    f=lambda d:np.interp(d,OD,OV)
    Qp=(Cin+Cf+Cp)*ip-Cin*(x[0]/2)-Cf*vr; d0=(vr-OV[0]); 
    k0=0.
    lo,hi=OD[0],OD[-1]
    for _ in range(40):
        mid=(lo+hi)/2
        if f(mid)<vr: lo=mid
        else: hi=mid
    k0=(lo+hi)/2; im=ip-k0; Qm=(Cin+Cf+Cp)*im+Cin*(x[0]/2)-Cf*vr
    for i in range(n):
        if r:
            ip=vr; im=vr-k0; o=vr; Qp=(Cin+Cf+Cp)*ip-Cin*x[i]/2-Cf*vr; Qm=(Cin+Cf+Cp)*im+Cin*x[i]/2-Cf*o; rst[i]=1
        else:
            j=min(max((vr-ip-PV[0])/dv,0),len(PV)-2); k=int(j); Qp+=dt*(PI[k]+(PI[k+1]-PI[k])*(j-k)); j=min(max((o-im-PV[0])/dv,0),len(PV)-2); k=int(j); Qm+=dt*(PI[k]+(PI[k+1]-PI[k])*(j-k))
            ip=(Qp+Cin*x[i]/2+Cf*vr)/(Cin+Cf+Cp); lo,hi=OD[0],OD[-1]
            for _ in range(22):           # im from its charge with out = f(ip-im)
                mid=(lo+hi)/2; j=(mid-OD[0])/do; k=min(int(j),len(OD)-2); ov=OV[k]+(OV[k+1]-OV[k])*(j-k)
                if (Cin+Cf+Cp)*(ip-mid)+Cin*x[i]/2-Cf*ov>Qm: lo=mid
                else: hi=mid
            im=ip-lo; o=ov
        y+=(1-a)*(o-y); out[i]=y
        lp+=dt*Im/Cl*np.tanh((y-lp)/.0695)
        if rec: r=abs(lp-vr)>vm if not r else abs(lp-vr)>vm*.8
    return out,rst
def amplifier(k,lead,vr=.393,rec=True,x=None,par=None,start=None):
    x=record(k)[0][:,lead]*1e-3 if x is None else x; Cp,fl,cf=par or PAR[lead]
    return fe(x,1/FU,CIN,cf*CF,Cp,PV,PI,OD,(OV,OV2)[lead],vr if start is None else start,fl,rec,15e-12,2e-15*140*140,.108,0)
if __name__=='__main__':
    import glob; RUN=os.path.join(os.environ['TEMP'],'clf2')
    for k,t0,l,T in (('100',60,0,5),('208',60,0,5),('207',200,0,5),('119',60,1,5)):
        f=f'{RUN}/fe{k}_{l}_{t0}.txt'
        if not os.path.exists(f): continue
        d=np.loadtxt(f); t,o=d[:,0],d[:,3]; e=d[:,1]; x=record(k)[0][int(t0*FU):int((t0+T)*FU),l]*1e-3; n=0; y,r=amplifier(k,l,x=x[n:],vr=d[-1,11]); u=np.arange(len(y))/FU+n/FU; O=np.interp(u,t,o); w=u>.05; q=y[w]-O[w]; E=np.interp(u,t,e)
        P=np.polyfit(O[w],E[w],1); print(k,'lead',l,f'out {O[w].min():.3f}..{O[w].max():.3f} model misfit mean {q.mean()*1e3:.1f} rms {q.std()*1e3:.2f} max {abs(q).max()*1e3:.1f} mV, slope {np.polyfit(O[w],y[w],1)[0]:.3f} | follower gain {P[0]:.3f} shift {np.mean(O[w]-E[w])*1e3:.0f} mV, residual {np.std(E[w]-np.polyval(P,O[w]))*1e3:.2f}')
