"""shared-model extraction (sp.slim) against the untouched PDK wrappers: DC currents and transient for every size used"""
from sp import *; from chip import *; from concurrent.futures import ThreadPoolExecutor
devs=sorted({(k[1],k[2],k[3]) for k in re.finditer(r'(sky130_fd_pr__[np]fet\w+) w=([\d.]+)u l=([\d.]+)u',subckts()+core(np.full((9,1),1e-5),np.full((9,1),1e-7),np.full((2,5),1e-5)))})
def one(a):
    c,part,full=a; D=devs[part::3]; s=lambda t:-1 if 'pfet' in t else 1
    net=f'* s\n{lib(c)}\n{OPT}\n'+'\n'.join(f'X{i} d{i} g{i} 0 0 {t} w={w}u l={l}u\nVd{i} d{i} 0 {s(t)*.6}\nVg{i} g{i} 0 pwl(0 0 1u {s(t)*1.8})' for i,(t,w,l) in enumerate(D))
    d=run(f'sl{c}{part}{int(full)}',net+'\n.tran 10n 1u\n.control\nrun\nwrdata @OUT@ '+' '.join(f'i(vd{i}) i(vg{i})' for i in range(len(D)))+'\nquit\n.endc\n.end\n',full=full,area=False); t=np.linspace(.02e-6,1e-6,50); return np.array([np.interp(t,d[:,0],d[:,k]) for k in range(1,d.shape[1],2)])
if __name__=='__main__':
    J=[(c,p) for c in ('tt','ss','ff') for p in range(3)]
    B=[one((*j,False)) for j in J]; A=[]
    def ref(j):
        f=f'{RUN}/slref_{j[0]}{j[1]}.npz'; k=str(devs)
        if os.path.exists(f) and str(np.load(f)['k'])==k: return np.load(f)['a']
        a=one((*j,True)); np.savez(f,a=a,k=k); return a
    for j,a,b in zip(J,ThreadPoolExecutor(3).map(ref,J),B): print(j,len(a)//2,'sizes, max current difference relative to full scale: %.2e'%(np.abs(a-b).max(1)/np.abs(a).max(1)).max(),flush=True)
