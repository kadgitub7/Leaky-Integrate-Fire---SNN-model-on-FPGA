"""Final weights for the analog features: seed 42, all DS1 patients, features as the circuit delivers them at the moment of classification (twin + measured wake-up shift). DS2 is not read. Writes results/weights.npz, results/iface.npz"""
import warnings; warnings.filterwarnings('ignore')
from sc import *; from net import *; torch.set_num_threads(1); torch.set_flush_denormal(True)
KS=np.array([.121,.097,.107,.118,.082,.129,.118,.043]); KO=np.array([-.5,.7,.3,-1.2,-2.6,2.4,-9.6,2.9])*1e-3      # wake-up of the classifier: gain (+) and shift per channel at tt (t_if.py), order F1 F4 F2 F5 F6 F3 F7 F8
CK=np.array([0,0,0,-.004,-.025,-.008,-.083,.09])      # KO was measured at these levels, KS is the slope around them
def feat(recs,**kw): X,y,r=ds([str(q) for q in recs],**{**V['fin'],**kw}); return X+KO+KS*(X-CK),y,r
if __name__=='__main__':
    X,y,r=feat(g.DS1); c,h=ranges(X); np.savez(f'{R_}/iface.npz',c=c,h=h); Z=prep(X,c,h); n=fit(Z,y,42)
    gp,gn,g2=(q.detach().numpy() for q in n.conduct()); np.savez(f'{R_}/weights.npz',w1=n.w1.detach(),w2=n.w2.detach(),la=n.la.detach(),gp=gp,gn=gn,g2=g2)
    print('centre mV',(c*1e3).round(1),'half range mV',(h*1e3).round(1)); print('formed cells',int((gp>5e-7).sum()+(gn>5e-7).sum()),'+',int((g2>5e-7).sum()),'| DS1 train [acc N S V F]',np.round(stats(predict(n,Z),y),2))
