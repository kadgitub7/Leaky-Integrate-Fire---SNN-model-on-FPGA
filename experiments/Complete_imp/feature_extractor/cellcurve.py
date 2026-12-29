"""DC current of one programmed 1T1R cell (row to column) over row voltage and conductance, transistor against net.lin3; low-rank form for the matrix products: i = g * sum_r u_r(v) w_r(g). usage: cellcurve.py -> results/cellcurve.npz"""
import sys; sys.argv=['x']
from fx import *; import chip,sp,net as N_,torch
G=np.array([.1,1,2,3,5,7.5,10,13,16,20,24,28,32,36,40])*1e-6; VCM=.2907; VMX=.7
def dc(co='tt',vcm=VCM,vg=1.8,tag='cellc'):
    s=[x for x in chip.subckts().split('.subckt ') if x.startswith('cell ')or x.startswith('rram ')]; b='\n'.join('.subckt '+x.split('.ends')[0]+'.ends' for x in s)
    n=f"* cell\n{sp.lib(co)}\n{sp.OPT}\n.temp 37\n{b}\nVg g 0 {vg}\nVr r 0 0\n"+'\n'.join(f'Vc{i} c{i} 0 {vcm}\nX{i} r c{i} g cell Tf={float(chip.tf(g)):.6f}' for i,g in enumerate(G))+f"\n.control\ndc Vr {vcm-.2} {vcm+VMX+.001} .01\nwrdata @OUT@ {' '.join(f'i(vc{i})' for i in range(len(G)))}\nquit\n.endc\n.end\n"
    d=sp.run(tag,n); return d[:,0]-vcm,d[:,1::2]
if __name__=='__main__':
    CO=os.environ.get('CO',''); v,I=dc(**(dict(co=CO,vcm=dict(ss=.326,ff=.2347)[CO],vg=dict(ss=1.71,ff=1.98)[CO],tag='cellc'+CO) if CO else {})); L=N_.lin3(torch.tensor(v[:,None],dtype=torch.float64),torch.tensor(G[None],dtype=torch.float64)).numpy(); R=lambda x:np.interp(x,v,np.arange(len(v))).round().astype(int)
    print('cell current / (g*v), %; transistor (model as trained)\n    v mV :','  '.join(f'{x:>9d}' for x in (-150,-50,50,150,250,350,450,600,700)))
    for i,g in enumerate(G): print(f'{g*1e6:5.1f} uS :','  '.join(f'{100*I[j,i]/(g*v[j]):4.0f}({100*L[j,i]/(g*v[j]):3.0f})' for j in map(R,(-.15,-.05,.05,.15,.25,.35,.45,.6,.7))))
    from scipy.interpolate import PchipInterpolator as PC      # measured surface as sum_r u_r(v) w_r(g): the array stays a few matrix products
    g_=np.r_[0,np.geomspace(5e-8,40e-6,200)]; ig=np.c_[I[:,:1]/G[0],I/G]; Y=PC(np.r_[0,G],ig,axis=1)(g_); U,s_,W=np.linalg.svd(Y,full_matrices=False)
    for r in (1,2,3,4): e=(U[:,:r]*s_[:r])@W[:r]-Y; print(f'rank {r}: rest of i/g, rms {np.sqrt((e**2).mean())*1e3:.3f} mV, largest {abs(e).max()*1e3:.3f} mV')
    r=3; np.savez('results/cellcurve'+('_'+CO if CO else '')+'.npz',v=v,I=I,G=G,g=g_,u=U[:,:r]*s_[:r],w=W[:r].T)
