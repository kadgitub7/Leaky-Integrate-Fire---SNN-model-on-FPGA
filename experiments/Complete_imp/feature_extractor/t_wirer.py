"""voltage drop in the wires of the two ReRAM arrays, from the drawn geometry (layout/genarr.py), and what it does to currents and decisions. DS1 beats only.
rows of layer 1: metal 2, 2.3 um wide, one end driven; columns: metal 1, 0.32 um wide, read at the lower end; 1.2 um per column, 3.3 um per row. Sheet resistance 0.125 ohm (SKY130 metal 1 and 2, typical).
First order: every cell keeps its current, the drops along row and column are subtracted from its voltage; repeated once with the new currents. LEAD = extra wire in series with every row and column (squares).
usage: WTS=weights_v2 t_wirer.py [number of beats]"""
import sys; ARGS=sys.argv[1:]; sys.argv=['x']
from train2 import *
RS=.125; L1=dict(row=1.2/2.3*RS,col=3.3/.32*RS); L2col=3.3/.32*RS
def cellI(v,g):      # current of every cell for its own voltage; v: beats x rows x cols
    u=K.interp(v,K._v,K._u); w=K.interp(g,K._g,K._w)*g.unsqueeze(-1); return (u*w).sum(-1)
def solve(x,g,row,col,rr=0.,rc=0.,it=3):      # x: beats x rows, driven at column 0; columns collected below row 0. -> column currents, largest drops
    v0=x.unsqueeze(-1).expand(-1,-1,g.shape[1]); i=cellI(v0,g); d=torch.zeros_like(i)
    for _ in range(it):
        t=i.flip(2).cumsum(2).flip(2); dr=(t*row).cumsum(2)+t[:,:,:1]*rr*RS; s=i.flip(1).cumsum(1).flip(1); dc=(s*col).cumsum(1)+s[:,:1]*rc*RS; d=dr+dc; i=cellI(v0-d,g)
    return i.sum(1),abs(dr).amax(),abs(dc).amax()
def run(n,x,k=1.,rr=0.,rc=0.):
    gp,gn,g2=[q.detach() for q in n.conduct()]; RF=N_.RF; G=(gp+gn).sum(0); f=1+RF*G; x=torch.cat([x,torch.full((len(x),1),float(P_['b1']))],1); X=torch.cat([-x,x],1); g1=torch.cat([gp,gn]); i,a,b=solve(X,g1,L1['row']*k,L1['col']*k,rr,rc); J=-i
    h=(RF*J+float(P_['o'])*f)/(1+f/float(P_['A'])); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+RF+1/G)/(G*RF); h=torch.where(h>0,h,-leak*J*RF).clamp(max=.75); I,c,d=solve(torch.cat([h,torch.full((len(h),1),float(P_['b2']))],1),g2,0.,L2col*k,0.,rc); return I*1e6,J*1e6,(a,b,c,d)
if __name__=='__main__':
    n=as2(load()[0]); d=np.load(f'{R_}/ds1_inputs.npz'); j=np.random.default_rng(0).permutation(len(d['y']))[:int(ARGS[0]) if ARGS else 3000]; x,y=torch.tensor(d['x'][j]),d['y'][j]; print('weights',os.environ.get('WTS','weights'),'|',len(j),'DS1 beats | resistance end to end: row of layer 1 %.1f ohm, column of layer 1 %.1f ohm, column of layer 2 %.1f ohm'%(64*L1['row'],18*L1['col'],65*L2col))
    B=lambda *a:(lambda o:(torch.cat([q[0] for q in o]).numpy(),torch.cat([q[1] for q in o]).numpy(),np.max([[float(u) for u in q[2]] for q in o],0)))([run(n,b,*a) for b in x.split(200)])
    I0,J0,_=B(0.); chk=n.currents(x).detach().numpy()*1e6; print('check without wires against the model, uA',abs(I0-chk).max().round(4),'| accuracy %.2f'%(100*(I0.argmax(1)==y).mean()))
    for t,a in (('wires as drawn',(1.,)),('wires 3 times as long',(3.,)),('as drawn, 100 squares more in every row and column',(1.,100.,100.)),('as drawn, 500 squares more',(1.,500.,500.))):
        I,J,m=B(*a); e=I-I0; r=e-e.mean(1,keepdims=True); print(f'{t}: largest drop mV row {m[0]*1e3:.2f}, column {m[1]*1e3:.2f}, layer 2 column {m[3]*1e3:.2f} | column currents rms {np.sqrt(((J-J0)**2).mean())*1e3:.0f} nA | class currents: mean {e.mean():+.2f} uA, without common part {np.sqrt((r**2).mean()):.3f} uA rms | decisions changed {(I.argmax(1)!=I0.argmax(1)).sum()}, accuracy {100*(I.argmax(1)==y).mean():.2f}',flush=True)
