from amp import *; from scipy.optimize import minimize; RUN=os.path.join(os.environ['TEMP'],'clf2'); D=[]
for k,t0,l,T in (('100',60,0,5),('208',60,0,5),('207',200,0,5),('119',60,1,5)): d=np.loadtxt(f'{RUN}/fe{k}_{l}_{t0}.txt'); u=np.arange(int(T*FU))/FU; D.append((record(k)[0][int(t0*FU):int((t0+T)*FU),l]*1e-3,np.interp(u,d[:,0],d[:,3]),d[-1,11]))
def f(p,show=False):
    s=[]
    for x,O,vr in D: y,_=fe(x,1/FU,CIN,p[1]*CF,p[0]*1e-12,PV,PI,OD,OV,vr,p[2],True,15e-12,2e-15*140*140,.108,0); q=(y-O)[72:-2]; s.append((q.std(),abs(q-q.mean()).max(),q.mean(),np.polyfit(O[72:],y[72:],1)[0]))
    if show: print(p,np.round(np.array(s)*1e3,2))
    return np.mean([a[0] for a in s])*1e3
r=minimize(f,[3,1.05,150],method='Nelder-Mead',options=dict(maxiter=60,initial_simplex=[[3,1.05,150],[1,1.05,150],[3,1.2,150],[3,1.05,100]])); print(r.fun); f(r.x,True)
