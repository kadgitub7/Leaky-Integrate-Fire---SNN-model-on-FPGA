"""are the current errors the model draws (ReRAM spread excluded) as large as those in the transistor-level mismatch runs?"""
from t_full import *; import glob; from net import draw,BASE
c=lambda e:e-e.mean(1,keepdims=True); S=[];M=[]
for f in sorted(glob.glob('results/full_mc*.npz')):
    z=np.load(f); k=int(re.search(r'mc(\d+)',f)[1]); g=weights(k); S.append(np.sqrt((c(z['I']-z['ref'])**2).mean())); n=Chip(0); G=tuple(torch.tensor(q,dtype=torch.float32) for q in g); r=[]; t=torch.Generator().manual_seed(k)
    for _ in range(60):
        off,mi=draw(BASE,64,t)
        with torch.no_grad(): r.append(np.sqrt((c((n.currents(torch.tensor(z['x']),G,off)*mi).numpy()*1e6-z['ref'])**2).mean()))
    M.append(r)
print('class-current error with the common part removed, uA rms. transistor runs',np.round(S,2),'| model, 60 draws each: median',np.round(np.median(M,1),2),'10-90%',np.round(np.percentile(M,[10,90],1),2).tolist())
