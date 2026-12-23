"""ngspice helpers: SKY130 library file per corner, runner, data reader."""
import os,subprocess,numpy as np,shutil
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); PDK='C:/src/skywater-pdk-libs-sky130_fd_pr'; NG='C:/Spice64/bin/ngspice_con.exe'
RUN=os.environ.get('NGRUN') or os.path.join(os.environ.get('TEMP','.'),'clf2').replace('\\','/'); os.makedirs(RUN,exist_ok=True)
RC={'tt':'res_typical__cap_typical','ss':'res_high__cap_high','ff':'res_low__cap_low','sf':'res_typical__cap_typical','fs':'res_typical__cap_typical'}
def lib(c='tt'):
    d=[f'.include "{PDK}/cells/{m}/sky130_fd_pr__{m}__{c}.corner.spice"\n.include "{PDK}/cells/{m}/sky130_fd_pr__{m}__mismatch.corner.spice"' for m in ('nfet_01v8','pfet_01v8','nfet_01v8_lvt','nfet_g5v0d10v5')]
    vm={'ss':1,'ff':-1}.get(c,0)
    return '\n'.join([f'.include "{PDK}/models/parameters/lod.spice"','.param mc_mm_switch=0 sky130_fd_pr__res_high_po__slope_spectre=0 sky130_fd_pr__res_high_po__con_slope_spectre=0']+d+[f'.include "{PDK}/models/r+c/{RC[c]}.spice"',f'.include "{PDK}/models/r+c/{RC[c]}__lin.spice"',f'.param sky130_fd_pr__res_high_po__var_mult={vm}',f'.include "{PDK}/cells/res_xhigh_po/sky130_fd_pr__res_xhigh_po_0p69.model.spice"',f'.include "{PDK}/cells/res_xhigh_po/sky130_fd_pr__res_xhigh_po__base.model.spice"',f'.include "{PDK}/cells/cap_mim_m3/sky130_fd_pr__cap_mim_m3_1.model.spice"'])
OPT='.option gmin=1e-14 reltol=1e-3 abstol=1e-12 vntol=1e-6 itl1=500 itl4=100 method=gear klu'
def run(name,net,data=True,timeout=600):
    f=f'{RUN}/{name}'; o=f+'.txt'
    if os.path.exists(o): os.remove(o)
    open(f+'.spice','w').write(net.replace('@OUT@',o)); r=subprocess.run([NG,'-b',f+'.spice'],capture_output=True,text=True,timeout=timeout,cwd=RUN)
    if not data: return r.stdout
    if not os.path.exists(o): raise RuntimeError(name+': '+(r.stdout[-600:]+r.stderr[-900:]))
    return np.loadtxt(o,ndmin=2)
