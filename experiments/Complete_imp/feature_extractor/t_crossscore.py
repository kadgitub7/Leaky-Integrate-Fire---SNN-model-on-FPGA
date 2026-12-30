"""all beats with the front end of a mixed corner: gain, shift and scatter per feature from the 11 beats of corpairs.py <co>_v10, classifier model of the typical corner, triggers of the typical detector, frozen weights. Robustness estimate only. CO=ss|ff: classifier model of that corner. usage: t_crossscore.py co ... (also names like ff_v10_t45)"""
import os,sys,re; ar=sys.argv[1:]; os.environ.pop('TRIG',None); sys.argv=['x']; os.environ['WTS']='weights_v2'
from cornercls import *; from clsmodel import *; from exp3 import missed
p=par(); n=load()[0]
for nm,rec in (('DS1',g.DS1),('DS2',g.DS2)):
    X,y,_=feat(rec); m=missed(rec); H0=(X+KS*CK-KO)/(1+KS); H0=H0[y>=0]; Y=np.r_[y[y>=0],m]; T=np.array(re.findall(r'(?m)^   F\d: gain ([\d.]+) shift ([+-][\d.]+) mV, scatter ([\d.]+)',open('results/trig/cormodel_tt_v10.txt').read()),float)
    def sc(t,H): P=np.r_[np.concatenate([cur2(n,x,p) for x in np.array_split(H,40)]).argmax(1),np.full(len(m),9)]; f=lambda c:(100*(P[Y==c]==c).mean(),100*(Y[P==c]==c).mean()); print(f'{nm} {t}: accuracy {100*(P==Y).mean():.2f} | recall N S V F',*['%.1f'%f(c)[0] for c in range(4)],'| precision S V F',*['%.1f'%f(c)[1] for c in (1,2,3)],flush=True)
    sc('typical',H0)
    for co in ar:
        L=np.array(re.findall(r'(?m)^   F\d: gain ([\d.]+) shift ([+-][\d.]+) mV, scatter ([\d.]+)',open(f'results/trig/cormodel_{co if '_v10' in co else co+'_v10'}.txt').read()),float); assert L.shape==(8,3)
        H=H0*L[:,0]+L[:,1]*1e-3; sc(co+' gain and shift',H); sc(co+' gain, shift and scatter',H+np.random.default_rng(0).normal(size=H.shape)*L[:,2]*1e-3)
