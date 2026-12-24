"""Score of the frozen weights (results/weights.npz) on DS2. DS2 was scored once with the first weights (results/v2_sd_scaling), then used to find out why they fell short, so this second score is not from untouched data. Chip-to-chip spread: ds2_chips.py."""
from net import *; from data import load; from t_mc import load_net; import sys
torch.set_num_threads(2); _,_,_,X,y,r=load(); n=load_net(); p=predict(n,X); NM='NSVFQ'
print('beats',len(y),{NM[c]:int((y==c).sum()) for c in range(5)}); print('nominal chip [acc N S V F] %',np.round(stats(p,y),2),'| precision',{NM[c]:round(float((y[p==c]==c).mean()*100),1) for c in range(4) if (p==c).any()})
print('confusion (rows true NSVFQ, columns decided)'); print(np.array([[((y==a)&(p==b)).sum() for b in range(5)] for a in range(5)]))
print('per-patient accuracy',{int(k):round(float((p==y)[r==k].mean()*100),1) for k in np.unique(r)},flush=True)
I=np.concatenate([n.currents(torch.tensor(b)).detach().numpy() for b in np.array_split(X,12)])*1e6; s=np.sort(I,1); print('beats whose two best currents differ by less than 1 uA: %.2f %%, 5 uA: %.2f %%'%tuple(((s[:,-1]-s[:,-2])<q).mean()*100 for q in (1,5)),flush=True)
