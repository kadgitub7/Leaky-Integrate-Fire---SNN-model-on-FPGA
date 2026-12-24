"""F4 is the one circuit feature that clearly costs accuracy. Which analog-friendly version recovers it? usage: f4_variants.py i/n"""
from feat_swap import *; import wfdb,generate_circuit_feature_cache as g
def peaks():
    o=[]
    for recs in (g.DS1,g.DS2):
        L=[]
        for k in recs:
            s=wfdb.rdrecord(f'{g.DATA}/{k}').p_signal; a=wfdb.rdann(f'{g.DATA}/{k}','atr'); v=[i for i,q in zip(a.sample,a.symbol) if i-g.WIN_L>=0 and i+g.WIN_R<len(s) and q in g.aami_map]
            P=np.array([[abs(s[i-20:i+40,1]).max(),s[i-20:i+40,1].max(),-s[i-20:i+40,1].min(),s[i,1],abs(s[i-20:i+40,0]).max()] for i in v]); L.append(np.stack([P[1:-1],P[:-2]],2))
        o.append(np.concatenate(L))
    return o
if __name__=='__main__':
    X,y,r,Xt,yt,rt=load(); z=np.load('../validation/circuit_features_cache.npz'); X,Xt=z['X_tr'],z['X_te']; P=peaks(); assert np.allclose(P[0][:,3,0]-P[0][:,3,1],X[:,1],atol=1e-4)
    e=.05; V={'sample at R, now-previous (circuit today)':lambda p:p[:,3,0]-p[:,3,1],'|sample at R, now-previous|':lambda p:abs(p[:,3,0]-p[:,3,1]),'rectified peak, now-previous':lambda p:p[:,0,0]-p[:,0,1],'|rectified peak, now-previous|':lambda p:abs(p[:,0,0]-p[:,0,1]),
       'rectified peak, log ratio':lambda p:np.log((p[:,0,0]+e)/(p[:,0,1]+e)),'|rectified peak, relative|':lambda p:abs(p[:,0,0]-p[:,0,1])/(p[:,0,1]+e),'positive peak, now-previous':lambda p:p[:,1,0]-p[:,1,1],'rectified peak itself (no difference)':lambda p:p[:,0,0]}
    i,n=map(int,sys.argv[1].split('/'))
    for nm in list(V)[i::n]: A,B=X.copy(),Xt.copy(); A[:,1]=V[nm](P[0]); B[:,1]=V[nm](P[1]); report('F4 = '+nm,A,y,r,B,yt)
