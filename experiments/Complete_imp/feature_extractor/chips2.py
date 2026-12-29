"""the ten simulated chips of score_chips.py (same random draws, own detector each) with the refitted classifier model and the right effect of a neuron's offset, vo*(1+RF*G) (t_neuoff.py; net.py had vo*(1-RF*G)). usage: chips2.py seed ... | check"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from cornercls import *; from clsmodel import *; import clsmodel as K, ftwin,sc; from score_chips import SO,SG,ST,jk,missed; from net import spread,draw,BASE,SIGG
def currents(gs,H,p,off,mi,right=True):
    gp,gn,g2=gs; vo,vr,rf,ro=off; RF=N_.RF; G=(gp+gn).sum(0); x=torch.tensor(np.c_[rows(H,p),np.full(len(H),float(p['b1']))].astype('f4')); J=-lin(-x-vr[0],gp)-lin(x-vr[1],gn); f=1+RF*G; o=float(p['o']); R=RF*rf
    h=(R*J+o*f-vo*(f if right else (RF*G-1)))/(1+f/float(p['A'])); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+RF+1/G)/(G*RF); h=torch.where(h>0,h,-leak*J*RF).clamp(max=.75); return (lin(torch.cat([h,torch.full((len(h),1),float(p['b2']))],1),g2,float(p['e']))-ro[0]*g2.sum(0))*mi*1e6
if __name__=='__main__':
    n,c,h=load(); p=par(); A_=ARGS
    if A_[0]=='check':
        H=np.load(f'{R_}/smp_DS1c.npz')['V']; H=H[:,:8]-H[:,8:9]; g_=tuple(q.detach() for q in n.conduct()); z=(torch.zeros(1,64),torch.zeros(2,9),torch.ones(1,64),torch.zeros(1,1,5)); print('zero errors against cur2, largest difference uA',abs(currents(g_,H,p,z,1.).numpy()-cur2(n,H,p)).max()); sys.exit()
    for s in map(int,A_):
        ftwin.CHIP[0]=s; ftwin._ft.clear(); sc._c.clear(); q=np.random.default_rng(1000+s); X,y,r=feat(g.DS2,ts=1+ST*q.normal(),k=.178,seed=s,kick=.27); X=X*(1+SG*q.normal(size=8))+SO*q.normal(size=8); M=missed(g.DS2)
        H=(X+KS*CK-KO)/(1+KS); t=torch.Generator().manual_seed(100+s); gs=tuple(spread(u.detach(),SIGG,t) for u in n.conduct()); off,mi=draw(BASE,n.H,t); Y=np.r_[y,M]
        for nm,rt in (('refit',True),('refit, old offset formula',False)):
            P=np.r_[np.concatenate([currents(gs,b,p,off,mi,rt).numpy().argmax(1) for b in np.array_split(H,30)]),np.full(len(M),9)]; print(s,nm,np.r_[stats(P,Y),jk(P,Y)*100].round(2),'precision S V F',[round(100*float(((P==c_)&(Y==c_)).sum()/max(1,(P==c_).sum())),1) for c_ in (1,2,3)],flush=True)
