"""which stage of the classifier makes the class currents differ from the model: measured node voltages (probecls.py) are put into the model one stage after the other. usage: stageerr.py [set]"""
import sys; S=sys.argv[1] if len(sys.argv)>1 else 'DS1n'; sys.argv=['x']
from cornercls import *; import glob,net as N_; from clsys import DC
n,c,h=load(); gp,gn,g2=[q.detach() for q in n.conduct()]; F=sorted(glob.glob(f'{R_}/probe_{S}_*.npz')); D=[np.load(f) for f in F]; nm=list(D[0]['names']); P=np.concatenate([d['P'] for d in D]); I=np.concatenate([d['I'] for d in D])*1e6; X=np.concatenate([d['X'] for d in D]); V=np.concatenate([d['V'] for d in D])
v=lambda q:P[:,[nm.index(f'v({a})') for a in q]]; T=lambda x:torch.tensor(np.asarray(x,'f4')); ref=v(['vcm'])   # rows, neurons and class sinks all work around the buffered level vcm, not vrh
rn,rp=v([f'rn{i}' for i in range(9)])-ref,v([f'rp{i}' for i in range(9)])-ref; cn=v([f'c{j}' for j in range(64)])-ref; hh=v([f'h{j}' for j in range(64)])-ref; e=v([f'e{k}' for k in range(5)])-ref
H=V[:,:8]-V[:,8:9]; Z=prepb(H+KO+KS*(H-CK),c,h,1.); x=np.c_[Z,np.full(len(Z),4.)]*N_.KX; x=np.clip(x,-.15,.15)
print('beats',len(I),'level vcm mV',(ref[:,0]*1e3).round(1),'held reference vrh',(v(['vrh'])[:,0]*1e3).round(1),'vdd',v(['vdd'])[:,0].round(4))
print('bias row rp8 mV',(rp[:,8]*1e3).round(1),'rn8',(rn[:,8]*1e3).round(1),'design +-150')
for i in range(8): print(f'  row {i}: rp measured against model, mV, slope %.3f shift %.1f rest %.1f | rn slope %.3f shift %.1f'%(*(lambda q:(q[0],q[1]*1e3,(rp[:,i]-np.polyval(q,x[:,i])).std()*1e3))(np.polyfit(x[:,i],rp[:,i],1)),*(lambda q:(q[0],q[1]*1e3))(np.polyfit(x[:,i],rn[:,i],1))))
print('column nodes minus reference mV: mean %.2f sd %.2f, slope against column current'%(cn.mean()*1e3,cn.std()*1e3)); 
def hid(vp,vn,o=0.):      # model neurons from given row voltages
    J=N_.lin3(T(vp),gp,o)+N_.lin3(T(vn),gn,o); gc=(gp+gn).sum(0); gr=g2[:-1].sum(1); leak=1/gr/(1/gr+N_.RF+1/gc)/(gc*N_.RF); return (torch.where(J>0,J,-leak*J)*N_.RF).clamp(max=.75).numpy(),J.numpy()
def out(hv,hb,o=0.): return N_.lin3(torch.cat([T(hv),T(hb).reshape(-1,1)],1),g2,o).numpy()*1e6
h0,J0=hid(x,-x); h1,J1=hid(rp,rn); B0=np.full(len(I),.15); B1=rp[:,8]
def cellsum(vv,g,o): return np.stack([N_.lin3(T(vv-o[:,k:k+1]),g[:,k:k+1]).numpy()[:,0] for k in range(o.shape[1])],1)
J2=cellsum(rp,gp,cn)+cellsum(rn,gn,cn); on=J1>2e-7
print('neurons, active: measured h against RF*J (rows and column nodes measured): slope %.4f shift %.2f mV rest %.2f mV'%(*(lambda q:(q[0],q[1]*1e3,(hh[on]-np.polyval(q,(J2*N_.RF)[on])).std()*1e3))(np.polyfit((J2*N_.RF)[on],hh[on],1)),)); hi=(J2*N_.RF)>.35
print('   above 350 mV: measured minus RF*J mean %.1f mV (%d)'%(((hh-J2*N_.RF)[hi]).mean()*1e3,hi.sum()),'| inactive: measured h mean %.2f mV, model %.2f mV'%(hh[~on].mean()*1e3,h1[~on].mean()*1e3),'| largest h %.3f V, model %.3f'%(hh.max(),h0.max()))
print('class nodes minus reference mV',(e.mean(0)*1e3).round(2),'sd',(e.std(0)*1e3).round(2))
r=lambda a,t:print(f'{t:62s} mean',(I-a).mean(0).round(2),'rms %.2f, after removing the common part %.2f'%(np.sqrt(((I-a)**2).mean()),np.sqrt((((I-a)-(I-a).mean(1,keepdims=True))**2).mean())))
print('transistors minus model, uA (N S V F Q)'); r(out(h0,B0),'model as trained'); r(out(h1,B0),'+ measured row voltages'); r(out(hh,B0),'+ measured neuron outputs'); r(out(hh,B1),'+ measured bias row of layer 2'); a=cellsum(np.c_[hh,B1],g2,e)*1e6; r(a,'+ measured class nodes (all voltages measured: cells only)')
r(out(h0,B1),'only the layer-2 bias row measured'); q=[np.polyfit(a[:,k],I[:,k],1) for k in range(5)]; print('cells: gain per class',[round(u[0],3) for u in q],'shift uA',[round(u[1],2) for u in q])
from clsys import DC
b=ref[0,0]/.302; Xr=X+V[:,8:9]-v(['vrh'])      # features against the held reference at the decision
print(f'bias factor vcm/.302 = {b:.4f}; bias row / .15 = {rp[0,8]/.15:.4f}'); print('features against the held reference minus trained pin model, mV',((Xr-(H+KO+KS*(H-CK)))*1e3).mean(0).round(1),'DC is',(DC*1e3).round(1))
for i in range(8): print(f'  row {i}: model x mV',(x[:,i]*1e3).round(1),'\n         measured (rp-rn)/2',((rp-rn)[:,i]/2*1e3).round(1),'common',((rp+rn)[:,i]/2*1e3).round(1))
