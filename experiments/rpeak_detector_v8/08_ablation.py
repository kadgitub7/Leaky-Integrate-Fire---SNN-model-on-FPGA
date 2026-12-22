"""Ablations: which blocks earn their area?"""
import sys; from v8 import *; import full
part=int(sys.argv[1]); UP=2; D=with_ref(load_all(UP),UP); ex=ThreadPoolExecutor(2)
N=dict(fl=7.,fh=1.,a=0.,ts=.005,k=.55,floor=.09,ta=.022,td=2.2,refr=.2,g=2.2,tg=.15,ff=80.,fhf=1.,h=.006,eta=.75,d2=.8,tam=.03,tdm=4.)
def line(lab,ch,f=None):
    p={**N,**ch}; R=list(ex.map(f or (lambda d:ev8(d,p,UP)),D)); t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); m=np.median(e); q=abs(e-m)
    per={d['rec']:round(float((abs(r[3]-m)>4).mean()*100)) for d,r in zip(D,R)}
    # per-record consistency: error relative to that record's own median (what RR and fixed-delay sampling see)
    pr=np.concatenate([abs(r[3]-np.median(r[3])) for r in R])
    print('%-34s Se %.2f PPV %.2f | lag %.2f >4ms %.2f%% | about own-record median: <=2.8 %.1f%% P95 %.1f |'%(lab,*summary(*t),m,(q>4).mean()*100,(pr<=2.8).mean()*100,np.percentile(pr,95)),{k:per[k] for k in (108,111,117,118,203,228,233)},flush=True)
m0=lambda mode,g=2.2:(lambda d:full.ev(d,dict(fl=7,fh=1,a=0,ts=.005,k=.55,floor=.09,ta=.022,td=2.2,refr=.2,g=g,tg=.15,ff=80,fhf=1,h=.006,amin=.05),UP,mode))
J=[[('A next slope reversal only',{},m0(0)),('B |A| falling, no qualifier',{},m0(1)),('C nominal qualifier',{}),('D fast PA eta.8 tam5 d2.9',dict(tam=.005,eta=.8,d2=.9)),('E fast PA eta.8 tam5 d2.8',dict(tam=.005,eta=.8,d2=.8))],
   [('F fast PA eta.75 tam5 tdm10 d2.9',dict(tam=.005,eta=.75,d2=.9,tdm=10)),('G D + tdm10',dict(tam=.005,eta=.8,d2=.9,tdm=10)),('H fast PA eta.8 tam10 d2.8',dict(tam=.01,eta=.8,d2=.8)),('I D with d2=.6',dict(tam=.005,eta=.8,d2=.6)),('J eta.9',dict(tam=.005,eta=.9,d2=.9))],
   [('no Tguard refr.28',dict(g=0,refr=.28)),('no Tguard refr.30',dict(g=0,refr=.30)),('no Tguard refr.25 floor.095',dict(g=0,refr=.25,floor=.095)),('no Tguard refr.28 k.6',dict(g=0,refr=.28,k=.6)),('no Tguard refr.3 fl6 floor.08',dict(g=0,refr=.3,fl=6,floor=.08)),('fixed threshold only (no PH)',dict(k=.0001,g=0,refr=.28,floor=.12))]][part]
for j in J: line(*j)
