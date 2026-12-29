"""DS2 with the frozen weights when every chip sits in a slow or fast corner. The corner's effect on the features is measured in the corner.py windows as circuit minus model at the same FIRE: a gain and a shift per feature (fit over the windows), and a FIRE delay. DS2 windows are used for that, so this is a robustness estimate, never a tuning step: nothing is retrained or chosen with it. usage: cormodel.py corner ..."""
from train import *; from clsys import iface; import glob,ftwin,sc; from cmp_e2e import *; from ftwin import fire
SETS=dict(ss=['slowcorner','slowlow'])
NMS='F1 F4 F2 F5 F6 F3 F7 F8'.split()
def pairs(co):
    S,W,D,G=[],[],[],[]
    for q in sorted(glob.glob(f'{R_}/cor_*_{co}.npz')):
        z=np.load(q); k=str(z['rec']); idx=z['idx']; f=z['fires']; X=np.stack([z[f'v(f{i})']-z['v(vcm)'] for i in range(8)],1)
        if len(X)!=len(idx) or not len(f): print(os.path.basename(q),'captures',len(X),'beats',len(idx),'left out'); continue
        R,L,M=[a.copy() if hasattr(a,'copy') else a for a in fire(k)]; d=np.array([f[np.argmin(abs(f-(R[i]-z['t0'])))]+z['t0']-R[i] for i in idx]); t=R.copy(); t[idx]+=d
        ftwin._ft[k]=(t,L,M); B=twin_beats(k,idx); ftwin._ft[k]=(R,L,M)
        for b in range(len(X)): S.append(X[b]); W.append(B[np.argmin(abs(B[:,b,3]-X[b,3])),b]); D.append(d[b]); G.append(f'{k}:{b}')
    return np.array(S),np.array(W),np.array(D),G
if __name__=='__main__':
    COS=sys.argv[1:]      # kept here: an import below changes sys.argv
    z=np.load(f'{R_}/weights.npz'); c,h=iface(); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); X,y,r=feat(g.DS2); from exp3 import missed; M=missed(g.DS2)
    def a(X): p=predict(n,prep(X,c,h)); return stats(np.r_[p,np.full(len(M),9)],np.r_[y,M])[[0,1,2,3]].round(2)
    print('DS2 [acc N S V] typical model',a(X),flush=True)
    from cornercls import cur,prepb,B; from train import KS,KO,CK; from clsys import DC
    REFMOVE=dict(tt=-3.4e-3,ss=7.6e-3,ff=-26.5e-3)      # with the matched reference the classifier compares with its own node vrh, which moves by this much at wake-up (t_kick.py); the stored pin voltages are measured from the outside reference vref
    def wake(co,tag):      # pin shift of the corner beyond the typical one the model was trained with, and the bias factor, from the transistor classifier runs
        q=np.load(f'{R_}/clscor_{co}{tag}.npz'); k=np.isfinite(q['X'][:,0]); H=q['V'][k,:8]-q['V'][k,8:9]; b={('ff','_fix'):.2347,('ss','_fix'):.326,('tt','_fix'):.2907}.get((co,tag)); return np.median(q['X'][k]-((DC+REFMOVE[co]) if tag else 0)-(H+KO+KS*(H-CK)),0),(b/.302 if b else B(q['V'][k][0,8]))
    def full(co,X,y,M,tag):
        d,b=wake(co,tag); p=np.concatenate([cur(n,prepb(x+d,c,h,b),b).argmax(1) for x in np.array_split(X,8)]); return stats(np.r_[p,np.full(len(M),9)],np.r_[y,M])[[0,1,2,3,4]].round(2)
    for co in COS:
        S,W,D,G=pairs(co); ok=abs(D)<.03; print(co,'beats',len(S),'| FIRE minus model, ms: median %.2f, 10-90 %% %.2f to %.2f, more than 30 ms: %s'%(np.median(D)*1e3,*np.percentile(D*1e3,[10,90]),[G[i] for i in np.flatnonzero(~ok)])); S,W=S[ok],W[ok]
        g_=np.array([np.polyfit(W[:,j],S[:,j],1) for j in range(8)]); e=S-(W*g_[:,0]+g_[:,1])
        for j in range(8): print(f'   {NMS[j]}: gain {g_[j,0]:.3f} shift {g_[j,1]*1e3:+.1f} mV, scatter {e[:,j].std()*1e3:.1f} mV, circuit - model mean {(S-W)[:,j].mean()*1e3:+.1f} rms {np.sqrt(((S-W)[:,j]**2).mean())*1e3:.1f}')
        rg=np.random.default_rng(0); print('   DS2 with this gain and shift',a(X*g_[:,0]+g_[:,1]),'| with the scatter as well',a(X*g_[:,0]+g_[:,1]+rg.normal(size=X.shape)*e.std(0)),flush=True)
        XC=X*g_[:,0]+g_[:,1]
        for tag,t_ in (('','classifier as it was'),('_fix','classifier with the matched reference')):
            if os.path.exists(f'{R_}/clscor_{co}{tag}.npz'): print(f'   DS2 [acc N S V F], front end and {t_} in this corner, triggers as typical',full(co,XC,y,M,tag),'| pin shift mV',(wake(co,tag)[0]*1e3).round(0).astype(int).tolist(),'bias factor %.2f'%wake(co,tag)[1],flush=True)
        for nm in SETS.get(co,[]):      # and with the detector's own weakness in this corner (t_latetrig.py: comparator shift and gain loss measured by leadin.py put into the detector team's model)
            if not os.path.exists(f'{R_}/rec/fire_chip_{nm}.npz'): continue
            ftwin.CHIP[0]=nm; ftwin._ft.clear(); sc._c.clear(); X2,y2,r2=feat(g.DS2); M2=missed(g.DS2); Q=[(t_,full(co,X2*g_[:,0]+g_[:,1],y2,M2,t_)) for t_ in ('','_fix') if os.path.exists(f'{R_}/clscor_{co}{t_}.npz')]; ftwin.CHIP[0]=None; ftwin._ft.clear(); sc._c.clear()
            print(f'   the same with the triggers of set {nm}: missed {len(M2)} of {len(y2)+len(M2)}',*[('before' if not t_ else 'fixed',v) for t_,v in Q],flush=True)
