"""Final weights: one seed (42), trained on all DS1 patients with ReRAM spread injected. DS2 is not read here."""
from net import *; from data import load
torch.set_num_threads(1); torch.set_flush_denormal(True); X,y,_,_,_,_=load(); n=fit(X,y,42)
gp,gn,g2=(q.detach().numpy() for q in n.conduct()); np.savez('results/weights.npz',w1=n.w1.detach(),w2=n.w2.detach(),la=n.la.detach(),gp=gp,gn=gn,g2=g2)
print('formed cells: layer 1',int((gp>5e-7).sum()+(gn>5e-7).sum()),'of',gp.size*2,'layer 2',int((g2>5e-7).sum()),'of',g2.size,'| DS1 train [acc N S V F]',np.round(stats(predict(n,X),y),2))
