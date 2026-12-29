"""refitted model of the transistor classifier (netlist of 28 December, typical corner). Same structure as net.Chip.currents, but every stage uses what the circuit does instead of its design value; constants from fitcls.py (DS1 beats only), results/clsmodel.npz:
 input   (rp-rn)/2 of every channel as a curve of the stored feature voltage (bias level, centre, gain, compression at the ends)
 bias    bias rows at the measured level
 neuron  loop gain A and input offset o: h = (RF*J + o*(1+RF*G)) / (1+(1+RF*G)/A), G = sum of the column's conductances
 cell    current of the 1T1R cell as measured over voltage and conductance (cellcurve.py)
There is no correction per class. usage: from clsmodel import cur2"""
import numpy as np,torch,os; import net as N_
CO_=os.environ.get('CO','') and '_'+os.environ['CO']      # CO=ss|ff: constants of a corner (clsmodel_ss.npz, cellcurve_ss.npz); empty = typical
R_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'results')
_Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'results','cellcurve'+CO_+'.npz')); _T=lambda q:torch.tensor(_Z[q].astype('f4')); _v,_g,_u,_w=(_T(q) for q in 'vguw')
def interp(x,X,Y):      # linear interpolation, straight on beyond the ends; Y: points x terms -> x.shape x terms
    k=torch.searchsorted(X,x.detach().contiguous()).clamp(1,len(X)-1); t=((x-X[k-1])/(X[k]-X[k-1])).unsqueeze(-1); return Y[k-1]+t*(Y[k]-Y[k-1])
def lin(x,g,ov=0.):      # currents of all columns: measured cell surface (cellcurve.py)
    u=interp(x,_v,_u); w=interp(g,_g,_w)*g.unsqueeze(-1); return sum(u[...,r]@w[...,r] for r in range(u.shape[-1]))-ov*g.sum(0)
def rows(H,p):      # stored features (V, against the stored reference, order F1 F4 F2 F5 F6 F3 F7 F8) -> (rp-rn)/2, V
    H=np.asarray(H); return np.stack([np.interp(abs(H[:,i]) if i==1 else H[:,i],p['kx'][i],p['ky'][i]) for i in range(8)],1)
def hidden(x,gp,gn,g2,p):      # x: 9 row voltages (last one the bias row); positive weights sit on the row that falls with x, so a positive current leaves the column
    A,o=float(p['A']),float(p['o']); J=-lin(-x,gp)-lin(x,gn); G=(gp+gn).sum(0); RF=N_.RF; f=1+RF*G; h=(RF*J+o*f)/(1+f/A); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+RF+1/G)/(G*RF); return torch.where(h>0,h,-leak*J*RF).clamp(max=.75),J
def cur2(n,H,p,g=None,x=None):      # -> five class currents, uA
    gp,gn,g2=[q.detach() for q in (g or n.conduct())]; x=torch.tensor(np.c_[rows(H,p) if x is None else x,np.full(len(H),float(p['b1']))].astype('f4')); h,_=hidden(x,gp,gn,g2,p)
    return lin(torch.cat([h,torch.full((len(h),1),float(p['b2']))],1),g2,float(p['e'])).numpy()*1e6
def par(): z=np.load(f'{R_}/clsmodel{CO_}.npz'); return {k:z[k] for k in z.files}
