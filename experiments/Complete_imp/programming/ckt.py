"""programming circuit of the two ReRAM arrays, 5 V devices of SKY130 (nfet/pfet_g5v0d10v5) because the arrays see up to 2.8 V while programming.
Pads used by the tester only: PROG, CK, D (shift registers), VREG (supply of the shift registers and of the inverters that read them; 0 V in use, = VPP while programming: a floating select line then drives no powered inverter, only series transistors that PROG=0 turns off), VPP (switch supply), VWL (gate lines), RS (selected row), RU (other rows), CS (selected column). In normal use PROG=0 and VPP=VWL=VDD=1.8 V: all gate lines are on, all bus switches are off, the isolation switches conduct.
  row     isolation switch (native 5 V NFET: conducts at 0.15 to 0.75 V with 1.8 V on its gate; with 0 V on the gate the amplifier side only rises to about its small negative threshold) between the row amplifier's output and the row line, INSIDE its feedback loop (feedback is taken from the row line), bus switches to RS / RU
  column  bus switch to CS (selected) or ground (all others), only on while PROG=1; gate line of the column = VWL if (selected or not PROG)
  clamps  amplifier inputs that reach a row line through a feedback resistor are held at ground while PROG=1
Order when switching on: PROG is raised together with VPP, never after it, otherwise the isolation switches are opened wide by the rising VPP and pass 2.2 V to the amplifiers (t_tile.py).
One shift register for the columns (64 + 5), one for the rows (18 + 65)."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','classifier_v2'))
from cells import m,N,P,NL,NH
NAT='sky130_fd_pr__nfet_05v0_nvt'
PV='sky130_fd_pr__pfet_g5v0d10v5'; WN,WP=.75,1.5
nat=lambda n,d,g,s,k:[m(f'{n}{i}',d,g,s,'0',NAT,10,.9) for i in range(k)]      # separate devices: the PDK wrapper of this device ignores mult
LG=float(os.environ.get('LG','2'))      # gate length of the drivers, um: with 0.5 um the idle circuit would take 4.1 nW (fast corner 48 nW), with 2 um 0.10 (0.43) nW (t_idle.py)
inv=lambda n,a,q,wn=WN,wp=WP,v='vpp',l=None:[m('P'+n,q,a,v,v,PV,wp,l or LG),m('N'+n,q,a,'0','0',NH,wn,l or LG)]
nand=lambda n,a,b,q:[m('P1'+n,q,a,'vpp','vpp',PV,WP,LG),m('P2'+n,q,b,'vpp','vpp',PV,WP,LG),m('N1'+n,q,a,'x'+n,'0',NH,WP,LG),m('N2'+n,'x'+n,b,'0','0',NH,WP,LG)]
tg=lambda n,a,b,g,gb,wn,wp:[m('N'+n,a,g,b,'0',NH,wn,.5),m('P'+n,a,gb,b,'vpp',PV,wp,.5)]
def dff():      # static master-slave flip-flop, rising edge; own supply pad, unpowered in normal use
    L=inv('c','ck','cb',l=.5)+inv('d','cb','ci',l=.5)+tg('T1','d','a','cb','ci',WN,WN)+inv('1','a','b',l=.5)+inv('2','b','a2',.75,.75,l=.5)+tg('T2','a2','a','ci','cb',WN,WN)+tg('T3','b','e','ci','cb',WN,WN)+inv('3','e','q',l=.5)+inv('4','q','e2',.75,.75,l=.5)+tg('T4','e2','e','cb','ci',WN,WN); return '\n'.join(['.subckt pdff d ck q vpp']+L+['.ends pdff'])
def rowsw(w_iso=40):      # drv: output of the row amplifier; row: line of the array
    L=nand('a','sel','prog','sb')+inv('a','sb','s')+nand('b','selb','prog','ub')+inv('b','ub','u')+inv('c','sel','selb',v='vreg')+inv('d','prog','pb',WN*2,WP*2)+tg('S','rs','row','s','sb',20,40)+tg('U','ru','row','u','ub',10,20)+[*nat('I','drv','pb','row',w_iso//10)]; return '\n'.join([f'.subckt rowsw drv row sel prog rs ru vpp vreg']+L+['.ends rowsw'])
def colsw():
    L=nand('a','sel','prog','sb')+inv('a','sb','s')+nand('b','selb','prog','ub')+inv('b','ub','u')+inv('c','sel','selb',v='vreg')+tg('S','cs','col','s','sb',20,40)+[m('G','col','u','0','0',NH,10,.5)]+inv('W','u','wl',1.5,3,'vwl'); return '\n'.join(['.subckt colsw col wl sel prog cs vpp vwl vreg']+L+['.ends colsw'])
def clamp(): return '\n'.join(['.subckt pclamp n prog',m('C','n','prog','0','0',NH,2,.5),'.ends pclamp'])
def subckts(w_iso=40): return '\n'.join([dff(),rowsw(w_iso),colsw(),clamp()])
def INC(c):      # what sp.lib(c) lacks: 5 V PFET and the native NFET (its PDK file points to a missing ESD file: t_ref.lib2 uses a copy without that line)
    import t_ref; D='C:/src/skywater-pdk-libs-sky130_fd_pr/cells/pfet_g5v0d10v5/'; g=lambda f:'\n'.join(x for x in open(f).read().split('\n') if not x.lower().startswith('.include'))
    return t_ref.lib2(c).replace(t_ref.lib(c),'')+'\n'+'\n'.join(g(f'{D}{PV}__{x}.corner.spice') for x in (c,'mismatch'))
def count():      # transistors of the whole circuit
    import re; n=lambda s:len(re.findall(r'(?m)^X',s)); return (64+5+18+65)*n(dff())+(18+65)*n(rowsw())+(64+5)*n(colsw())+(9+64+5+4)*1
if __name__=='__main__': print(count(),'transistors')
