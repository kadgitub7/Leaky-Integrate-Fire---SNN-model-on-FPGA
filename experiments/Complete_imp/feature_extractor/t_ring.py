"""P-wave memory clock and token ring of the extractor alone, at the corner's own supply and bias: is there always exactly one token? usage: t_ring.py corner [temp] [clean|power]  clean = one token at slot 0, everything else settled; power = supply ramps up from zero"""
import os,sys; os.environ.setdefault('TRIG','first'); A=sys.argv[1:]; sys.argv=['x']
from e2e import *
co=A[0]; tc=float(A[1]) if len(A)>1 else 37.; mode=A[2] if len(A)>2 else 'clean'; z=np.load(f'results/corner_{co}.npz'); D=dict(zip(z['n'].tolist(),z['v'].tolist())); v=dict(tt=.879,ss=.83,ff=.974)[co]; I=float(z['I'])
S=open('spice/ecg_system.spice').read(); sub='\n'.join(re.search(r'(?ms)^\.subckt %s .*?^\.ends'%n,S)[0].replace('{sqrt(cf*500)}','@') for n in ('fi','fnor','fnand','fsmt','fsw','fswb','ftsw','frs','fdff'))
dl=re.search(r'(?ms)^\.subckt fdly .*?^\.ends',S)[0]; F=re.search(r'(?ms)^\.subckt fxcore .*?^\.ends',S)[0].split('\n'); keep=[l for l in F if re.match(r'X(b1|b2|c1|c2|c3|c4|c5|r\d|rz\d?|rn\d|ri\d|w\d|cw\d|v\d|x\d) ',l)]; cells=[]
for i,cf in enumerate((2.22,.1)): cells.append(re.sub(r'fdly (.*?) cf=1',rf'fdly{i} \1',dl).replace('{sqrt(cf*500)}',f'{(cf*500)**.5:.4f}'))
keep=[re.sub(r'fdly cf=2\.2\S*','fdly0',re.sub(r'fdly cf=0\.1$','fdly1',l)) for l in keep]; T=.36 if mode=='clean' else .6
s=[1]+[0]*9; ic={}
for k in range(10): a=0 if k==0 else s[k-1]; ic.update({f's{k}':s[k],f'sb{k}':1-s[k],f'xr{k}.a':a,f'xr{k}.b':1-a,f'xr{k}.e':a,f'xr{k}.f':1-s[k],f'qb{k}r':1-s[k],f'q{k}r':s[k]})
ic.update(ck=0,ckb=1,ckr=1,c1q=0,ck2q=0,dz=0); lv={k:v*x for k,x in ic.items()}; lv.update(vdd=v,vb=float(z['vb']),pv=D['xf.pv'],bd=0,**{f'a{k}':D['xf.e0'] for k in range(10)}); lv['xc1.d']=v; lv['xc2.d']=v; lv['xc1.sb']=0 if 0 else D.get('xf.xc1.sb',0); lv['xc2.sb']=D.get('xf.xc2.sb',v)
init='\n'.join(f'.ic v({a})={b:.5g}' for a,b in lv.items()) if mode=='clean' else ''; sup=f'Vdd vdd 0 {v}' if mode=='clean' else f'Vdd vdd 0 pwl(0 0 20m {v})'
d=run(f'ring_{co}_{tc:.0f}_{mode}',f"""* ring
{lib(co)}
{SLOW}
.temp {tc}
{sub}
{chr(10).join(cells)}
{sup}
I0 0 vb {I:.2f}p
{DIO}
Ve e0 0 {D['xf.e0']:.4f}
Vbd bd 0 0
{chr(10).join(keep)}
{init}
.tran .2m {T} 0 .2m uic
.control
set num_threads=1
run
wrdata @OUT@ v(ck) v(ckb) v(dz) {' '.join(f'v(s{k})' for k in range(10))}
quit
.endc
.end
""",timeout=1500); t=d[:,0]; g=d[:,1:]; g=g if g.shape[1]==13 else d[:,1::2]; ck=g[:,0]; r=t[1:][(ck[1:]>v/2)&(ck[:-1]<=v/2)]; S_=g[:,3:]>v/2
print(co,f'{tc:.0f} C {mode}: {len(r)} clocks, period {np.diff(r).mean()*1e3:.2f} ms (spread {np.diff(r).std()*1e3:.2f})'); print('  tokens after every clock:',' '.join(''.join(str(k) for k in range(10) if S_[np.searchsorted(t,x+4e-3),k]) or '-' for x in r[:-1])); hi=np.interp(r+2e-4,t,ck)
