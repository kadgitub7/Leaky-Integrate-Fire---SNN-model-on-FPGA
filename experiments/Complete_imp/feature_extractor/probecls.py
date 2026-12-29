"""transistor classifier on DS1 beats with the inner nodes recorded at the decision (row voltages, column nodes, 64 neuron outputs, class-line nodes, bias), to see which stage differs from the model. CO=ss|ff: that corner with its supplies. usage: probecls.py set first last -> results/probe_<set>_<first>.npz"""
import os; os.environ.setdefault('TRIG','first')
from clsfast import *; import clsfast as K
S,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); z=np.load(f'{R_}/smp_{S}.npz')
IN=[f'v({p}{i})' for i in range(9) for p in ('rn','rp')]+[f'v(c{j})' for j in range(64)]+[f'v(h{j})' for j in range(64)]+[f'v(e{k})' for k in range(5)]+['v(vrh)','v(vdd)','v(vcm)']
# corners: fine steps as in clscor.py's repeats; with coarse ones runs stop or a row lands in a wrong state while the supply comes up
CO=os.environ.get('CO','tt'); from clscor import VS; n=K.net(CO,*((VS[CO][0],) if CO!='tt' else ()),**(dict(va=VS[CO][1],step='5n 14.5u 0 20n',rel='1e-4') if CO!='tt' else {})); s='.save '+' '.join(Q); assert s in n; n=n.replace(s,s+' '+' '.join(q for q in IN if q not in Q)); tag=f'prb_{S}_{a}'; o=os.environ['TEMP'].replace('\\','/')+f'/clf2/{tag}'; c=['.control']
for v,x in enumerate(z['V'][a:b]):
    c+=[f'alter vh{k} dc = {u:.6f}' for k,u in enumerate(x)]+['run',f'wrdata {o}_{v}.txt {" ".join(Q)}',f'wrdata {o}_{v}i.txt {" ".join(IN)}','destroy all']
w=time.time(); sp.run(tag,n+'\n'.join(c+['quit','.endc','.end',''])+'\n',data=False,timeout=5000); I,P,X,V_=[],[],[],[]
for v in range(b-a):
    r=read(f'{o}_{v}.txt') if os.path.exists(f'{o}_{v}.txt') else None
    if r is None: print('beat',a+v,'did not finish, left out',flush=True); continue
    V_.append(a+v); d=np.loadtxt(f'{o}_{v}i.txt'); I.append(r[0]); X.append(r[4]); P.append([np.interp(r[3]+10,d[:,0]*1e6,d[:,1+2*j]) for j in range(len(IN))]); os.remove(f'{o}_{v}.txt'); os.remove(f'{o}_{v}i.txt')
np.savez(f'{R_}/probe_{S}_{a:02d}.npz',I=np.array(I),X=np.array(X),P=np.array(P),names=np.array(IN),id=z['id'][V_],lab=z['lab'][V_],V=z['V'][V_]); print('done',a,b,f'{time.time()-w:.0f} s',flush=True)
