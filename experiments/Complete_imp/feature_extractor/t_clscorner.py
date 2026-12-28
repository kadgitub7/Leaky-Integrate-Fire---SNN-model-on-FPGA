"""why does the classifier answer differently in a corner? the same held feature voltages with one condition changed at a time. usage: t_clscorner.py name process v9 va dV     dV = shift of the common level and all feature pins, V. -> results/trig/clsc_<name>.npz"""
from clsfast import *; from recheck import dec_
if __name__=='__main__':
    nm,co,v9,va,dv=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]); z=np.load(f'{R_}/clscor_ff.npz'); K=[f'cor_{k}_ff:0' for k in '111_1175 113_687 202_94 214_1264 221_624 100_1767'.split()]; i=[z['key'].tolist().index(k) for k in K]; V=z['V'][i].copy(); V[:,:9]+=dv
    I,y,E,ts,X,ys=batch('clsc_'+nm,V,co,v9=v9,va=va); np.savez(f'{R_}/trig/clsc_{nm}.npz',I=I,y=y,E=E,X=X); print(f'{nm:14s} {co} {v9} {va} shift {dv*1e3:.0f} mV | answers',''.join('NSVFQ-'[dec_(q)] for q in y),'| mean currents uA',(I.mean(0)*1e6).round(1),'| energy %.1f nJ'%np.nanmean(E),'| features kept, mV',np.abs((X-(V[:,:8]-V[:,8:9]))*1e3).max(0).round(0),flush=True)
