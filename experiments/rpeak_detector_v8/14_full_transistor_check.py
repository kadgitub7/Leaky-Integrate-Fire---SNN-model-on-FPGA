"""Every gate at transistor level (no event-driven logic), 20 us maximum step so the latches are resolved physically.
Compares fire times and power against the mixed-signal run on the same input."""
import json; from spice_tools import *
P=json.load(open(os.path.join(HERE,'design_params.json'))); s=sizing(P); D={d['rec']:d for d in with_ref([load(r,1) for r in (208,203,113)],1)}
def go(a):
    r,T0,T,co=a; t,v=seg(D[r],T0,T,P['G'],1); o=bench('ft%d_%d'%(r,co),t,v,s,step='1m' if co else '20u',cosim=co); m=o['t']>.3
    return r,co,o['fires'],-np.trapezoid(o['idd'][m],o['t'][m])/(o['t'][-1]-.3)*.9*1e12,len(o['t']),o['wall']
J=[(208,301.4,1.6,False),(203,301.,1.6,False),(113,301.,1.8,False),(208,301.4,1.6,True),(203,301.,1.6,True),(113,301.,1.8,True)]
R=list(ThreadPoolExecutor(6).map(go,J))
for a,b in zip(R[:3],R[3:]):
    fa,fb=a[2][a[2]>.3],b[2][b[2]>.3]; print('rec',a[0],'all-transistor fires',fa.round(4),'mixed',fb.round(4),'| max diff %.3f ms'%(abs(fa-fb).max()*1e3) if len(fa)==len(fb) else 'COUNT DIFFERS','| power all-transistor %.0f pW, mixed %.0f pW | steps %d wall %.0f'%(a[3],b[3],a[4],a[5]))
