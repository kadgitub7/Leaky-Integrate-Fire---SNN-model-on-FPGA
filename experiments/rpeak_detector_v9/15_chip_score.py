"""Score every finished chip-level run (results of top9.py), read straight from the saved waveforms. Usage: 15_chip_score.py [newer-than epoch]"""
from top9 import *; import glob
def score_(since=0):
    G={}; F0=lambda o,a,b:int(((o['fires']>a)&(o['fires']<b)).sum())
    for f in sorted(glob.glob(os.path.join(RUN,'t_*_*.pkl'))):
        if os.path.getmtime(f)<since: continue
        tag,r=os.path.basename(f)[:-4].rsplit('_',1); r=int(r); o=pickle.load(open(f,'rb')); T=o['t'][-1]; _,_,ref=ecgseg(r,300.,round(T,1)); t0=1.2 if tag in('t_ref','t_vlo','t_ss','t_ff') else .6
        e=final_err(o,ref,t0); fp=[round(float(x),2) for x in o['fires'] if t0<x<T-.1 and np.abs(ref-x).min()>.15]
        print(tag,r,'beats at',ref[ref>t0].round(2).tolist(),'err',e.round(2).tolist(),'false',fp,'%.1f nW'%(o['pW']/1e3)); G.setdefault(tag,[]).append(e)
    for k,L in G.items(): e=np.concatenate(L); m=np.nanmedian(e); print('==',k,'n %d missed %d lag %.2f | within 1 ms %.0f%% | within 1.5 ms %.0f%%'%(len(e),np.isnan(e).sum(),m,(abs(e-m)<=1).mean()*100,(abs(e-m)<=1.5).mean()*100))
if __name__=='__main__': score_(float(sys.argv[1]) if len(sys.argv)>1 else 0)
