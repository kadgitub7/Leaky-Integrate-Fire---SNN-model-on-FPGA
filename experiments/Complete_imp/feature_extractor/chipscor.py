"""corner and mismatch together: the ten simulated chips of chips2.py (own detector, own feature errors, ReRAM spread, neuron and mirror errors) inside a process corner (gain and shift per feature from the corner windows, classifier model fitted in the corner). Frozen weights, DS2 only scored: a robustness estimate.
usage: CO=ss|ff WTS=weights_v2 SO_=... chipscor.py seed ...      (CO unset: typical, must repeat chips2.py)
CAL=1: also with the calibration of Section 22.10 of the reference: 64 known feature voltages (DS1 beats) at the feature nodes, mean of each class current moved to the value of the design by its output bias cell, at most 5.8 uA. Idealised: the cell is taken as a constant current."""
import os,re,sys; A_=sys.argv[1:]; sys.argv=['x']; co=os.environ.get('CO','')
from chips2 import *
n,c,h=load(); p=par(); L=np.array(re.findall(r'(?m)^   F\d: gain ([\d.]+) shift ([+-][\d.]+) mV',open(f'{R_}/trig/cormodel_{co}_v10.txt').read()),float) if co else np.c_[np.ones(8),np.zeros(8)]; assert L.shape==(8,2)
for s in map(int,A_):
    ftwin.CHIP[0]=s; ftwin._ft.clear(); sc._c.clear(); q=np.random.default_rng(1000+s); X,y,r=feat(g.DS2,ts=1+ST*q.normal(),k=.178,seed=s,kick=.27); X=X*(1+SG*q.normal(size=8))+SO*q.normal(size=8); M=missed(g.DS2)
    H=(X+KS*CK-KO)/(1+KS)*L[:,0]+L[:,1]*1e-3; t=torch.Generator().manual_seed(100+s); gs=tuple(spread(u.detach(),SIGG,t) for u in n.conduct()); off,mi=draw(BASE,n.H,t); Y=np.r_[y,M]
    I=np.concatenate([currents(gs,b,p,off,mi).numpy() for b in np.array_split(H,30)]); V=[('',I)]
    if os.environ.get('CAL'):
        z=np.load(f'{R_}/smp_DS1c.npz')['V']; z=(z[:,:8]-z[:,8:9])[np.random.default_rng(5).permutation(len(z))[:64]]; pt=(lambda q:{k:q[k] for k in q.files})(np.load(f'{R_}/clsmodel.npz')); d=(currents(gs,z,p,off,mi).numpy()-cur2(n,z,pt)).mean(0); d-=d.mean(); V.append(('calibrated',I-np.clip(d,-5.8,5.8))); print('   class errors before, uA (common part removed)',d.round(2))
    for nm,I in V: P=np.r_[I.argmax(1),np.full(len(M),9)]; print(co or 'tt',s,nm,'accuracy, recall N S V F, balanced',stats(P,Y).round(2),'precision S V F',[round(100*float(((P==c_)&(Y==c_)).sum()/max(1,(P==c_).sum())),1) for c_ in (1,2,3)],flush=True)
