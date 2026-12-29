"""output shift of the transistor neuron for a small input offset, against the total conductance on its column: tells the noise gain (1+RF*G or RF*G-1). DC. usage: t_neuoff.py"""
import sys; sys.argv=['x']
from fx import *; import chip,sp
def blk(q): s=chip.subckts(); return '\n'.join('.subckt '+x.split('.ends')[0]+'.ends' for x in s.split('.subckt ') if x.split()and x.split()[0] in q)
G=[50e-6,100e-6,175e-6]; body=''
for i,g in enumerate(G):
    for k,o in enumerate((0,2e-3)):
        t=f'{i}{k}'; body+=f'Vo{t} vr{t} vcm {o}\nX{t} col{t} vr{t} h{t} pb vdd neuron\nRg{t} col{t} vcm {1/g:.2f}\nIs{t} col{t} 0 5u\n'      # 5 uA out of the column: output about 200 mV up; the offset sits at the amplifier's own reference input, as a mismatch of its pair does
n=f"* neuron offset\n{sp.lib('tt')}\n{sp.OPT}\n.temp 37\n{blk(('neuron','biasgen'))}\nVdd vdd 0 1.795\nVcm vcm 0 .2907\nXb pb nb vdd biasgen\n{body}.nodeset v(pb)=1.1 v(nb)=.6\n.control\nop\nwrdata @OUT@ {' '.join(f'v(h{i}{k})' for i in range(3) for k in (0,1))}\nquit\n.endc\n.end\n"
d=sp.run('neuoff',n)[0,1::2]
for i,g in enumerate(G): print(f'G {g*1e6:.0f} uS: output {d[2*i]*1e3:.1f} mV, shift for 2 mV offset {(d[2*i+1]-d[2*i])*1e3:+.2f} mV | 1+RF*G = {1+4e4*g:.1f} -> {2*(1+4e4*g):.1f} mV, RF*G-1 = {4e4*g-1:.1f} -> {2*(4e4*g-1):.1f} mV')
