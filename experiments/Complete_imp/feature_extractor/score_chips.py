"""DS2 with the frozen weights on simulated chips: every chip has its own ReRAM cells, classifier offsets AND feature-extractor errors (per-feature offset and gain, clock speed, clock phase and the pull of the P-wave memory's clock step on lead 1). usage: score_chips.py N stream"""
from train import *; from clsys import iface; from exp_cp import chips,jk
SO=np.array([.6,1.5,.5,2.5,1.5,1.,.3,1.5])*1e-3; SG=.01; ST=float(__import__('os').environ.get('ST','.02'))      # 1 sigma. ST measured on 7 transistor-level mismatch chips: 2 % with the enlarged bias mirror, 10 % before; SO, SG: at or above the measured own error of the capacitor network (0.1-0.2 mV) plus ring-clock phase and follower gain
def one(n,s,c,h,recs):
    q=np.random.default_rng(1000+s); X,y,r=feat(recs,ts=1+ST*q.normal(),k=.178,seed=s,kick=.27); Z=prep(X*(1+SG*q.normal(size=8))+SO*q.normal(size=8),c,h); return chips(n,Z,1,seed=100+s)[0],y,r
if __name__=='__main__':
    z=np.load(f'{R_}/weights.npz'); c,h=iface(); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); D_=[]
    for s in range(int(sys.argv[2])*100,int(sys.argv[2])*100+int(sys.argv[1])):
        p,y,r=one(n,s,c,h,g.DS2); a=[*stats(p,y),jk(p,y)*100]; D_.append(a); print(s,np.round(a,2),flush=True)
    D_=np.array(D_); print('mean',D_.mean(0).round(2),'sd',D_.std(0).round(2),'worst acc',D_[:,0].min().round(2))
