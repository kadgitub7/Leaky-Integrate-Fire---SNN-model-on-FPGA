"""mismatch and corner together: front end with the threshold errors of chips 1 to 4 in the slow and fast corner against the same corner without errors, and against the same chips in the typical corner. One normal beat (221). -> results/mmcor.txt"""
import numpy as np,os
N=['F1','F4','F2','F5','F6','F3','F7','F8']; g=lambda z:np.array([z[f'v(f{i})'][0]-z['v(vcm)'][0] for i in range(8)])*1e3
for co in ('tt','ss','ff'):
    b=np.load(f'results/cor_221_542_{co}_v10.npz'); D=[]; print(f"{co} without errors: FIRE {b['fires'][0]:.4f}, go {(b['go'][0]-b['fires'][0])*1e3:.2f} ms, {sum(b['pw']):.2f} nW")
    for s in range(1,7):
        f=f'results/cor_221_542_{co}_v10_mm{s}.npz'
        if not os.path.exists(f): continue
        z=np.load(f); d=g(z)-g(b); D.append(d); print(f"   chip {s}: FIRE pulses {len(z['fires'])}, change {(z['fires'][0]-b['fires'][0])*1e3:+.2f} ms, go {(z['go'][0]-z['fires'][0])*1e3:.2f} ms, {sum(z['pw']):.2f} nW |",' '.join(f'{n} {x:+.1f}' for n,x in zip(N,d)))
    D=np.array(D); print(f'   rms change over {len(D)} chips, mV:',' '.join(f'{n} {x:.1f}' for n,x in zip(N,np.sqrt((D**2).mean(0)))),'| the same for chips 1 to 4:',' '.join(f'{x:.1f}' for x in np.sqrt((D[:4]**2).mean(0))))
