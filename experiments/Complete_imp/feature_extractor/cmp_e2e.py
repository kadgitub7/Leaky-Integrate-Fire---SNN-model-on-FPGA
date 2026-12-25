"""features left by the transistor front end (e2e.py front) against the calibrated twin for the same beats, mV. usage: cmp_e2e.py run ..."""
from sc import *; NM='F1 F4 F2 F5 F6 F3 F7 F8'.split()
def twin_beats(k,idx):   # best clock phase for F5 (free-running clock), everything else has no free parameter; F3 and F4 against the memory level the run itself held
    o=[]
    for s in range(12): X,_=feats(k,**{**V['fin'],'seed':s}); o.append(X[np.array(idx)-1])
    return np.array(o)
if __name__=='__main__':
    A,B=[],[]
    for tag in sys.argv[1:]:
        z=np.load(f'{R_}/{os.environ.get('SUB','')}{tag}.npz'); k=str(z['rec']); S=np.stack([z[f'v(f{i})']-z['v(vcm)'] for i in range(8)],1)*1e3; W=twin_beats(k,z['idx'])*1e3; e=fbase(k,'final',0.); L1=np.interp(record(k)[1]+3e-5,np.arange(len(e))/FU,e[:,1])
        for b in range(len(S)):
            w=W[np.argmin(abs(W[:,b,3]-S[b,3])),b].copy(); w[5]=w[7]-(z['v(xf.m0)']-z['v(vcm)'])[b]*1e3; w[1]=L1[z['idx'][b]]*1e3-(z['v(xf.m1)']-z['v(vcm)'])[b]*1e3; print(tag,'beat',b,'NSVFQ'[z['lab'][b]],'spice',S[b].round(1),'| twin',w.round(1),'| F5 over clock phases',W[:,b,3].min().round(1),W[:,b,3].max().round(1)); A.append(S[b]); B.append(w)
    A,B=np.array(A),np.array(B); print('error mean mV',dict(zip(NM,(A-B).mean(0).round(1))),'\n      rms mV',dict(zip(NM,np.sqrt(((A-B)**2).mean(0)).round(1))),'beats',len(A))
