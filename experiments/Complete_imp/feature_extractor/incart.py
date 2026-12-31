"""second database, scored once under the rules of results/incart_plan.txt. usage: incart.py mit|mit257|incart [i n]   (i n: only prepares every n-th record from i on, for several processes)
mit: DS1 through this script (must give the known DS1 score); mit257: the same after conversion to 257 Hz and back; incart: the test"""
import os,sys,re; MODE=sys.argv[1]; PART=sys.argv[2:]; sys.argv=['x']; os.environ.update(TRIG='n11_first',WTS='weights_v2'); os.environ.pop('CO',None)
from cornercls import *; from clsmodel import *; import ftwin,amp,sc,wfdb; from scipy.signal import resample_poly; from scipy.interpolate import CubicSpline
H9=os.path.join(ftwin.HERE,'..','..','rpeak_detector_v9'); sys.path.insert(0,H9); A0=dict(sys.modules); import model9_final as D9; from model9 import sim9,CK9,white
W='C:/Users/kadhi/ecg_data/work_'+MODE; os.makedirs(W+'/rec',exist_ok=True); INC='C:/Users/kadhi/ecg_data/incartdb_1.0.0'; MAP={**g.aami_map,**(dict(B=0,n=0) if MODE=='incart' else {})}
def conv(x,a,b): m=x.mean(0,keepdims=True); return resample_poly(x-m,a,b,axis=0)+m
def read(k):      # -> signal mV at 360 Hz (lead 1, lead 2), annotation samples at 360 Hz, symbols, index of the detector's lead
    if MODE=='incart':
        f=f'{INC}/I{int(k)-9000:02d}'; q=wfdb.rdrecord(f); a=wfdb.rdann(f,'atr'); assert q.fs==257 and set(q.units)=={'mV'}; return conv(q.p_signal[:,[q.sig_name.index('II'),q.sig_name.index('V1')]],360,257),np.round(a.sample*360/257).astype(int),a.symbol,0
    f=f'{g.DATA}/{int(k)-8000}'; q=wfdb.rdrecord(f); a=wfdb.rdann(f,'atr'); s=q.p_signal; s=conv(conv(s,257,360),360,257)[:len(s)] if MODE=='mit257' else s; return s,a.sample,a.symbol,0 if q.sig_name[0]=='MLII' else 1
_r={}; FT={}; nz=white(11.,4,3); q9=tuple(float(D9.F9[k]) for k in CK9)
def raw(k):      # same steps as ftwin.raw; the detector sees the same record through its own interpolation (rpk_common.load)
    f=f'{W}/{k}.npz'
    if k not in _r:
        if not os.path.exists(f):
            s,p,sy,L=read(k); assert np.isfinite(s).all(),k; v=[(i,MAP[c],c) for i,c in zip(p,sy) if i-g.WIN_L>=0 and i+g.WIN_R<len(s) and c in MAP]; n=np.arange(len(s)); S=np.stack([CubicSpline(n,s[:,c])(np.arange((len(s)-1)*UP+1)/UP) for c in (0,1)],1).astype('f4')
            x=s[:,L]; m=x.mean(); a,b=sim9((resample_poly(x-m,4,1)+m).astype(np.float32),nz,1/1440,q9); np.savez(f,s=S,r=np.array([i for i,_,_ in v]),y=np.array([c for _,c,_ in v]),sym=np.array([c for _,_,c in v]),a=a,b=b)
        _r.clear(); z=np.load(f); _r[k]=(z['s'].astype(float),z['r']/FS,z['y']); FT[k]=(z['a'],z['b'])
    return _r[k]
ftwin.raw=raw; UP=4; FS=360; amp.R_=sc.R_=W
class Z_(dict):
    def __missing__(s,n): k,t=n.split('_',1); raw(k); return FT[k][1 if t.endswith('last') else 0]
_l=np.load; NP=type(sys)('np_'); NP.__dict__.update(np.__dict__); NP.load=lambda f,*a,**k: Z_() if 'fire_times_model' in str(f) else _l(f,*a,**k); ftwin.np=NP
recs=[str(9000+i) for i in range(1,76)] if MODE=='incart' else [str(8000+int(k)) for k in g.DS1]
if PART:
    for k in recs[int(PART[0])::int(PART[1])]: raw(k); sc.fbase0(k,1.4); sc._c.clear(); ftwin._ft.clear(); print(k,'prepared',flush=True)
    sys.exit()
if __name__=='__main__':
    n=load()[0]; p=par(); out=[]; 
    for k in recs:
        X,y,_=sc.ds([k],**{**V['fin'],'seed':0 if MODE=='incart' else -8000}); X=X+KO+KS*(X-CK); H=(X+KS*CK-KO)/(1+KS); I=cur2(n,H,p); t,L,M=ftwin.fire(k); out.append((k,H,y,I,M,(L<0).sum(),len(t))); sc._c.clear(); ftwin._ft.clear()
        if MODE!='incart': P=np.r_[I.argmax(1),np.full(len(M),9)]; Y=np.r_[y,M]; print(k,len(Y),'%.2f'%(100*(P==Y).mean()),flush=True)
        else: print(k,'done',flush=True)
    np.savez(f'results/incart_{MODE}.npz',rec=np.concatenate([np.full(len(o[2]),int(o[0])) for o in out]),H=np.concatenate([o[1] for o in out]),y=np.concatenate([o[2] for o in out]),I=np.concatenate([o[3] for o in out]),M=np.concatenate([o[4] for o in out]),Mrec=np.concatenate([np.full(len(o[4]),int(o[0])) for o in out]),false=np.array([o[5] for o in out]),trig=np.array([o[6] for o in out]))
    P=np.r_[np.concatenate([o[3] for o in out]).argmax(1),np.full(sum(len(o[4]) for o in out),9)]; Y=np.r_[np.concatenate([o[2] for o in out]),np.concatenate([o[4] for o in out])]
    print(f'{MODE}: {len(Y)} beats, accuracy {100*(P==Y).mean():.2f} | missed {(P==9).sum()}, false triggers {sum(o[5] for o in out)}'); [print('NSVFQ'[c],(Y==c).sum(),'recall %.2f precision %.2f'%(100*(P[Y==c]==c).mean() if (Y==c).any() else np.nan,100*(Y[P==c]==c).mean() if (P==c).any() else np.nan)) for c in range(5)]
