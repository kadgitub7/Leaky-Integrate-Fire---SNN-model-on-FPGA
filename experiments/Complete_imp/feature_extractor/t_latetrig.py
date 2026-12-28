"""how many beats get a late or no first trigger when the detector's gate comparator sees the signal lower and smaller, as measured in the slow corner (leadin.py)? The detector team's circuit model, all 44 records, 11 uV noise. usage: t_latetrig.py [shift_mV:gain_factor ...] ; name=shift:gain also writes results/rec/fire_chip_<name>.npz for scoring"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); D9=os.path.join(H,'..','..','rpeak_detector_v9'); A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,D9)
from model9_final import *; from concurrent.futures import ThreadPoolExecutor
DS2='100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234'.split()
if __name__=='__main__':
    D=load_all(4); nz=white(11.,4,3)
    def one(a):
        nm,v=a.split('=') if '=' in a else ('',a); s,gf=map(float,v.split(':')); p={**F9}; p['oc']=p['oc']+s; p['G']=p['G']*gf; q=tuple(float(p[c]) for c in CK9); return a,nm,{str(d['rec']):sim9(d['x'][prim(d)],nz,1/(FS*4),q)[0] for d in D}
    with ThreadPoolExecutor(2) as ex: R=list(ex.map(one,['0:1']+A))
    base=R[0][2]
    for a,nm,o in R:
        if nm: np.savez_compressed(os.path.join(H,'results','rec',f'fire_chip_{nm}.npz'),**o)
        P=[]; T=np.zeros(5)
        for d in D:
            k=str(d['rec'])
            if k not in DS2: continue
            t=d['ann']/FS; t=t[(t>5)]; b=o[k]; b0=base[k]; f=lambda z:np.array([(lambda q:q[0] if len(q) else np.nan)(z[(z>x-.06)&(z<x+.12)]) for x in t]); e=(f(b)-f(b0))*1e3; n=len(t); ms=np.isnan(f(b))&~np.isnan(f(b0)); lt=e>15; T+=[n,ms.sum(),lt.sum(),(abs(e)<1).sum(),0]
            P.append((k,100*(ms.sum()+lt.sum())/n))
        P.sort(key=lambda x:-x[1]); print(f'comparator shift:gain {a:14s} DS2 beats {T[0]:.0f}: missed {100*T[1]/T[0]:.2f}%, >15 ms late {100*T[2]/T[0]:.2f}%, within 1 ms of typical {100*T[3]/T[0]:.1f}% | worst',' '.join(f'{k} {v:.1f}%' for k,v in P[:6]),flush=True)
