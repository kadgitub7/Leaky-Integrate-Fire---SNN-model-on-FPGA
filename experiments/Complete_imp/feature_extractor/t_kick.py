"""wake-up of the classifier's input stage alone (arrays, neurons and decision left out: seconds instead of minutes per beat): how far does every feature pin move against the reference from the capture to the decision? Held voltages of real beats of the same corner.
usage: [VRH=0 LVT5=0 for the version before 28 December] t_kick.py corner[:v9:va[:temp]] ..."""
import os,sys; A=sys.argv[1:]; sys.argv=['x']
from clsfast import *; import clsys
from cells import NL
VS=dict(tt=(.879,1.8),ss=(.830,1.71),ff=(.974,1.98)); W=[f'f{i}' for i in range(8)]+['vref','vrh' if clsys.VRH else 'vref','vcm','en','z_b5']
def one(a,keys=(0,3)):
    q=a.split(':'); co=q[0]; v9,va=map(float,q[1:3]) if len(q)>2 else VS[co]; tc=q[3] if len(q)>3 else '37'; z=np.load(f'{R_}/clscor_{co}.npz'); V=z['V'][list(keys)]
    n=net(co,v9=v9,va=va).replace('.temp 37',f'.temp {tc}'); n='\n'.join(l for l in n.split('\n') if not re.search(r'^X.* (cell Tf=.*|neuron|sink|wta|latch)$|^Vm\d|^\.save|^C[che]\d',l))
    o=os.environ['TEMP'].replace('\\','/')+f'/clf2/kick_{a.replace(":","_")}_{os.getpid()}'; c=['.save '+' '.join(f'v({x})' for x in dict.fromkeys(W)),'.control']
    for b,v in enumerate(V): c+=[f'alter vh{k} dc = {x:.6f}' for k,x in enumerate(v)]+['run',f'wrdata {o}_{b}.txt '+' '.join(f'v({x})' for x in W),'destroy all']
    sp.run('kick_'+a.replace(':','_')+f'_{os.getpid()}',n+'\n'.join(c+['quit','.endc','.end',''])+'\n',data=False,timeout=1500); r=[]
    for b in range(len(V)):
        d=np.loadtxt(f'{o}_{b}.txt'); os.remove(f'{o}_{b}.txt'); t=d[:,0]*1e6; D=d[:,1::2]*1e3; g=lambda x:np.array([np.interp(x,t,D[:,j]) for j in range(D.shape[1])]); on=t[(D[:,11]>900)&(t>10)]; p,e=g(9.9),g(on[-1]-.15); r.append(np.r_[e[:8]-e[9]-(p[:8]-p[8]),e[9]-p[9],e[10],e[12]-p[12]])
    return a,np.array(r)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    print('VRH',clsys.VRH,'VRD',clsys.VRD,'LVT5',LVT5,'| shift against the reference mV: F1 F4 F2 F5 F6 F3 F7 F8 | reference itself, vcm, bottom plate of F5')
    for a,r in ThreadPoolExecutor(int(os.environ.get('PAR','3'))).map(one,A):
        for x in r: print(f'  {a:18s}',x[:8].round(1),'|',x[8:].round(1),flush=True)
