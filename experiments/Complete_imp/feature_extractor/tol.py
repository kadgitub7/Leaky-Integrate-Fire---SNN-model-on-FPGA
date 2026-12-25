"""how the final weights react to errors of the feature extractor (no retraining; DS1 held-in sample, so read the CHANGES, not the level)"""
from train import *; from exp_cp import chips
from clsys import iface
z=np.load(f'{R_}/weights.npz'); c,h=iface(); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); REC=g.DS1
def acc(kw={},off=0,gain=1): X,y,r=feat(REC,**kw); Z=prep(X*gain+off,c,h); return stats(predict(n,Z),y)[[0,1,3]].round(2)
print('nominal',acc(),flush=True)
for t in (.8,.9,.95,1.05,1.1,1.2): print('all on-chip times x',t,acc(dict(ts=t,k=.178)),flush=True)
for t in (.8,.9,1.1,1.2): print('high-pass corner x',t,acc(dict(hs=.652*t)),flush=True)
for t in (.9,1.1): print('all feature gains x',t,acc(gain=t),flush=True)
for i,q in enumerate('F1 F4 F2 F5 F6 F3 F7 F8'.split()):
    o=np.zeros(8); o[i]=.004; print(q,'+4 mV',acc(off=o),'-4 mV',acc(off=-o),flush=True)
