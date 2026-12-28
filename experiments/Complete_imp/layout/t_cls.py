"""classifier with extracted decision circuit and array wiring against the schematic, on DS1 beats that were already run as schematic (results/cls_DS1_*.npz). usage: t_cls.py first last"""
import os,sys; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','feature_extractor')); sys.path.insert(0,'.'); a,b=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x']
from clsfast import *; import glob
z=np.load('results/smp_DS1.npz'); fs=sorted(glob.glob('results/cls_DS1_*.npz')); R={k:np.concatenate([np.load(f)[k] for f in fs]) for k in('I','dec','E','ts','id')}
mg=np.array([np.sort(q)[-1]/np.sort(q)[-2] for q in R['I']]); o=np.argsort(mg); sel=np.r_[o[:12],o[len(o)//2:len(o)//2+4]][a:b]; ix=[int(np.flatnonzero(z['id']==R['id'][i])[0]) for i in sel]
w=time.time(); I,y,E,ts,X,ys=batch(f'pexcls_{a}',z['V'][ix],'tt',pexd=True); dec=[int(np.argmax(q)) if (q>.9).sum()==1 else -1 for q in y]
np.savez(f'results/pexcls_{a}.npz',I=I,E=E,ts=ts,dec=dec,sel=sel,I0=R['I'][sel],E0=R['E'][sel],dec0=R['dec'][sel],ts0=R['ts'][sel],mg=mg[sel])
for i,k in enumerate(sel): print(f'beat {k} margin {mg[k]:.3f}: schematic {R["dec"][k]} {R["E"][k]:.2f} nJ {R["ts"][k]:.2f} us | with wiring {dec[i]} {E[i]:.2f} nJ {ts[i]:.2f} us, largest current change {abs(I[i]/R["I"][k]-1).max()*100:.2f} %, current winner {np.argmax(I[i])}',flush=True)
print(f'{time.time()-w:.0f} s')
