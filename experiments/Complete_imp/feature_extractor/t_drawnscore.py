"""what the wiring of the drawn classifier costs over all beats: gain of every class current, drawn against schematic, from the 12 DS1 beats of t_clspex.py, put into the refitted model with frozen weights. DS2 only scored. usage: WTS=weights_v2 t_drawnscore.py"""
import os,sys,glob; os.environ.pop('TRIG',None); sys.argv=['x']; os.environ['WTS']='weights_v2'
from cornercls import *; from clsmodel import *; import ftwin,sc; from exp3 import missed
fs=sorted(glob.glob('results/cls_DS1w_*.npz')); O=np.concatenate([np.load(f)['I'] for f in fs]); I=[];S=[]
for q in(0,1,2): z=np.load(f'results/clspex_{q}.npz'); I+=list(z['I']); S+=list(O[z['ix']])
I,S=np.array(I),np.array(S); gk=(I*S).sum(0)/(S*S).sum(0); r=I-gk*S; print('gain of N S V F Q',gk.round(4),'scatter around it, uA',(r.std(0)*1e6).round(2)); p=par(); n=load()[0]; rg=np.random.default_rng(0); sd=(r-r.mean(1,keepdims=True)).std()
for nm,rec in(('DS1',g.DS1),('DS2',g.DS2)):
    X,y,_=feat(rec); m=missed(rec); H=(X+KS*CK-KO)/(1+KS); C=np.concatenate([cur2(n,x,p) for x in np.array_split(H[y>=0],40)]); C=C*(1e-6 if abs(C).max()>1e-3 else 1); Y=np.r_[y[y>=0],m]
    for t,D in(('schematic',C),('as drawn',C*gk),('as drawn with scatter',C*gk+rg.normal(size=C.shape)*sd)): P=np.r_[D.argmax(1),np.full(len(m),9)]; print(nm,t,'accuracy %.2f'%(100*(P==Y).mean()),'recall N S V F',*['%.1f'%(100*(P[Y==c]==c).mean()) for c in range(4)],'decisions changed %.2f %%'%(100*(D.argmax(1)!=C.argmax(1)).mean()),flush=True)
