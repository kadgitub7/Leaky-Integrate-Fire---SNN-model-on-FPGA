"""what a constant delay of FIRE costs: the wiring of the drawn detector makes FIRE later (corner.py runs with PEX=2). Frozen weights_v2, refitted classifier model, all beats. DS2 is scored only to state robustness. usage: t_delay.py [pex] ms [ms ...] ; pex: adds the mean feature shift of the drawn front end (pexdiff.py)"""
import os,sys; os.environ.pop('TRIG',None); PEX_='pex' in sys.argv; DEL_=[float(x) for x in sys.argv[1:] if x!='pex']; sys.argv=['x']; os.environ['WTS']='weights_v2'
from cornercls import *; from clsmodel import *; import ftwin,sc; from exp3 import missed
os.environ.setdefault('CO','tt'); p=par(); n=load()[0]; CK_,KS_,KO_=CK,KS,KO; SH=np.load(f'{R_}/pexdiff.npz')['E'].mean(0)*1e-3 if PEX_ else 0.; T0=ftwin.T_CHIP
for d in DEL_:
    for nm,rec in (('DS1',g.DS1),('DS2',g.DS2)):
        ftwin.T_CHIP=T0+d*1e-3; ftwin._ft.clear(); sc._c.clear(); X,y,_=feat(rec); m=missed(rec); H=(X+KS_*CK_-KO_)/(1+KS_)+SH; P=np.concatenate([cur2(n,x,p) for x in np.array_split(H[y>=0],40)]).argmax(1); P=np.r_[P,np.full(len(m),9)]; Y=np.r_[y[y>=0],m]; f=lambda c:(100*((P==c)&(Y==c)).sum()/max(1,(Y==c).sum()),100*((P==c)&(Y==c)).sum()/max(1,(P==c).sum()))
        print(f'FIRE {d:+.1f} ms{" + feature shift of the wiring" if PEX_ else ""}, {nm}: accuracy {100*(P==Y).mean():.2f} | recall N S V F',*['%.1f'%f(c)[0] for c in range(4)],'| precision',*['%.1f'%f(c)[1] for c in range(4)],flush=True)
