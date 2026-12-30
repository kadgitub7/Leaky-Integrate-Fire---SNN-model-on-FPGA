"""operating point of the quiet detector (input at rest) in all corners: systematic offsets and drain-source voltages of the input pairs, v9 against v10. usage: t_op.py [v9|v10 ...]"""
import sys,os; A=sys.argv[1:] or ['v9','v10']; sys.argv=['x']; os.environ.setdefault('TRIG','first')
import build10 as B; from fx import *; import det; from concurrent.futures import ThreadPoolExecutor
from t_detset import nodes,DEF
CO=[('ss',.83,37),('ss',.83,20),('tt',.879,37),('ff',.974,45),('sf',.85,37),('fs',.85,37)]; I0=dict(ss=92.4,tt=88.3,ff=117.,sf=88.3,fs=88.3)
V=('d_vref d_h d_p d_n d_e d_e0 xdet.ef d_ph d_vth d_s d_d d_w d_cz d_ew xdet.wn'.split(),[f'x_{i}' for i in (1,2,3,5,6,7,9,10,11,13,14,15)]+['xdet.t1','xdet.t2','xdet.t9','xdet.t5'])
TIE=dict(refr=0,refrb=1,az=1,azb=0,azd=1,azdb=0,en=1,enb=0,smp=1,clr=0,vss=0,win=0,rst=0)      # auto-zero loop closed, re-trigger comparator on; comparator outputs free
def analog(S,ver):   # analog part of the detector without gates: unique operating point
    b=re.search(r'(?ms)^\.subckt rpeak_detector_%s ([^\n]*)\n(.*?)^\.ends'%ver,S); L=[l for l in b[2].split('\n') if re.match(r'X(O|T\d|M|C|S)',l) and not re.match(r'XT(15|22|t)|XC(7|8|10|14) |XSt',l)]
    ds=b[1].split(); o=[]
    for l in L:
        w=l.split(); k=next(i for i,x in enumerate(w) if x.startswith('sky130') or x.startswith('ota')); w[1:k]=[('vdd' if TIE[x] else '0') if x in TIE else x if x in('vb','vdd') else 'ecg0' if x=='ecg' else 'd_'+x if x in ds else 'xdet.'+x for x in w[1:k]]; w[0]=w[0][:2]+'_'+w[0][2:]; o.append(' '.join(w))
    return 'Xdb vb d_vref d_vg vdd 0 bias9\n'+'\n'.join(o)
def go(a):
    ver,(co,v,T)=a; S=(B.subckts() if ver=='v10' else det.subckts()); inst=analog(S,ver)
    Z=np.load(f'{det.HERE}/results/detset.npz'); ns=dict(zip(Z['n'].tolist(),Z['v'].tolist())); q=[re.sub(r'^x_(\d+)$',r'xo_\1.x',x) for x in V[0]+V[1]]
    n=f"""* op
{lib(co)}
.option gmin=1e-16 reltol=1e-5 abstol=1e-16 vntol=1e-7 itl1=2000 method=gear klu
.temp {T}
{S}
{v9('smt','nor2','nand2','inv')}
Vdd vdd 0 {v}
I0 0 vb {I0[co]}p
{DIO}
Ve ecg0 0 .245
Vr rs0 0 0
{inst}
.nodeset {' '.join(f'v({a})={b+(v-.9 if b>.45 else 0):.4f}' for a,b in ns.items() if a.count('.')<2 and a not in ('vb','trig'))}
.control
op
set wr_singlescale
wrdata @OUT@ {' '.join(f'v({x})' for x in q)} i(vdd)
quit
.endc
.end
"""
    d=run(f'op_{ver}_{co}_{T}_{os.getpid()}',n,timeout=200); return ver,co,v,T,dict(zip(V[0]+V[1]+['i'],np.atleast_2d(d)[-1,1:]))
if __name__=='__main__':
    for ver,co,v,T,d in ThreadPoolExecutor(4).map(go,[(a,c) for a in A for c in CO]):
        g=lambda x:d[x]*1e3; r=g('d_vref'); print(f'{ver:4s} {co} {v} {T}C vref {r:.0f} | offsets mV: h {g("d_h")-r:.1f} p {g("d_p")-r:.1f} n {g("d_n")-r:.1f} s {g("d_s")-r:.1f} w {g("d_w")-r:.1f} wn {g("xdet.wn")-r:.1f} cz {g("d_cz")-r:.1f} | e-e0 {g("d_e")-g("d_e0"):.1f} floor ph-e {g("d_ph")-g("d_e"):.1f} (ef-e0 {g("xdet.ef")-g("d_e0"):.1f}) vth-e {g("d_vth")-g("d_e"):.1f} | load Vsg',' '.join(f'{k[2:]}:{v*1e3-g(k):.0f}' for k in V[1][:-4]),f'| pair Vds o2 {g("x_2")-g("xdet.t2"):.0f} o9 {g("x_9")-g("xdet.t9"):.0f} o5 {g("x_5")-g("xdet.t5"):.0f} | {-d["i"]*v*1e9:.2f} nW',flush=True)
