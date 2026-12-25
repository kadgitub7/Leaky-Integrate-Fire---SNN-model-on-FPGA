from cmpfx import *; from scipy.optimize import minimize
@njit(cache=True)
def hp3(o,dt,s,ut,off,g,sk):
    y=np.empty(len(o)); h=off
    for i in range(len(o)):
        if i: h+=g*(o[i]-o[i-1])
        x=h-off; h-=s*dt*np.tanh(x/ut)*(1+sk*np.tanh(x/ut)); y[i]=h
    return y
D=[]
for tag,k,t0 in (('fx_208_tt','208',1070.3),('fx_200_tt','200',1742.29),('fx_201_tt','201',476.04)):
    t,C,r=load(tag); o=np.load(f'{R_}/rec/amp_{k}.npz')['o'][int(t0*FU):int((t0+t[-1])*FU)].astype(float)*.985; u=np.arange(len(o))/FU
    for l in (0,1): D.append((o[:,l],np.interp(u,t,C[f'e{l}']-C['vcm']),np.interp(u,t,C[f'h{l}']-C['vh'])))
def f(p,j,show=0):
    s=[]
    for d in D: q=(d[j]-hp3(d[0],1/FU,abs(p[0]),abs(p[1]),p[2]*1e-3,p[3],p[4]))[1000:]; s.append(q.std()+abs(q.mean()))
    return np.array(s)*1e3 if show else np.mean(s)*1e3
for j,n in ((2,'high-pass node'),(1,'after follower')):
    r=minimize(f,[.6,.07,.5,.95,0],args=(j,),method='Nelder-Mead',options=dict(maxiter=400,xatol=1e-4,fatol=1e-4)); p=r.x; print(n,'slew %.3f V/s, 2nVt %.4f, offset %.2f mV, gain %.4f, skew %.3f -> corner %.2f Hz | misfit mV'%(*p,p[0]/p[1]/2/np.pi),f(p,j,1).round(2))
@njit(cache=True)
def fol(h,dt,s,vt):   # source follower with capacitive load: exponential device pulls up, constant current pulls down (exact solution per step)
    a=np.exp(-s*dt/vt); z=np.exp(h[0]/vt); y=np.empty(len(h))
    for i in range(len(h)): x=np.exp(h[i]/vt); z=x+(z-x)*a; y[i]=vt*np.log(z)
    return y
def ff(p,show=0):
    s=[]
    for d in D: q=(d[1]-p[2]*fol(hp3(d[0],1/FU,.652,.0742,.15e-3,.9894,0.),1/FU,abs(p[0]),abs(p[1]))-p[3]*1e-3)[1000:]; s.append(np.sqrt((q**2).mean()))
    return np.array(s)*1e3 if show else np.mean(s)*1e3
r=minimize(ff,[50,.035,1.,0.],method='Nelder-Mead',options=dict(maxiter=600,xatol=1e-4,fatol=1e-4)); print('follower: slew %.1f V/s, nVt %.4f, gain %.4f offset %.2f mV'%tuple(r.x),ff(r.x,1).round(2))
