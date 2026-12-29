"""what the measured error of the class currents (transistors minus model, no annotation used) does to every DS2 beat, for the netlist before (DS2) and after (DS2n) the correction: linear fit of the error on the model's currents plus its random rest, put on all beats. A robustness estimate; nothing is trained or chosen with it. usage: curerr.py"""
import numpy as np,glob
L=lambda S:{k:np.concatenate([np.load(f)[k] for f in sorted(glob.glob(f'results/cls_{S}_[0-9]*.npz'))]) for k in ('I','id')}
a=np.load('results/all_DS2.npz'); I,y=a['I'],a['y']; N=49579; r=np.random.default_rng(0)
def sc(p): return ((p==y)&(y>=0)).sum()/N*100,*[((p==c)&(y==c)).sum()/(y==c).sum()*100 for c in range(4)]
print('model            [acc N S V F]',np.round(sc(I.argmax(1)),2),'(recalls over triggered beats)')
def app(A,M,D):    # A: model currents of the fit beats, D: error
    F=lambda M:np.c_[np.ones(len(M)),M]; C=np.linalg.lstsq(F(M),D,rcond=None)[0]; e=D-F(M)@C; return F(A)@C,e*np.sqrt(len(M)/(len(M)-6))
for S,al in (('DS2','all_DS2'),('DS2n','all_DS2'),('DS1','all_DS1'),('DS1n','all_DS1')):
    q=L(S); k=~np.isnan(q['I']).any(1); M=np.load(f'results/{al}.npz')['I'][q['id'][k]]; D=q['I'][k]*1e6-M; s,e=app(I,M,D)
    m=np.mean([sc((I+s+e[r.integers(0,len(e),len(I))]).argmax(1)) for _ in range(20)],0)
    b=[]
    for _ in range(200):
        j=r.integers(0,len(M),len(M)); s_,e_=app(I,M[j],D[j]); b.append(sc((I+s_+e_[r.integers(0,len(e_),len(I))]).argmax(1))[0])
    print(f'{S:5s} fit on {k.sum()} beats: with fit',np.round(sc((I+s).argmax(1)),2),'| with fit and random rest',np.round(m,2),'| accuracy over refits 2.5-97.5 %% %.2f to %.2f'%tuple(np.percentile(b,[2.5,97.5])),'| rest sd uA',e.std(0).round(2),flush=True)
