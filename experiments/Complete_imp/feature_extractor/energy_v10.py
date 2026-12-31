"""energy per DS2 beat of the FINAL design (netlist of 29 December, weights_v2). E_beat = P0*RR + E_cls.
E_cls: line in the sum of the five class currents of the refitted model, fitted on the DS1 transistor beats of the new weights (smp_DS1w), checked on the DS2 transistor sample (smp_DS2w).
P0: power from 1.8 V before the answer, classifier asleep, mean of the complete runs results/rec/mono_*_tt_v10.npz (printed by anamono.py; given here in nW). usage: energy_v10.py P0 [P0 ...]"""
import os,sys,numpy as np; os.environ['WTS']='weights_v2'; os.environ.setdefault('TRIG','first')
from recheck import final
P0=np.array([float(x) for x in sys.argv[1:]]); p0=P0.mean(); z=np.load('results/all_DS2.npz'); a=np.load('results/all_DS2_weights_v2.npz'); assert (z['fire']==a['fire']).all()
def data(S,al):
    I=np.load(f'results/{al}.npz')['I']; o=final(S); k=~np.isnan(o['E']); return I[o['id'][k]].sum(1),o['E'][k],np.load(f'results/smp_{S}.npz')['w'][o['pos'][k]]
def E1():
    if os.path.exists('results/all_DS1_weights_v2.npz'): return data('DS1w','all_DS1_weights_v2')
s,E,_=E1(); c=np.polyfit(s,E,1); s2,E2,w2=data('DS2w','all_DS2_weights_v2')
print(f'fit on {len(E)} DS1 beats: {c[1]:.3f} + {c[0]:.5f}*sum(I); rest {np.std(E-np.polyval(c,s)):.3f} nJ | check on {len(E2)} DS2 beats: measured {np.average(E2,weights=w2):.2f} (weighted), line {np.average(np.polyval(c,s2),weights=w2):.2f}, rms error {np.sqrt(np.mean((E2-np.polyval(c,s2))**2)):.2f} nJ, largest measured {E2.max():.2f}')
Ec=np.polyval(c,a['I'].sum(1)); rr=z['rr']; B=p0*rr+Ec; print(f'P0 {P0} mean {p0:.2f} nW | RR mean {rr.mean():.4f} s | classification all beats {Ec.mean():.2f} nJ, largest {Ec.max():.2f}')
print(f'per beat: mean {B.mean():.2f} median {np.median(B):.2f} 1-99 % {np.percentile(B,1):.1f} to {np.percentile(B,99):.1f} largest {B.max():.1f} nJ | above 20 nJ {100*(B>20).mean():.1f} %, above 30 nJ {100*(B>30).mean():.2f} % | idle part {p0*rr.mean():.2f} nJ | {B.sum()/1e3:.0f} uJ in {rr.sum()/3600:.2f} h = {B.sum()/rr.sum():.2f} nW')
np.savez('results/energy_v10.npz',E=B,Ec=Ec)
