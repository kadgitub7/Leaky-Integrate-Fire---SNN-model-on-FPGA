from t_fe import *; from amp import amplifier; import time
t=time.time(); print('last t',end=' ');a,d=one(('100',60,0,1.5+float(sys.argv[1])*1e-3)); el=time.time()-t; T=1.5; t,o=d[:,0],d[:,3]; x=record('100')[0][int(60*FU):int((60+T)*FU),0]*1e-3; n=0
y,r=amplifier('100',0,x=x[n:],vr=d[-1,11]); u=np.arange(len(y))/FU+n/FU; O=np.interp(u,t,o); w=u>.05; q=(y-O)[w]
print(os.environ.get('RT'),os.environ.get('VT'),os.environ.get('TR'),'steps',len(t),t[-1],f'{el:.0f} s | misfit start {q[:50].mean()*1e3:.2f} end {q[-50:].mean()*1e3:.2f} mV, rms about line {np.std(q-np.polyval(np.polyfit(u[w],q,1),u[w]))*1e3:.2f}, slope {np.polyfit(O[w],y[w],1)[0]:.4f}')
