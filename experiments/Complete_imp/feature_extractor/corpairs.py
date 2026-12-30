"""gain, shift and scatter of the front end in each corner from the corner.py windows with the final blocks (circuit minus model at the same FIRE). usage: corpairs.py tt_v10 ss_v10 ff_v10  -> results/trig/cormodel_<co>.txt"""
import os,sys; os.environ['TRIG']='first'; A=sys.argv[1:]; from cormodel import *
for co in A:
    S,W,D,G=pairs(co); ok=abs(D)<.03; o=[f'{co} beats {len(S)} | FIRE minus model, ms: median {np.median(D)*1e3:.2f}, 10-90 % {np.percentile(D*1e3,10):.2f} to {np.percentile(D*1e3,90):.2f}, more than 30 ms: {[G[i] for i in np.flatnonzero(~ok)]}']; S,W=S[ok],W[ok]
    g_=np.array([np.polyfit(W[:,j],S[:,j],1) for j in range(8)]); e=S-(W*g_[:,0]+g_[:,1])
    o+=[f'   {NMS[j]}: gain {g_[j,0]:.3f} shift {g_[j,1]*1e3:+.1f} mV, scatter {e[:,j].std()*1e3:.1f} mV, circuit - model mean {(S-W)[:,j].mean()*1e3:+.1f} rms {np.sqrt(((S-W)[:,j]**2).mean())*1e3:.1f}' for j in range(8)]
    o+=['   FIRE minus model per beat, ms: '+' '.join(f'{q} {x*1e3:.1f}' for q,x in zip(G,D))]; open(f'{R_}/trig/cormodel_{co}.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o),flush=True)
