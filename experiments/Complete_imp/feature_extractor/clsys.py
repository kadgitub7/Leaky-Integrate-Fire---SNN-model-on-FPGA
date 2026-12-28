"""classifier_v2 with its input stage adapted to the switched-capacitor features (the crossbars, neurons, WTA and sequencer are untouched):
 - every feature is a floating capacitor plate, so each input pair is small and has a dummy PFET that gives back the charge the pair takes when the chip wakes up (its source falls with enb while the pair's source rises)
 - all centres are measured from the shared level vcm; a centre below vcm is made with a resistor to the +0.15 V bias row
 - ranges, centres and signs come from results/iface.npz (written by the retraining)"""
import warnings; warnings.filterwarnings('ignore')
from fx import *; import t_full as tf, chip; from cells import driver,r,rq
from cells import P as PF,N,c as c_,m as c_m
VRH,VRD,WSV=[float(os.environ.get(q,d)) for q,d in (('VRH','4.7'),('VRD','60'),('WSV','1'))]; VRB=os.environ.get('VRB','0')=='1'      # reference hold capacitor pF (0 = none, the version before 28 December), its dummy PFET, its switch, and a buffer of the same kind as the features'
DC=3.1e-3*np.array([1,0,1,1,1,1,1,1])*(VRH>0)      # the features sit this much higher against the new reference at the decision: the centres (resistors) follow, so weights and model stay as trained. F4 has no centre resistor
VC=.3020; MY=os.path.dirname(os.path.abspath(__file__))
def iface(): z=np.load(f'{MY}/results/iface.npz'); return z['c'],z['h']      # centre and half range, V, classifier order F1 F4 F2 F5 F6 F3 F7 F8
WPI=(16,8,8,16,16,8,8,16)   # input pair width per channel: wide where the range is small or the capacitor large
def bufdef(wp): d=driver('buf',wmp=12,wmn=2.5,cc=200,wt=6,rz=5000); n=d.replace('.subckt buf',f'.subckt buf{wp:g}').replace('.ends buf',f'.ends buf{wp:g}').replace('w=50u l=1u mult=2',f'w={wp:g}u l=1u'); assert n!=d; return d,n
def vcmdef(k): d=chip.vcmbuf(); n=d.replace('w=50u l=1u mult=4',f'w={k:g}u l=1u'); assert n!=d; return d,n
def channel(i,c,h,wd):
    G=.15/h; L=[f'Xb{i} b{i} f{i} b{i} pb vdd buf{WPI[i]}']+([f'Xdu{i} enb f{i} enb vdda {PF} w={wd*WPI[i]:g}u l=1u'] if wd else [])
    ctr=lambda n,node,g:[] if abs(c)<1e-3 else [rq(n,node,'0',VC*50e3/(c*g)) if c>0 else rq(n,node,'rp8',.15*50e3/(-c*g))]
    if i in chip.RECT: G*=2; L+=[rq(f'ra_{i}',f'b{i}',f'a{i}',50e3/G),f'Xh{i} a{i} vcm u{i} pb vdd rect',rq(f'rd_{i}',f'u{i}',f's{i}',25e3),rq(f're_{i}',f's{i}','0',50e3*VC/.158)]
    return L+[rq(f'r1_{i}',f'b{i}',f's{i}',50e3/G)]+([] if i in chip.RECT else ctr(f'r3_{i}',f's{i}',G))+[rq(f'r2_{i}',f's{i}',f'rn{i}',50e3),f'Xn{i} s{i} vcm rn{i} pb vdd rowdrv',rq(f'r4_{i}',f'rn{i}',f't{i}',50e3),rq(f'r5_{i}',f't{i}',f'rp{i}',50e3),f'Xp{i} t{i} vcm rp{i} pb vdd rowdrv']
def build(g,c,h,wd=1.2,wv=50,wvd=60,probe=False):   # -> subcircuits, chip body
    c=np.asarray(c)+DC; s=chip.subckts()
    a,b=vcmdef(wv); assert a in s; s=s.replace(a,b); a,_=bufdef(8); assert a in s; s=s.replace(a,'\n'.join(bufdef(w)[1] for w in sorted(set(WPI)|({50} if VRH and VRB else set()))))
    old=chip.channel; chip.channel=lambda i:channel(i,c[i],h[i],wd)
    try: b=chip.core(*g,probe=probe)
    finally: chip.channel=old
    if VRH:      # the reference gets its own small hold capacitor, in the same proportion to its input pair and dummy as the features have: the wake-up kick, which grows with the supply, then moves reference and features together and cancels. The switch opens with go, before the enable moves (opened by the enable itself it would let part of the dummy's charge escape)
        assert b.count('Xvcm vref ')==1; b=b.replace('Xvcm vref ','Xvbr vrb vrh vrb pb vdd buf50\nXvcm vrb ' if VRB else 'Xvcm vrh ')+f'\nXsvr vref gox vrh 0 {N} w={WSV:g}u l=0.5u\n'+c_m('gxp','gox','go','vdd09','vdd09',PF,1,.5)+'\n'+c_m('gxn','gox','go','0','0',N,.42,.5)+'\n'+c_('cvr','vrh','0',VRH*1000)+f'\nXduv enb vrh enb vdda {PF} w={VRD:g}u l=1u'; return s,b
    return s,b+(f'\nXduv enb vref enb vdda {PF} w={wvd:g}u l=1u' if wvd else '')
C0=np.array([0,0,0,-.004,-.025,-.008,-.083,.09]); H0=np.array([.08,.1,.127,.04,.056,.215,.198,.235])
