"""cost of the supply-dependent wake-up shift of the feature pins (classifier start), DS1 only, frozen weights: the measured shift of a corner minus that of the typical corner is added to every beat. usage: t_wake.py [name=v1,..,v8 in mV ...]"""
from train import *; from clsys import iface; from exp3 import missed
D={'typical':[0]*8}; T=None
def shift(co): q=np.load(f'{R_}/clscor_{co}.npz'); return np.nanmedian(q['X']-(q['V'][:,:8]-q['V'][:,8:9]),0)*1e3
if __name__=='__main__':
    t=shift('tt'); f,s=shift('ff')-t,shift('ss')-t; D.update(fast=f,slow=s,slow_without_F5=np.where(np.arange(8)==3,0,s),slow_only_F5=np.where(np.arange(8)==3,s,0)); r_=f-np.median(f[:7]); D['fast_common_part_removed']=r_; D['fast_only_F8_plus21']=np.eye(8)[7]*21
    for a in sys.argv[1:]: k,v=a.split('='); D[k]=np.array([float(x) for x in v.split(',')])
    z=np.load(f'{R_}/weights.npz'); c,h=iface(); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); X,y,r=feat(g.DS1)
    for k,v in D.items(): print(f'{k:26s}',np.round(v,0).astype(int).tolist(),'DS1 [acc N S V F]',stats(predict(n,prep(X+np.array(v)*1e-3,c,h)),y)[:5].round(2),flush=True)
