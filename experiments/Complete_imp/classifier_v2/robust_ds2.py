"""The frozen recipe repeated: other training seeds, and mild class weighting. Reported as spread; the delivered weights stay seed 42 (results/weights.npz)."""
from exp_cp import *
if __name__=='__main__':
    X,y,r,Xt,yt,rt=load()
    for a in sys.argv[1:]:
        s,cp=a.split(','); n=fit(X,y,int(s),cp=float(cp)); p=predict(n,Xt); q=chips(n,Xt,8); m=np.array([[*stats(k,yt),jk(k,yt)*100] for k in q])
        print('seed',s,'class weighting',cp,'| nominal [acc N S V F jk]',np.round([*stats(p,yt),jk(p,yt)*100],2),'| 8 chips mean',m.mean(0).round(2),'worst %.2f'%m[:,0].min(),flush=True)
