"""sanity of front-end runs: the capture latch may only be set by a trigger, the ring may hold one token at a time, one capture per beat. usage: chkrun.py tag ...  (waveforms in %TEMP%/clf2)"""
import sys,os,re,numpy as np
REAL=True; src=open('e2e.py').read(); i=src.index('SV=['); SV=eval(src[i+3:src.index('\n',i)])+['d_cz','d_vref','d_sp']+[f's{j}' for j in range(10)]; X={re.sub(r'v\((.*)\)',r'\1',q):j+1 for j,q in enumerate(SV)}
for tag in sys.argv[1:]:
    d=np.loadtxt(os.environ['TEMP']+f'/clf2/{tag}.txt',skiprows=1); t=d[:,0]; H=d[:,X['s0']:X['s0']+10].max()/2; up=lambda n:t[1:][(d[1:,X[n]]>H)&(d[:-1,X[n]]<=H)]; tr=up('trig'); b=up('xf.busy'); bad=[x for x in b if x>2e-3 and not ((tr<x+1e-4)&(tr>x-2e-3)).any()]
    n=(d[:,X['s0']:X['s0']+10]>H).sum(1); hold=lambda c:sum(np.diff(t)[c[:-1]])*1e3; z=hold(n==0); two=hold(n>1); ph=(d[:,X['d_vth']]-d[:,X['d_e']])
    print(f"{tag:22s} {'BAD' if len(bad) or z>2 or two>2 else 'ok '} captures without trigger {np.round(bad,4).tolist()} | token missing {z:.2f} ms, double {two:.2f} ms | FIRE {tr.round(4).tolist()[:4]}{'..' if len(tr)>4 else ''}",flush=True)
