"""two-transistor reference: native device (gate at ground) feeding a stack of diode-connected HV devices; output over corners and temperature"""
from sp import *; import sys; from concurrent.futures import ThreadPoolExecutor
NV,NH,PL,P='sky130_fd_pr__nfet_05v0_nvt','sky130_fd_pr__nfet_g5v0d10v5','sky130_fd_pr__pfet_01v8_lvt','sky130_fd_pr__pfet_01v8'
def lib2(c):   # native device: its PDK file includes a missing ESD file, so use a copy without that line
    d=f'{PDK}/cells/nfet_05v0_nvt/{NV}'; f=RUN+'/nvt.spice'
    if not os.path.exists(f): open(f,'w').write('\n'.join(x for x in open(d+'.pm3.spice').read().split('\n') if not re.match(r'\s*\.?include',x)))
    return lib(c)+f'\n.param {NV}__dlc_rotweak=0\n'+'\n'.join(x for k in ('mismatch',c) for x in open(f'{d}__{k}.corner.spice').read().split('\n') if not x.lower().startswith('.include'))+f'\n.include "{f}"'
SZ=[(1,20),(1,4),(5,4),(20,4)]
def one(a):
    c,t=a; net=f'* r\n{lib2(c)}\n.option gmin=1e-16 reltol=1e-4 abstol=1e-16 itl1=500\n.temp {t}\nVdd vdd 0 1.8\nVs s 0 1.8\n'
    for i,(w,l) in enumerate(SZ): net+=f'V{i} s d{i} 0\nX{i}a d{i} 0 r{i} 0 {NV} w=1u l=8u\nX{i}b r{i} r{i} 0 0 {NH} w={w}u l={l}u\n'
    d=run(f'ref{c}{t}',net+'.control\ndc Vs 1.6 2.0 .2\nwrdata @OUT@ '+' '.join(f'v(r{i}) i(v{i})' for i in range(len(SZ)))+'\nquit\n.endc\n.end\n',full=True)
    return f'{c} {t}: '+' | '.join(f'{d[1,4*i+1]*1e3:.1f} mV (line {1e3*(d[2,4*i+1]-d[0,4*i+1])/.4:.2f} mV/V) {d[1,4*i+3]*1e9:.3f} nA' for i in range(len(SZ)))
if __name__=='__main__':
    for x in ThreadPoolExecutor(2).map(one,[('tt',0),('tt',27),('tt',50),('ss',27),('ff',27),('sf',27),('fs',27)]): print(x,flush=True)
