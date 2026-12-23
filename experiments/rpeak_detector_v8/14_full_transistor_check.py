"""Every gate at transistor level (no event-driven logic), 20 us maximum step.
Tight tolerances are required: with the loose settings of the mixed-signal runs the solver flips the idle ARM latch
at a slope edge although set/rst never move (19_latch_disturb.py shows the real disturbance is < 70 mV). ~20 min.
Compares fire times and power against the mixed-signal run on the same input."""
import json; from spice_tools import *
P=json.load(open(os.path.join(HERE,'design_params.json'))); s=sizing(P); D={d['rec']:d for d in with_ref([load(r,1) for r in (208,203,113)],1)}
def go(a):
    r,T0,T,co=a; t,v=seg(D[r],T0,T,P['G'],1); o=bench('ft%d_%d'%(r,co),t,v,s,step='1m' if co else '20u',cosim=co,**({} if co else dict(tol='reltol=1e-3 abstol=1e-14 vntol=1e-5 trtol=1',tmo=3600))); m=o['t']>.3
    return r,co,o['fires'],-np.trapezoid(o['idd'][m],o['t'][m])/(o['t'][-1]-.3)*.9*1e12,len(o['t']),o['wall']
J=[(208,302.,1.3,False),(203,301.6,1.3,False),(113,301.4,1.5,False),(208,302.,1.3,True),(203,301.6,1.3,True),(113,301.4,1.5,True)]
R=list(ThreadPoolExecutor(6).map(go,J))
for a,b in zip(R[:3],R[3:]):
    fa,fb=a[2][a[2]>.3],b[2][b[2]>.3]; print('rec',a[0],'all-transistor fires',fa.round(4),'mixed',fb.round(4),'| max diff %.3f ms'%(abs(fa-fb).max()*1e3) if len(fa)==len(fb) else 'COUNT DIFFERS','| power all-transistor %.0f pW, mixed %.0f pW | steps %d wall %.0f'%(a[3],b[3],a[4],a[5]))
