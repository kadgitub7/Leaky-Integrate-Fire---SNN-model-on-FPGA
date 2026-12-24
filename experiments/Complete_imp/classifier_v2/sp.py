"""ngspice helpers: SKY130 library file per corner, runner, data reader."""
import os,re,subprocess,numpy as np,shutil,functools
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); PDK='C:/src/skywater-pdk-libs-sky130_fd_pr'; NG='C:/Spice64/bin/ngspice_con.exe'
RUN=os.environ.get('NGRUN') or os.path.join(os.environ.get('TEMP','.'),'clf2').replace('\\','/'); os.makedirs(RUN,exist_ok=True)
RC={'tt':'res_typical__cap_typical','ss':'res_high__cap_high','ff':'res_low__cap_low','sf':'res_typical__cap_typical','fs':'res_typical__cap_typical'}
def lib(c='tt'):
    d=[f'.include "{PDK}/cells/{m}/sky130_fd_pr__{m}__{c}.corner.spice"\n.include "{PDK}/cells/{m}/sky130_fd_pr__{m}__mismatch.corner.spice"' for m in ('nfet_01v8','pfet_01v8','pfet_01v8_hvt','pfet_01v8_lvt','nfet_01v8_lvt','nfet_g5v0d10v5')]
    vm={'ss':1,'ff':-1}.get(c,0)
    return '\n'.join([f'.include "{PDK}/models/parameters/lod.spice"','.param mc_mm_switch=0 sky130_fd_pr__res_high_po__slope_spectre=0 sky130_fd_pr__res_high_po__con_slope_spectre=0']+d+[f'.include "{PDK}/models/r+c/{RC[c]}.spice"',f'.include "{PDK}/models/r+c/{RC[c]}__lin.spice"',f'.param sky130_fd_pr__res_high_po__var_mult={vm}',f'.include "{PDK}/cells/res_xhigh_po/sky130_fd_pr__res_xhigh_po_0p69.model.spice"',f'.include "{PDK}/cells/res_xhigh_po/sky130_fd_pr__res_xhigh_po__base.model.spice"',f'.include "{PDK}/cells/cap_mim_m3/sky130_fd_pr__cap_mim_m3_1.model.spice"'])

def slim_lib(c):   # everything of lib(c) except the transistor wrappers: their corner parameters stay, their models come from slim()
    o=[]
    for ln in lib(c).split('\n'):
        k=re.match(r'\.include "(.*/cells/([np]fet\w+)/.*__%s\.corner\.spice)"'%c,ln)
        o.append(ln if not k else '\n'.join(x for x in open(k[1]).read().split('\n') if not x.lower().startswith('.include')))
    return '\n'.join(o)
@functools.lru_cache(None)
def bins(dev,c):
    t=open(f'{PDK}/cells/{dev[14:]}/{dev}__{c}.pm3.spice').read(); o=[]
    for b in re.split(r'(?m)^(?=\.model)',t)[1:]:
        b=re.split(r'(?mi)^\.ends',b)[0]; q=[float(re.search(k+r'\s*=\s*([\d.eE+-]+)',b)[1]) for k in ('lmin','lmax','wmin','wmax')]; o.append((q,b))
    return o
def slim(net,c,area=True):
    """The PDK wrapper copies its whole bin table for every transistor (about 2700 here) and ignores mult= electrically. Same equations and bins, one shared model per size, mult as real parallel devices, plus 0.29 um long source/drain junctions."""
    mods={}; devs=set()
    def f(k):
        devs.add(k[3])
        n,nodes,dev,w,l,mu=k[1],k[2],k[3],float(k[4]),float(k[5]),k[7] or '1'; nm=f'{dev[14:]}_{w:g}_{l:g}'.replace('.','p')
        if nm not in mods:
            b=[b for q,b in bins(dev,c) if q[0]<=l*1e-6*(1+1e-9)<q[1] and q[2]<=w*1e-6*(1+1e-9)<q[3]]; assert b,(dev,w,l); b=re.sub(r'(?m)^\s*\*.*\n','',b[0]); b=re.sub(r'\{[^}]*\}',lambda e:re.sub(r'\b(l|w|mult)\b',lambda v:{'l':f'{l:g}',"w":f'{w:g}','mult':'1'}[v[1]],e[0]),b)
            b=re.sub(r'\b([lw])(min|max)\s*=\s*[\d.eE+-]+',lambda e:f'{e[1]}{e[2]} = '+('1e-9' if e[2]=='min' else '1'),b); mods[nm]=re.sub(r'^\.model\s+\S+',f'.model {nm}',b)
        ar=f' ad={w*.29:.4g}p as={w*.29:.4g}p pd={2*(w+.29):.4g}u ps={2*(w+.29):.4g}u' if area else ''
        return f'M{n} {nodes} {nm} l={l:g}u w={w:g}u m={mu}{ar}'
    net=re.sub(r'(?m)^X(\S+) (\S+ \S+ \S+ \S+) (sky130_fd_pr__(?!nfet_05v0_nvt)[np]fet\w+) w=([\d.]+)u l=([\d.]+)u( mult=(\d+))?',f,net); hd=[x for d in sorted(devs) for x in open(f'{PDK}/cells/{d[14:]}/{d}__{c}.pm3.spice').read().split('.subckt')[0].split('\n') if x.startswith('.param')]
    return net+'\n','\n'.join(hd+list(mods.values()))
OPT='.option gmin=1e-14 reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 itl4=100 method=gear klu'
def run(name,net,data=True,timeout=600,area=True,full=False):
    c=next((c for c in RC if lib(c) in net),None)
    if c and not full: net,mo=slim(net,c,area); net=net.replace(lib(c),slim_lib(c)+'\n'+mo)
    f=f'{RUN}/{name}'; o=f+'.txt'
    if os.path.exists(o): os.remove(o)
    open(f+'.spice','w').write(net.replace('@OUT@',o) if 'num_threads' in net else net.replace('@OUT@',o).replace('.control\n','.control\nset num_threads=1\n',1)); r=subprocess.run([NG,'-b',f+'.spice'],capture_output=True,text=True,timeout=timeout,cwd=RUN)
    if not data: return r.stdout
    if not os.path.exists(o): raise RuntimeError(name+': '+(r.stdout[-600:]+r.stderr[-900:]))
    return np.loadtxt(o,ndmin=2)
