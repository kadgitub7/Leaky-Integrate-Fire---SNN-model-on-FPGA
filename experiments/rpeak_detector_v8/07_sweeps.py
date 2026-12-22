"""usage: part(0..2). One-at-a-time sweeps round the rounded design point, all 44 records."""
import sys; from v8 import *
part=int(sys.argv[1]); UP=2; D=with_ref(load_all(UP),UP); ex=ThreadPoolExecutor(2)
N=dict(fl=7.,fh=1.,a=0.,ts=.005,k=.55,floor=.09,ta=.022,td=2.2,refr=.2,g=2.2,tg=.15,ff=80.,fhf=1.,h=.006,eta=.75,d2=.8,tam=.03,tdm=4.)
def line(ch,lab):
    R=list(ex.map(lambda d:ev8(d,{**N,**ch},UP),D)); t=np.sum([r[:3] for r in R],0); e=np.concatenate([r[3] for r in R]); m=np.median(e); q=abs(e-m)
    print('%-26s Se %.2f PPV %.2f FN %4d FP %4d | lag %.2f within2.8 %.1f%% >4ms %.2f%% P95 %.1f'%(lab,*summary(*t),t[1],t[2],m,(q<=2.8).mean()*100,(q>4).mean()*100,np.percentile(q,95)),flush=True)
line({},'NOMINAL')
S=[[('d2',[.4,.6,.7,.8,.9,.95]),('eta',[.05,.6,.7,.8,.85]),('h',[.002,.012,.025]),('tam',[.01,.1]),('tdm',[2,10]),('ff',[40,60,110]),('fhf',[.5,2])],
   [('fl',[5,6,8,10,13]),('ts',[.003,.007,.010]),('k',[.4,.45,.5,.6,.65,.7]),('floor',[.03,.06,.075,.11,.13]),('ta',[.01,.015,.035,.06])],
   [('td',[1,1.5,3,5]),('refr',[.18,.22,.25,.28,.3]),('g',[0,1,1.5,3.5]),('tg',[.08,.11,.2,.3])]][part]
for k,vs in S:
    for v in vs: line({k:v},f'{k}={v}')
if part==2:
    f=0
    for d in D:
        if len(d['vf']):
            t=detect8(d['x'][prim(d)],1/(FS*UP),tuple(float(N[k]) for k in KEYS))[0]; n=sum(((t>a)&(t<b)).sum() for a,b in d['vf']); f+=n; print('VF record',d['rec'],'fires inside flutter',n,'of %.0f s'%sum(b-a for a,b in d['vf']))
