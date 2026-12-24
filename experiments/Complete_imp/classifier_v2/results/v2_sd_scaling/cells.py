"""Transistor cells of the classifier. Sizes in um. Every instance is SKY130."""
N,P,NL,NH=('sky130_fd_pr__nfet_01v8','sky130_fd_pr__pfet_01v8','sky130_fd_pr__nfet_01v8_lvt','sky130_fd_pr__nfet_g5v0d10v5')
def m(n,d,g,s,b,t,w,l,mult=1): return f'X{n} {d} {g} {s} {b} {t} w={w}u l={l}u'+(f' mult={mult}' if mult>1 else '')
def r(n,a,b,ohm):  # xhigh poly, 0.69 um wide: 2 kohm/sq plus about 0.4k ends
    return f'X{n} {a} {b} 0 sky130_fd_pr__res_xhigh_po_0p69 l={(ohm-403)*.69/2000:.3f}'
def rq(n,a,b,ohm): return '\n'.join([r(n+'a',a,n+'x',ohm),r(n+'b',n+'x',b,ohm),r(n+'c',a,n+'y',ohm),r(n+'d',n+'y',b,ohm)])   # same value from four units (2 series x 2 parallel): half the mismatch
def c(n,a,b,fF): s=(fF/2)**.5; return f'X{n} {a} {b} sky130_fd_pr__cap_mim_m3_1 w={s:.2f} l={s:.2f}'
def ota(inp,out,wp=32,lp=1,wn=2,ln=8,wt=4,mult=1): # PFET-input pair; output rises with node 'inp', falls with 'inn'
    return [m('Tl','tl','pb','vdd','vdd',P,wt,1),m('A',"d1",'inp','tl','vdd',P,wp,lp,mult),m('B','g','inn','tl','vdd',P,wp,lp,mult),m('LA','d1','d1','0','0',N,wn,ln),m('LB','g','d1','0','0',N,wn,ln)]
def driver(name='rowdrv',wmp=40,wmn=8,l=.5,cc=300,rz=3000,wt=8,ln=.5):
    """class-AB buffer amplifier: inp = feedback node (inverting overall), inn = reference; out sources and sinks"""
    return '\n'.join([f'.subckt {name} inp inn out pb vdd']+ota('inp','g',wp=50,wn=wt/2,wt=wt,mult=2)+[m('P','out','g','vdd','vdd',P,wmp,l),m('N','out','g','0','0',N,wmn,ln),r('Z','g','z',rz),c('C','z','out',cc),f'.ends {name}'])
def neuron(name='neuron',wmp=10,rf=40000,cc=100,rz=4000,wt=4):
    """column virtual ground + ReLU: the output device can only source current, so out = vcm + Rf*Icol for Icol>0 and rests at vcm otherwise"""
    return '\n'.join([f'.subckt {name} col vcm out pb vdd']+[x.replace(' inp ',' col ').replace(' inn ',' vcm ') for x in ota('inp','g',wn=wt/2,wt=wt)]+[m('P','out','g','vdd','vdd',P,wmp,.5),r('F','out','col',rf),r('Z','g','z',rz),c('C','z','out',cc),f'.ends {name}'])
