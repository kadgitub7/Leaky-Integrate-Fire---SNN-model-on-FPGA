"""DS2 in the slow or fast corner with the refitted classifier model of that corner (clsmodel_<co>.npz from DS1 beats). The front end's gain and shift per feature come from the corner windows (results/trig/cormodel_<co>.txt); DS2 windows are among them, so this is a robustness estimate, never a tuning step.
First the check: the 28 or so corner windows whose held voltages also ran through the transistor classifier of the corner (clscor_<co>_fix.npz, weights of 26 December), not used for the fit.
usage: CO=ss|ff corscore.py ; FE=_v10 SETS_='slow10 slow10p': feature windows and trigger sets of the detector v10      (reads both weight sets)"""
import os,re,sys; os.environ.pop('TRIG',None); co=os.environ['CO']; sys.argv=['x']
from cornercls import *; from clsmodel import *; import ftwin,sc; from exp3 import missed
CK_,KS_,KO_=CK,KS,KO; p=par(); L=np.array(re.findall(r'(?m)^   F\d: gain ([\d.]+) shift ([+-][\d.]+) mV',open(f'{R_}/trig/cormodel_{co}{os.environ.get('FE','')}.txt').read()),float); assert L.shape==(8,2)
def net_(w): os.environ['WTS']=w; return load()[0]
W={w:net_(w) for w in ('weights','weights_v2')}; q=np.load(f'{R_}/clscor_{co}_fix.npz'); k=np.isfinite(q['I'][:,0]); V=q['V'][k]; H=V[:,:8]-V[:,8:9]; I=q['I'][k]*1e6; M=cur2(W['weights'],H,p); e=I-M; r=e-e.mean(1,keepdims=True); o=((H<p['kx'][:,0]-1e-5)|(H>p['kx'][:,-1]+1e-5)); o[:,1]=abs(H[:,1])>p['kx'][1,-1]+1e-5
print(co,'corner model against transistors, beats not used for the fit: same class',(M.argmax(1)==q['dec'][k]).sum(),'of',k.sum(),'| current error uA rms %.2f, without common part %.2f, mean per class'%(np.sqrt((e**2).mean()),np.sqrt((r**2).mean())),e.mean(0).round(2),'| beats with an input outside the calibrated range',o.any(1).sum(),'| energy nJ mean %.2f max %.2f'%(np.nanmean(q['E']),np.nanmax(q['E'])))
for i in np.where(M.argmax(1)!=q['dec'][k])[0]: print('   differs:',q['key'][k][i],'transistors',I[i].round(1),'model',M[i].round(1))
def rep(t,H,y,m):
    H=H*L[:,0]+L[:,1]*1e-3; Y=np.r_[y[y>=0],m]
    for w,n in W.items():
        P=np.r_[np.concatenate([cur2(n,x,p) for x in np.array_split(H[y>=0],40)]).argmax(1),np.full(len(m),9)]; f=lambda c:(100*((P==c)&(Y==c)).sum()/max(1,(Y==c).sum()),100*((P==c)&(Y==c)).sum()/max(1,(P==c).sum())); print(f'   {t}, {w}: accuracy {100*(P==Y).mean():.2f} | recall N S V F',*['%.2f'%f(c)[0] for c in range(4)],'| precision',*['%.2f'%f(c)[1] for c in range(4)],'| missed',len(m),'of',len(Y),flush=True)
a=np.load(f'{R_}/all_DS2.npz'); rep('triggers as typical',a['V'][:,:8]-a['V'][:,8:9],a['y'],missed(g.DS2))
for nm in (os.environ['SETS_'].split() if 'SETS_' in os.environ else dict(ss=['slowcorner','slowlow']).get(co,[])):
    ftwin.CHIP[0]=nm; ftwin._ft.clear(); sc._c.clear(); X,y,_=feat(g.DS2); m=missed(g.DS2); ftwin.CHIP[0]=None; ftwin._ft.clear(); sc._c.clear(); rep('triggers of '+nm,(X+KS_*CK_-KO_)/(1+KS_),y,m)
