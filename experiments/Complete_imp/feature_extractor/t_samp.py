"""where the R amplitude is sampled: stored level h7 against the waveform e0, token positions, for one window in several corners. usage: t_samp.py rec_t0 corner ..."""
import sys,os,re,numpy as np; a=sys.argv[1:]; D=os.environ['TEMP']+'/clf2/'
for c in a[1:]:
    f=D+f'cor_{a[0]}_{c}_v10'; w=re.search(r'(?m)^wrdata \S+ (.*)$',open(f+'.spice').read())[1].split(); d=np.loadtxt(f+'.txt',skiprows=1); t=d[:,0]; C={q:d[:,i+1] for i,q in enumerate(w)}; v=C['v(vdd)'][-1] if 'v(vdd)' in C else .87
    T=C['v(trig)']; fi=t[1:][(T[1:]>.43)&(T[:-1]<=.43)&(t[1:]>.05)]; f0=fi[0]; e=(C['v(xf.e0)']-C['v(vcm)'])*1e3; h=(C['v(xf.h7)']-C['v(vcm)'])*1e3; g=lambda x,q:np.interp(x,t,q); i=np.searchsorted(t,f0-.02); j=np.searchsorted(t,f0+.05); pk=i+e[i:j].argmax()
    hf=g(f0+.02,h); k=[x for x in np.arange(f0-.04,f0+.02,1e-5) if abs(g(x,e)-hf)<.6]
    print(c,'FIRE',fi.round(4),'| e0 peak %.1f mV at FIRE%+.2f ms'%(e[pk],(t[pk]-f0)*1e3),'| h7 before %.1f after %.1f'%(g(f0-.01,h),hf),'| e0 at FIRE -8..+4 ms',[round(float(g(f0+x*1e-3,e)),1) for x in range(-8,5,2)],'| e0 equals h7 at FIRE+',sorted({round((x-f0)*1e3,1) for x in k})[:8])
    ch=[]
    for s in range(10):
        q=C.get(f'v(xf.s{s})'); 
        if q is not None: ch+=[(round((x-f0)*1e3,2),s) for x in t[1:][(q[1:]>v/2)&(q[:-1]<=v/2)] if abs(x-f0)<.05]
    print('    token moves (ms from FIRE, stage):',sorted(ch))
