"""dip of the follower output e0 when the P-wave sampler moves to its next capacitor: every step in the front-end windows, against e0 interpolated from the smooth input (ecg0). usage: t_dip.py  -> results/dip.npz"""
import glob,os,re,numpy as np; D=os.environ['TEMP'].replace('\\','/')+'/clf2/'; o=[]; H=[]
for f in sorted(glob.glob(D+'cor_*_v10.txt')):
    co=re.search(r'_(tt|ss|ff|sf|fs)_v10',f)[1]; w=re.search(r'(?m)^wrdata \S+ (.*)$',open(f[:-4]+'.spice').read())[1].split()
    try: d=np.loadtxt(f,skiprows=1)
    except Exception: continue
    t=d[:,0]; C={q:d[:,i+1] for i,q in enumerate(w)}; v=C['v(vdd)'][-1] if 'v(vdd)' in C else .83
    if 'v(ecg0)' not in C or 'v(xf.s0)' not in C: continue
    S=np.sort([x for s in range(10) for q in [C[f'v(xf.s{s})']] for x in t[1:][(q[1:]>v/2)&(q[:-1]<=v/2)] if .06<x<t[-1]-.01]); T=C['v(trig)']; fi=t[1:][(T[1:]>v/2)&(T[:-1]<=v/2)&(t[1:]>.05)]
    g=lambda x,q:np.interp(x,t,q); e,i=C['v(xf.e0)'],C['v(ecg0)']
    for x in S:      # e0 follows the input with gain 0.98 on this time scale: expected e0 = e0 just before the step + 0.98 (input change)
        z=x+np.array([.05,.1,.2,.3,.5,.75,1,1.5,2,3,4,6])*1e-3; r=(g(z,e)-(g(x-1e-4,e)+.96*(g(z,i)-g(x-1e-4,i))))*1e3; lv=(g(x-1e-4,e)-g(x-1e-4,C['v(vcm)']))*1e3; o.append([dict(tt=0,ss=1,ff=2,sf=3,fs=4)[co],lv,*r]); H.append(os.path.basename(f)[4:-8])
    if len(fi) and len(S) and co=='tt': print(os.path.basename(f),'last step before each FIRE, ms',[round((a-max([s for s in S if s<=a],default=np.nan))*1e3,2) for a in fi])
o=np.array(o); np.savez('results/dip.npz',o=o,h=H); print(len(o),'steps'); print('level before, dip after .05 .1 .2 .3 .5 .75 1 1.5 2 3 4 6 ms'); k=np.argsort(-abs(o[:,1]))[:22]
for i in k: print(H[i],int(o[i,0]),o[i,1].round(0),o[i,2:].round(1))
