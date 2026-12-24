from t_fe import *; from amp import amplifier; import fx,time
V={'base':lambda n:n,'sparse':lambda n:n.replace(' klu',''),'trap':lambda n:n.replace('method=gear','method=trap'),'noshunt':lambda n:n.replace('cshunt=1e-15',''),'fine':lambda n:n.replace('.tran 1m','.tran .1m').replace('0 1m uic','0 .05m uic'),'gear1':lambda n:n.replace('method=gear','method=gear maxord=1')}
nm=sys.argv[1]; T=.6; t=time.time(); r0=run
def run(name,net,**k): return r0('v'+nm,V[nm](net),**k)
import t_fe; t_fe.run=run; a,d=t_fe.one(('100',60.9,0,T)); t_,o=d[:,0],d[:,3]; x=record('100')[0][int(60.9*FU):int((60.9+T)*FU),0]*1e-3; y,r=amplifier('100',0,x=x,vr=d[-1,11]); u=np.arange(len(y))/FU; O=np.interp(u,t_,o); w=u>.05; q=(O-y)[w]*1e3; print(nm,len(t_),f'{time.time()-t:.0f}s misfit rms {q.std():.2f} mean {q.mean():.2f}, peak {np.ptp(O[w])*1e3:.1f} vs {np.ptp(y[w])*1e3:.1f}',q[::60].round(1))
