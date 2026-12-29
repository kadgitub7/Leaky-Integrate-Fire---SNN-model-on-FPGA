"""classifier model with the two corner effects of the input stage: (1) wake-up shift of the feature pins, which depends on the supply, (2) bias levels, centres and the F4 offset made from the common level vcm by resistors, so all scale with it (design value 302 mV).
usage: cornercls.py check   -> model against the transistor answers of clscor_*.npz at the pin voltages of the decision
       cornercls.py cost    -> DS1 accuracy, frozen weights, with each effect alone and together"""
import sys; A=sys.argv[1:]; sys.argv=['x']
from train import *; from clsys import iface; import net as N_
def prepb(X,c,h,b): x=(X-c*b)/h*4; x[:,1]=2*np.minimum(abs(x[:,1]),4)-4*b; return np.clip(x,-4,4).astype('f4')
def cur(n,x,b,sc=1.):      # currents with every bias level scaled by b
    gp,gn,g2=n.conduct(); x=torch.cat([torch.tensor(x),torch.full((len(x),1),N_.XB*b)],1)*N_.KX; I=N_.lin3(x,gp)+N_.lin3(-x,gn); gc=(gp+gn).sum(0); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+N_.RF+1/gc)/(gc*N_.RF); h=(torch.where(I>0,I,-leak*I)*N_.RF).clamp(max=.75)
    return N_.lin3(torch.cat([h,torch.full((len(x),1),N_.HB*b)],1),g2).detach().numpy()
def load():
    z=np.load(f"{R_}/{os.environ.get('WTS','weights')}.npz"); n=Chip(0); n.w1.data=torch.tensor(z['w1']); n.w2.data=torch.tensor(z['w2']); return n,*iface()
B=lambda v:(v+.002)/.302
L=lambda p:''.join('NSVFQ-'[i] for i in p)
if __name__=='__main__':
    n,c,h=load(); ck=lambda X,b:cur(n,prepb(X,c,h,b),b)
    if A[0]=='check':
        for co in 'tt ss ff'.split():
            q=np.load(f'{R_}/clscor_{co}.npz'); k=np.isfinite(q['X'][:,0]); X=q['X'][k]; b=B(q['V'][k][0,8]); o0,o1=ck(X,1.),ck(X,b); I=q['I'][k]; d=I.argmax(1)
            print(f'{co}: bias factor {b:.3f}\n   annotated          ',L(q['lab'][k]),'\n   transistors        ',L(d),'\n   model, pin shift   ',L(o0.argmax(1)),int((o0.argmax(1)==d).sum()),'of',len(d),'\n   model, both effects',L(o1.argmax(1)),int((o1.argmax(1)==d).sum()),'of',len(d))
            f=lambda o:[np.sqrt((((I-I.mean(1,keepdims=True))-(o-o.mean(1,keepdims=True)))**2).mean())*1e6]; print('   difference of the currents from their mean, circuit minus model, rms uA: pin shift %.1f, both %.1f'%(f(o0)[0],f(o1)[0]),flush=True)
    else:
        X,y,r=feat(g.DS1); sh=lambda co:(lambda q:np.nanmedian(q['X']-(q['V'][:,:8]-q['V'][:,8:9]),0))(np.load(f'{R_}/clscor_{co}.npz')); t=sh('tt'); st=lambda D,b:stats(cur(n,prepb(X+D,c,h,b),b).argmax(1),y)[:5].round(2)
        print('design',st(0,1.),flush=True)
        for co,v in (('tt',.2921),('ss',.3166),('ff',.2585)): print(co,'bias only',st(0,B(v)),'| pins only',st(sh(co)-t,1.),'| both',st(sh(co)-t,B(v)),flush=True)
