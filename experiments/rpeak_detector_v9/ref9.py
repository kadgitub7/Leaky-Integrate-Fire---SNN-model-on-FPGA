"""Final reference cell: Oguey core in moderate inversion, 4-bit PMOS trim on the output leg, capacitor start-up. All SKY130."""
from ref_oguey import *
def ref9(LS=50,nR=20,nD=30,LP=20,WP=24,LN=20,WN=8,wu=.42,base=2,code=8):
    """Iout leg = (base + code) units of W=wu; code 0..15, each trim leg has a series PMOS switch (gate = trim bit)"""
    s=f'''.subckt iref9 out su b0 b1 b2 b3 vdd vss
XP1 a p vdd vdd {PF} L={LP} W={WP} nf=1
XP2 p p vdd vdd {PF} L={LP} W={WP} nf=1
XP3 g p vdd vdd {PF} L={LP} W={WP} nf=1
XPb out p vdd vdd {PF} L={LP} W={wu*base:.3f} nf=1
'''
    for i in range(4): s+=f'XPt{i} o{i} p vdd vdd {PF} L={LP} W={wu*2**i:.3f} nf=1\nXSt{i} out b{i} o{i} vdd {PF} L=0.5 W=1 nf=1\n'
    s+=f'XN1 a a vss vss {N} L={LN} W={WN} nf=1\n'+''.join(f'XN2{k} p a x vss {N} L={LN} W={WN} nf=1\n' for k in range(8))+chain('R',nR,'x','g').replace(' 0 0 ',' vss vss ').replace(f' 0 {N}',f' vss {N}')+chain('D',nD,'g','g').replace(' 0 0 ',' vss vss ').replace(f' 0 {N}',f' vss {N}')
    return s+f'''* start-up: su sits high while the core is dead (g low) and XSU pulls the PMOS mirror on; once g passes three stacked NFET drops (~0.45 V) XSK pulls su low and the circuit is out of the way
* su also resets the front-end bias nodes at power-up
XPS su g vdd vdd {PF} L={LS} W=0.42 nf=1
XSK su g sk vss {N} L=99 W=0.42 nf=1
XSD sk sk sl vss {N} L=99 W=0.42 nf=1
XSE sl sl vss vss {N} L=99 W=0.42 nf=1
XSU p su sv vss {N} L=8 W=0.42 nf=1
XSV sv sv vss vss {N} L=8 W=0.42 nf=1
.ends
'''
def bits(code): return '\n'.join(f'Vb{i} b{i} 0 '+('0' if code>>i&1 else 'vddv') for i in range(4))
def dc(nm,code=8,corner='tt',temp=37,**k):
    n='rf_'+nm; f=os.path.join(RUN,n); vb='\n'.join(f'Rb{i} b{i} '+('0' if code>>i&1 else 'vdd')+' 1' for i in range(4))
    open(f+'.spice','w').write(f"* r\n.lib {LIB} {corner}\n.option scale=1.0u gmin=1e-17 temp={temp} reltol=1e-4 abstol=1e-16 itl1=500\nVdd vdd 0 .9\nVo out 0 .31\n{vb}\n{ref9(**k)}X1 out su b0 b1 b2 b3 vdd 0 iref9\n.nodeset v(x1.p)=.35 v(x1.a)=.32 v(x1.g)=.62 v(x1.x)=.06\n.control\ndc Vdd 1.0 .80 -.02\nwrdata {n}.txt i(vo) i(vdd) v(x1.g)\nquit\n.endc\n.end\n")
    subprocess.run([NG,'-b',n+'.spice'],capture_output=True,cwd=RUN,timeout=900); a=np.loadtxt(f+'.txt'); g=lambda v,c:float(np.interp(v,a[::-1,0],a[::-1,c])); return g(.9,1)*1e12,g(.81,1)*1e12,g(.99,1)*1e12,-g(.9,3)*1e12,g(.9,5)
def start(nm,tr,corner='tt',temp=37,dur=1.2,**k):
    n='rs_'+nm; f=os.path.join(RUN,n); vb='\n'.join(f'Rb{i} b{i} '+('0' if 8>>i&1 else 'vdd')+' 1' for i in range(4))
    open(f+'.spice','w').write(f"* s\n.lib {LIB} {corner}\n.option scale=1.0u method=gear gmin=1e-17 temp={temp} reltol=5e-3 abstol=1e-14 vntol=1e-4 trtol=20 cshunt=1e-15\nVdd vdd 0 pwl(0 0 {tr} .9)\nVo out 0 .31\n{vb}\n{ref9(**k)}X1 out su b0 b1 b2 b3 vdd 0 iref9\n.tran 20m {tr+dur} uic\n.control\nset wr_singlescale\nrun\nwrdata {n}.txt i(vo) v(su) v(x1.g) i(vdd)\nquit\n.endc\n.end\n")
    subprocess.run([NG,'-b',n+'.spice'],capture_output=True,cwd=RUN,timeout=1500); a=np.loadtxt(f+'.txt'); fi=a[-1,1]; b=np.where(abs(a[:,1]/fi-1)>.05)[0]; return 'final %.1f pA, within 5%% after %.2f s | su %.3f g %.3f supply %.0f pA'%(fi*1e12,a[b[-1],0] if len(b) else 0,a[-1,2],a[-1,3],-a[-1,4]*1e12)
if __name__=='__main__':
    J=[('st','fast',dict(tr=1e-3)),('st','slow',dict(tr=.2)),('st','ss_cold',dict(tr=1e-3,corner='ss',temp=25)),('st','ff_hot',dict(tr=.2,corner='ff',temp=45)),('st','ss_slow',dict(tr=.5,corner='ss',temp=25))] if 'start' in sys.argv else [('dc',c,dict(corner=a,temp=t)) for c,a,t in (('tt','tt',37),('ss','ss',37),('ff','ff',37),('t25','tt',25),('t45','tt',45))]+[('dc','c0',dict(code=0)),('dc','c15',dict(code=15))]+[('st','fast',dict(tr=1e-3)),('st','slow',dict(tr=.2)),('st','ss_cold',dict(tr=1e-3,corner='ss',temp=25)),('st','ff_hot',dict(tr=.2,corner='ff',temp=45)),('st','ss_slow',dict(tr=.5,corner='ss',temp=25))]
    def g(j):
        try: return j[1],(dc(j[1],**j[2]) if j[0]=='dc' else start(j[1],**j[2]))
        except Exception as e: return j[1],'error '+type(e).__name__
    for n,o in ThreadPoolExecutor(2).map(g,J): print(n,o if isinstance(o,str) else 'Iout %.1f pA | 0.81 V %+.0f%%, 0.99 V %+.0f%% | supply %.0f pA, g %.3f'%(o[0],100*(o[1]/o[0]-1),100*(o[2]/o[0]-1),*o[3:]),flush=True)
