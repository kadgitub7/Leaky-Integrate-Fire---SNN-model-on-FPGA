"""how much resistance the 1.8 V line and the ground of the classifier may have (issue O13): the same DS1 beats with a series resistor (and 5 nH of bond wire) in the supply, ground side counted as part of it, 200 pF on the chip side. 3 ordinary beats and 3 close decisions. usage: WTS=weights_v2 t_rsup.py ohm ...  -> results/rsup_<ohm>.npz"""
import sys; A=sys.argv[1:]; sys.argv=['x']; import clsfast as F; from clsfast import *
z=np.load('results/smp_DS1w.npz'); fs=sorted(__import__('glob').glob('results/cls_DS1w_*.npz')); O={q:np.concatenate([np.load(f)[q] for f in fs]) for q in('I','dec','E','ts','id')}; s=np.sort(O['I'],1); mg=s[:,-1]-s[:,-2]; o=np.argsort(mg); ix=np.r_[o[1:4],o[[24,32,40]]]; V_=[z['V'][int(np.flatnonzero(z['id']==O['id'][i])[0])] for i in ix]
net0=F.net
for r in A:
    def net(*a,**k):
        n=net0(*a,**k); assert n.count('Vdda vdda 0')==1; return n.replace('Vdda vdda 0',f'Rsu vsup vsl {r}\nLsu vsl vdda 5n\nRdm vsl vdda 50\nCsu vdda 0 200p\nVdda vsup 0')
    F.net=net if float(r)>0 else net0; I,y,E,ts,X,ys=F.batch(f'rsup_{r}',V_); d=np.array([int(np.argmax(q)) if (q>.9).sum()==1 else -1 for q in y]); np.savez(f'{R_}/rsup_{r}.npz',I=I,E=E,ts=ts,dec=d,ix=ix)
    print(f'{r} ohm: same class {int((d==O["dec"][ix]).sum())} of {len(ix)} | largest current change {abs(I-O["I"][ix]).max()*1e6:.2f} uA, of the margin {max(abs(np.diff(np.sort(a)[-2:])[0]-np.diff(np.sort(b)[-2:])[0]) for a,b in zip(I,O["I"][ix]))*1e6:.2f} uA (margins {np.round(mg[ix]*1e6,2)}) | energy {E.mean():.2f} against {O["E"][ix].mean():.2f} nJ | answer {ts.max():.3f} us',flush=True)
