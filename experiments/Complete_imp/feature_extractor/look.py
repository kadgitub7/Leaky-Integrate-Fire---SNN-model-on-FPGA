import sys,os,numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
SAVE='trig go vcm vb e0 e1 busy bd ps pr rm rr em f0 f1 f2 f3 f4 f5 f6 f7 vh h0 h1 m0 m1 q14 q69 q83 upd trk ck s0 s1 la lb rst i'.split()
z=np.load(os.environ['TEMP']+f'/clf2/{sys.argv[1]}.npz'); d=z['d']; a,b=float(sys.argv[2]),float(sys.argv[3]); s=sys.argv[4].split(','); w=np.where((d[:,0]>=a)&(d[:,0]<=b))[0]; st=max(1,len(w)//int(sys.argv[5]) if len(sys.argv)>5 else 1)
print('t',*s)
for i in w[::st]: print(f'{d[i,0]*1e3:.4f}',*[f'{d[i,1+SAVE.index(q)]:.3f}' if q!='i' else f'{d[i,-1]*1e9:.1f}' for q in s])
