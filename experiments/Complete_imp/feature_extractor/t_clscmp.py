"""where the drawn classifier differs from the schematic: one DS1 beat, inner nodes at the decision and before. usage: WTS=weights_v2 t_clscmp.py sch|drawn beat(0..3) ; t_clscmp.py cmp beat"""
import sys; A=sys.argv[1:]; sys.argv=['x']; import clsfast as F; from clsfast import *; t_=os.environ['TEMP'].replace('\\','/')+'/clf2/'
NODES=['v(vrh)','v(vcm)','v(pb)']+[f'v(b{i})' for i in range(8)]+[f'v(rn{i})' for i in range(8)]+[f'v(rp{i})' for i in range(8)]+[f'v(h{j})' for j in range(0,64,4)]
if A[0]=='cmp':
    q=Q=F.Q+NODES; D={}
    for w in('sch','drawn'): d=np.loadtxt(t_+f'kclscmp_{w}_{A[1]}_0.txt'); T=d[:,0]*1e6; X=d[:,1::2]; D[w]=(T,X); ts=T[(X[:,11]>.9)&(T>10)][0]; print(w,'answer',round(ts-10,3),'us | class currents uA at 2.0 2.3 2.5 us and at the answer:',*[np.round([np.interp(10+x,T,X[:,12+k])*1e6 for k in range(5)],2).tolist() for x in(2.0,2.3,2.5,ts-10)])
    at=lambda w,x:np.array([np.interp(10+x,D[w][0],D[w][1][:,j]) for j in range(len(q))]); a,b=at('sch',2.5),at('drawn',2.5); r=q.index('v(vrh)')
    for j,n in enumerate(q):
        if n.startswith('v(') and n not in('v(en)','v(stb)') and n[2]!='y': print(f'   {n:9s} schematic {a[j]*1e3:8.2f} drawn {b[j]*1e3:8.2f} difference {(b[j]-a[j])*1e3:+6.2f} mV')
    raise SystemExit
z=np.load('results/smp_DS1w.npz'); fs=sorted(__import__('glob').glob('results/cls_DS1w_*.npz')); O={q:np.concatenate([np.load(f)[q] for f in fs]) for q in('I','id')}; ix=np.load('results/clspex_0.npz')['ix']; i=ix[int(A[1])]; F.Q[:]=F.Q+NODES
if A[0]=='drawn': sys.path.insert(0,'../layout'); import sys_cls; net0=F.net; F.net=lambda *a,**k:sys_cls.flat(net0(*a,**k),R='R' in A)
import shutil; rd=F.read; F.read=lambda f,*x:(shutil.copy(f,f.replace('clscmp_','kclscmp_')),rd(f,*x))[1]
F.batch(f'clscmp_{A[0]}_{A[1]}',[z['V'][int(np.flatnonzero(z['id']==O['id'][i])[0])]]); print('done',A)
