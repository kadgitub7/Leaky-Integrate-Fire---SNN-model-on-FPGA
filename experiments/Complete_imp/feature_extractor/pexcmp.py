"""front end as drawn (TAG=_pex12, tt: _pex) against the same window without wiring: FIRE, go, features, power -> results/pexcor.txt"""
import numpy as np,os; N=['F1','F4','F2','F5','F6','F3','F7','F8']
for co,k in (('tt','221_542'),('tt','213_1429'),('ss','221_542'),('ss','213_1429'),('ff','213_1429')):
    f=f'results/cor_{k}_{co}_v10_pex{"" if co=="tt" else "12"}.npz'
    if not os.path.exists(f): print(co,k,'missing'); continue
    a,b=np.load(f),np.load(f'results/cor_{k}_{co}_v10.npz'); g=lambda z:np.array([z[f'v(f{i})'][0]-z['v(vcm)'][0] for i in range(8)])*1e3; d=g(a)-g(b); print(f"{co} {k}: FIRE {(a['fires'][0]-b['fires'][0])*1e3:+.2f} ms ({b['fires'][0]:.4f} -> {a['fires'][0]:.4f}, label {a['r'].round(4)}), number of FIRE {len(b['fires'])}/{len(a['fires'])}, go after FIRE {(b['go'][0]-b['fires'][0])*1e3:.2f} -> {(a['go'][0]-a['fires'][0])*1e3:.2f} ms, power {sum(b['pw']):.2f} -> {sum(a['pw']):.2f} nW |",' '.join(f'{n} {x:+.1f}' for n,x in zip(N,d)),f'| rms {np.sqrt((d**2).mean()):.1f} mV')
