"""inside the decision circuit of the drawn classifier: one beat with all inner nodes. usage: WTS=weights_v2 t_wtadbg.py sch|drawn part beat ; t_wtadbg.py show part beat"""
import sys; A=sys.argv[1:]; sys.argv=['x']; import clsfast as F; from clsfast import *; t_=os.environ['TEMP'].replace('\\','/')+'/clf2/'; p,b=A[1],int(A[2])
nm=lambda w:['v(vdd)','v(nb)']+[f'v(i{k})' for k in range(5)]+[f'v({w}{a}{k})' for a in 'nqpw' for k in (0,1,2,3,4)]+[f'v({w}c)']
Q0=list(F.Q); pre={'sch':'xwta.','drawn':'wta_'}
if A[0]=='show':
    for w in ('sch','drawn'):
        d=np.loadtxt(t_+f'kwta_{w}_{p}{b}_0.txt'); T=d[:,0]*1e6-10; X=d[:,1::2]; q=Q0+nm(''); j=q.index; at=lambda n,x:np.interp(x,T,X[:,j(n)]); print(w)
        for x in (1.,1.5,2.,2.3,2.5,2.56,2.62,2.7): print(f'  {x:.2f} us stb {at("v(stb)",x):.2f} | I uA',' '.join(f'{at(f"i(vm{k})",x)*1e6:6.2f}' for k in range(5)),'| '+' | '.join(a+' '+' '.join(f'{at(f"v({a}{k})",x)*1e3:5.0f}' for k in (0,1,2,3)) for a in 'inqpw'),'| c %.0f'%(at('v(c)',x)*1e3))
    raise SystemExit
z=np.load('results/smp_DS1w.npz'); fs=sorted(__import__('glob').glob('results/cls_DS1w_*.npz')); ids=np.concatenate([np.load(f)['id'] for f in fs]); i=np.load(f'results/clspex12_{p}.npz')['ix'][b]; F.Q[:]=F.Q+nm(pre[A[0]])
if A[0]=='drawn': sys.path.insert(0,'../layout'); import sys_cls; net0=F.net; F.net=lambda *a,**k:sys_cls.flat(net0(*a,**k),R=True)
import shutil; rd=F.read; F.read=lambda f,*x:(shutil.copy(f,t_+f'kwta_{A[0]}_{p}{b}_0.txt'),rd(f,*x))[1]
F.batch(f'wta_{A[0]}_{p}{b}',[z['V'][int(np.flatnonzero(z['id']==ids[i])[0])]]); print('done',A)
