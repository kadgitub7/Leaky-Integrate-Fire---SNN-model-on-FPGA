"""supply rails inside the drawn classifier (cls11): every group gets its own switched supply node behind the resistance of its taps (metal 2, 0.32 um) and of the rail up to it (metal 3 and 4, 5 um, both sides of the channel, joined above and below), from the drawing. Same DS1 beats as t_rsup.py. The ground side is not split: inside a cell all sources share one ground, a drop there is common to pair and mirror.
usage: WTS=weights_v2 t_rails.py factor ...   (1 = as drawn, 3 = three times as much)"""
import sys,json,re; A=sys.argv[1:]; sys.argv=['x']; import clsfast as F; from clsfast import *
q=json.load(open('../layout/cls11_nets.json')); sq=.125/.32; T={}
for k,x,y in q['m2']['vdd']: T.setdefault(k,[]).append((x+(y-x)/3)*sq+3)      # tap, and a third of the row track: the current leaves along the way
Y={k:-(v[1]+v[3])/2 for k,v in q['place'].items()}; H_=max(Y.values()); rho=.047/2/5      # ohm per um of one double rail
RG={k:1/sum(1/a for a in v)+rho*Y[k]*(1-Y[k]/(2*H_+300)) for k,v in T.items()}; print('ohm per group',{k:round(v,1) for k,v in RG.items()})
grp=lambda i:f'neu{int(i[1:])//16}' if re.fullmatch(r'u\d+',i) else f'cond{i[1:]}' if re.fullmatch(r'[bnph][0-7]',i) else 'bias8' if i in('p8','n8') or re.fullmatch(r'b[1-4][a-d]',i) else 'out' if re.fullmatch(r's\d|wta|l\d',i) else 'pwr' if i in('vcm','bias') else None
z=np.load('results/smp_DS1w.npz'); fs=sorted(__import__('glob').glob('results/cls_DS1w_*.npz')); O={k:np.concatenate([np.load(f)[k] for f in fs]) for k in('I','dec','E','ts','id')}; s=np.sort(O['I'],1); mg=s[:,-1]-s[:,-2]; o=np.argsort(mg); ix=np.r_[o[1:4],o[[24,32,40]]]; V_=[z['V'][int(np.flatnonzero(z['id']==O['id'][i])[0])] for i in ix]; net0=F.net
for f in A:
    def net(*a,**k):
        n=net0(*a,**k); used={}
        def r(m):
            g_=grp(m[1].lower()); used[g_]=used.get(g_,0)+1; return m[0] if g_ is None else re.sub(r' vdd( \w+)$',rf' vdd_{g_}\1',m[0])
        n=re.sub(r'(?m)^X(\w+) .* vdd (?:neuron|sink|rect|buf8|buf16|rowdrv|vcmbuf|biasgen|wta)$',r,n); print('cells per group',used,flush=True); assert None not in used and len(used)>=13; return n.replace('\nXseq go',''.join(f'\nRg_{g_} vdd vdd_{g_} {RG[g_]*float(f):.2f}' for g_ in used)+'\nXseq go',1)
    F.net=net; I,y,E,ts,X,ys=F.batch(f'rails_{f}',V_); d=np.array([int(np.argmax(a)) if (a>.9).sum()==1 else -1 for a in y]); np.savez(f'{R_}/rails_{f}.npz',I=I,E=E,ts=ts,dec=d,ix=ix)
    print(f'{f} x: same class {int((d==O["dec"][ix]).sum())} of {len(ix)} | largest current change {abs(I-O["I"][ix]).max()*1e6:.2f} uA, of the margin {max(abs(np.diff(np.sort(a)[-2:])[0]-np.diff(np.sort(b)[-2:])[0]) for a,b in zip(I,O["I"][ix]))*1e6:.2f} uA (margins {np.round(mg[ix]*1e6,2)}) | energy {E.mean():.2f} against {O["E"][ix].mean():.2f} nJ | answer {ts.max():.3f} us',flush=True)
