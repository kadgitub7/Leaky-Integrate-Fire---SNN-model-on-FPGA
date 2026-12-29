"""retraining with the refitted transistor model (clsmodel.py). Input stage, centres and ranges (results/iface.npz) stay as built, only the ReRAM conductances change. Same recipe as train.py (seed 42, 16 epochs, all DS1 patients, no class weighting); chip errors in training use the right effect of a neuron's offset, 1+RF*G.
DS2 is locked: opening any DS2 file raises an error. usage: train2.py [noise] -> results/weights_v2.npz, results/train2_audit.txt      train2.py check -> trainable model against clsmodel/chips2"""
import os,re,sys; ARG2=sys.argv[1:]; seen=set(); DS2_='100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234'.split()
def hook(ev,a):
    if ev=='open' and isinstance(a[0],(str,bytes,os.PathLike)):
        f=os.path.basename(os.fsdecode(a[0])); m=re.fullmatch(r'(?:amp\w*_|sys_|e2e_)?(\d{3})(?:_.*)?\.(npz|dat|hea|atr|npy)',f)
        if m: seen.add(m[1])
        assert not (m and m[1] in DS2_) and not re.search(r'DS2.*\.(npz|txt)$',f),'DS2 file opened in training: '+f
if __name__=='__main__' and ARG2[:1]!=['check']: sys.addaudithook(hook)
sys.argv=['x']
from cornercls import *; import clsmodel as K,net as N_; from net import Chip,fit,predict,stats,draw,spread,BASE,SIGG; P_=K.par()
class Chip2(Chip):      # input: (rp-rn)/2 of the 8 channels in volts, from clsmodel.rows
    def currents(s,x,g=None,off=None,rows=False):
        gp,gn,g2=g or s.conduct(); vo,vr,rf,ro=off or (0.,torch.zeros(2,9),1.,None); RF=N_.RF; G=(gp+gn).sum(0); f=1+RF*G; x=torch.cat([x,torch.full((len(x),1),float(P_['b1']))],1); J=-K.lin(-x-vr[0],gp)-K.lin(x-vr[1],gn)
        h=(RF*rf*J+(float(P_['o'])-vo)*f)/(1+f/float(P_['A'])); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+RF+1/G)/(G*RF); h=torch.where(h>0,h,-leak*J*RF).clamp(max=.75)
        I=K.lin(torch.cat([h,torch.full((len(h),1),float(P_['b2']))],1),g2,float(P_['e'])); return I if ro is None else I-ro[0]*g2.sum(0)
def H_of(X): return (X+KS*CK-KO)/(1+KS)      # feature voltages as stored, before the wake-up shift that feat() adds and the input curves already contain
def inp(X): return K.rows(H_of(X),P_).astype('f4')
def chips2(n,x,N,seed=5):      # N simulated chips, classifier errors only
    t=torch.Generator().manual_seed(seed); x=torch.tensor(x); o=[]
    for _ in range(N):
        g_=tuple(spread(q.detach(),SIGG,t) for q in n.conduct()); off,mi=draw(BASE,n.H,t)
        with torch.no_grad(): o.append((torch.cat([n.currents(b,g_,off) for b in x.split(6000)])*mi).argmax(1).numpy())
    return np.array(o)
def as2(n): m=Chip2(0); m.w1.data=n.w1.data.clone(); m.w2.data=n.w2.data.clone(); return m
if __name__=='__main__':
    if ARG2[:1]==['check']:
        import chips2 as C2; n,c,h=load(); m=as2(n); H=np.load(f'{R_}/all_DS1.npz')['V']; H=(H[:,:8]-H[:,8:9])[::25]; x=torch.tensor(K.rows(H,P_).astype('f4')); d=m.currents(x).detach().numpy()*1e6-K.cur2(n,H,P_); print('beats',len(H),'largest difference to clsmodel, uA',abs(d).max())
        t=torch.Generator().manual_seed(100); gs=tuple(spread(u.detach(),SIGG,t) for u in n.conduct()); off,mi=draw(BASE,64,t); a=(m.currents(x,gs,off)*mi).detach().numpy()*1e6; b=C2.currents(gs,H,P_,off,mi).detach().numpy(); print('simulated chip, largest difference to chips2.py, uA',abs(a-b).max())
        X,y,r=feat(g.DS1); V=np.load(f'{R_}/all_DS1.npz'); ok=V['y']>=0; print('beats',len(y),ok.sum(),'features against all_DS1, largest difference mV',abs(H_of(X)-(V['V'][ok,:8]-V['V'][ok,8:9])).max()*1e3)
        L=torch.nn.functional.cross_entropy(m(x),torch.tensor(V['y'][::25]).clamp(min=0).long()); L.backward(); i,j=np.unravel_index(abs(m.w1.grad.numpy()).argmax(),m.w1.shape); k,l=np.unravel_index(abs(m.w2.grad.numpy()).argmax(),m.w2.shape)
        for w,(i,j) in ((m.w1,(i,j)),(m.w2,(k,l))):
            G0=float(w.grad[i,j]); w0=float(w.data[i,j]); e=.01; f=[]
            for s_ in (e,-e): w.data[i,j]=w0+s_; f.append(float(torch.nn.functional.cross_entropy(m(x),torch.tensor(V['y'][::25]).clamp(min=0).long())))
            w.data[i,j]=w0; print('gradient %.4f, by finite difference %.4f, weight %.3f'%(G0,(f[0]-f[1])/(2*e),w0))
        sys.exit()
    ns=float(ARG2[0]) if ARG2 else 1.3; X,y,r=feat(g.DS1); assert not set(map(str,np.unique(r)))&set(DS2_); x=inp(X); n=fit(x,y,42,noise=ns,cls=Chip2); gp,gn,g2=(q.detach().numpy() for q in n.conduct()); np.savez(f'{R_}/weights_v2.npz',w1=n.w1.detach(),w2=n.w2.detach(),la=n.la.detach(),gp=gp,gn=gn,g2=g2)
    t=f"training noise {ns}, beats {len(y)}, records {' '.join(map(str,np.unique(r)))}\nrecordings opened: {' '.join(sorted(seen))}\nDS2 files opened: {sorted(seen&set(DS2_)) or 'none'}\nformed cells {int((gp>5e-7).sum()+(gn>5e-7).sum())} + {int((g2>5e-7).sum())}, sum of conductance layer 1 {(gp+gn).sum()*1e6:.0f} uS, layer 2 {g2.sum()*1e6:.0f} uS\nDS1 training beats [acc N S V F] {np.round(stats(predict(n,x),y),2)}\n"; open('results/train2_audit.txt','w').write(t); print(t)
