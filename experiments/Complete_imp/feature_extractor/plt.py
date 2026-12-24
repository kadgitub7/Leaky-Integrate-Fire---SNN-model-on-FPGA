from amp import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
RUN=os.path.join(os.environ['TEMP'],'clf2'); F,ax=p.subplots(3,1,figsize=(13,10))
for A,(k,t0,l,T) in zip(ax,(('100',60,0,4),('208',60,0,4),('207',200,0,4))):
    d=np.loadtxt(f'{RUN}/fe{k}_{l}_{t0}.txt'); t,o=d[:,0],d[:,3]; x=record(k)[0][int(t0*FU):int((t0+T)*FU),l]*1e-3; n=int(.02*FU); y,r=amplifier(k,l,x=x[n:],vr=d[-1,11]); u=np.arange(len(y))/FU+n/FU
    A.plot(t,o,label='spice out'); A.plot(u,y,label='model'); A.plot(u,.39+(x[n:]-x[n])*88,'k:',lw=.7,label='ideal x88'); A.set_title(k); A.set_ylim(.1,.8); A.legend(); A.grid()
p.tight_layout(); p.savefig('results/fe_cmp.png',dpi=60)
