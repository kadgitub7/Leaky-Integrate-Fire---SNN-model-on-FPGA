"""Fit the slope-sensor ODE to transistor waveforms: Cf ds/dt = -Cd du/dt - Ifb*tanh((s-o)/D) - clamp(s), plus comparator delay."""
from importlib import import_module; b=import_module('02_slope_block'); from model9 import *; from spice_tools import RUN
from scipy.optimize import least_squares
@njit(cache=True)
def slope(u,dt,Cd,Cf,I,D,Ip,In,nv,o):
    s=np.zeros(len(u)); v=0.
    for i in range(1,len(u)):
        a=-Cd*(u[i]-u[i-1])/dt
        for _ in range(8):   # sub-steps, linearised clamp for stability
            c=Ip*(math.exp(min(v/nv,12))-1) if v>0 else -In*(math.exp(min(-v/nv,12))-1); g=(Ip if v>0 else In)/nv*math.exp(min(abs(v)/nv,12))+I/D
            v+=dt/8*(a-I*math.tanh((v-o)/D)-c)/(Cf+dt/8*g)
        s[i]=v
    return s
if __name__=='__main__':
    t,v,R=b.stim(); up=4; tt=np.arange(0,t[-1],1/(2880*up)); u=np.interp(tt,t,v); S={}
    CF={'v8':(.2,16.),'L20':(.77,30.),'L13':(1.18,46.2),'L9':(1.636,63.8),'L13_half':(1.18,46.2)}
    for k in CF: a=np.loadtxt(os.path.join(RUN,'b2_%s_0.txt'%k),skiprows=1); S[k]=(np.interp(tt,a[:,0],a[:,1])-.42)*1e3,a
    w=(tt>.4)
    def f(q,full=False):
        gi,D,lIp,lIn,nv,Cp,o=q; r=[]; E={}
        for k,(cf,I) in CF.items():
            if k=='L13_half' and not full: continue
            s=slope(u,1/(2880*up),4.,cf+Cp,I*gi*1e3,D,math.exp(lIp),math.exp(lIn),nv,0.)+o; r.append((s-S[k][0])[w][::5]/(3+abs(S[k][0][w][::5])*.1)); E[k]=s
        return E if full else np.concatenate(r)
    q=least_squares(f,[1.,78.,2.,2.,39.,.05,.9],x_scale=[1,50,3,3,30,.3,1],bounds=([.4,40,-12,-12,25,0,-5],[2,140,12,12,70,1.,5])).x
    print('gi D lnIp lnIn nv Cp o',q.round(3)); E=f(q,True)
    for k in CF:
        s=E[k]; a=S[k][1]; res=(s-S[k][0])[w]; print(k,'rms %.2f mV of peak %.0f'%(res.std(),abs(S[k][0][w]).max()))
        T=a[:,0]; e=T[1:][np.diff((a[:,2]>.45).astype(int))!=0]; z=tt[1:][np.diff((s>0).astype(int))!=0]; zs=T[1:][np.diff((a[:,1]>.42).astype(int))!=0]
        n=lambda A,x:1e3*(A[np.argmin(abs(A-x-.0015))]-x); print('   sp  ',np.array([n(e,x) for x in np.concatenate(R)]).round(2).tolist()); print('   s=0 ',np.array([n(zs,x) for x in np.concatenate(R)]).round(2).tolist()); print('   model',np.array([n(z,x) for x in np.concatenate(R)]).round(2).tolist())
    json.dump(q.tolist(),open('results/slope_fit.json','w'))
