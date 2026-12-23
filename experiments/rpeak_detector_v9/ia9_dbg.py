"""Front-end amplifier for v9: capacitively coupled, gain Cin/Cfb = 100, 5T OTA, all SKY130. Gain/band from transient, noise from .noise with ideal DC shorts (huge L) in place of the pseudo-resistors."""
from build9 import *
OLD=dict(wn=2,ln=8,wp=2,lp=8,ci=71,cf=7,cl=5e-12)
def amp(d,noise,itail):
    pr=(lambda a,b,k:f'L{k} {a} {b} 1e14\n') if noise else (lambda a,b,k:f'XR{k}a m{k} m{k} {a} {a} {PF} L=10 W=0.42 nf=1\nXR{k}b m{k} m{k} {b} {b} {PF} L=10 W=0.42 nf=1\n')
    return f'''XCp p ip {C} W={d['ci']} L={d['ci']}
XCn n im {C} W={d['ci']} L={d['ci']}
XCf out im {C} W={d['cf']} L={d['cf']}
XCg vr ip {C} W={d['cf']} L={d['cf']}
{pr('ip','vr','p')}{pr('im','out','n')}XSp ip rs vr 0 {N} L=0.5 W=1 nf=1
XSn im rs out 0 {N} L=0.5 W=1 nf=1
Vrs rs 0 {'0' if noise else 'pulse(0.9 0 60m 1m 1m 10 20)'}
XM1 x ip tl 0 {N} L={d['ln']} W={d['wn']} nf=1
XM2 out im tl 0 {N} L={d['ln']} W={d['wn']} nf=1
{''.join(f'''XM3{k} x x vdd vdd {PF} L={d['lp']} W={d['wp']/d.get('mp',1)} nf=1
XM4{k} out x vdd vdd {PF} L={d['lp']} W={d['wp']/d.get('mp',1)} nf=1
''' for k in range(d.get('mp',1)))}Itl tl 0 {itail}
XMF vdd out ecg ecg {N} L=4 W=12 nf=1
If ecg 0 {d.get('ifol',4e-10)}
Cl ecg 0 {d['cl']}
'''
def run(nm,d,itail,vr=.35,vdd=.9,corner='tt',temp=37):
    hd=f"* ia\n.lib {LIB} {corner}\n.option scale=1.0u gmin=1e-16 temp={temp} reltol=1e-4 abstol=1e-15\nVdd vdd 0 {vdd}\nVr vr 0 {vr}\n"
    f=os.path.join(RUN,'ia9_'+nm); b=os.path.basename(f); fr=(5,20,60,150)
    s=lambda sg:'\n'.join(f'V{sg}{i} {sg}{i} {sg}{i+1} sin(0 {(1 if sg=="p" else -1)*1.25e-4} {q})' for i,q in enumerate(fr))+f'\nV{sg}dc {sg}4 0 {vr}\nR{sg} {sg}0 {sg} 1\n'
    open(f+'_t.spice','w').write(hd+s('p')+s('n')+f"{amp(d,False,itail)}.ic v(p)={vr} v(n)={vr} v(p0)={vr} v(n0)={vr} v(ip)={vr} v(im)={vr} v(out)={vr} v(tl)=.12 v(x)=.4\n.tran 0.2m 1.2 0.2 0.2m uic\n.control\nset wr_singlescale\nrun\nwrdata {b}_t.txt v(ecg) i(Vdd) v(out) v(im) v(ip) v(tl) v(x)\nquit\n.endc\n.end\n")
    open(f+'_n.spice','w').write(hd+f"Vp p 0 {vr} ac 1\nVn n 0 {vr}\n{amp(d,True,itail)}.nodeset v(ip)={vr} v(im)={vr} v(out)={vr} v(tl)=.12 v(x)=.4\n.control\nop\nprint v(out) v(tl) v(x)\nnoise v(ecg) Vp dec 20 1 150\nprint onoise_total\nquit\n.endc\n.end\n")
    for e in ('_t','_n'): r=subprocess.run([NG,'-b',b+e+'.spice'],capture_output=True,text=True,cwd=RUN,timeout=60)
    try: a=np.loadtxt(f+'_t.txt'); T,v=a[:,0],a[:,1]; M=np.c_[np.ones(len(T)),*[g(2*np.pi*q*T) for q in fr for g in (np.sin,np.cos)]]; k=np.linalg.lstsq(M,v,rcond=None)[0]; pw=-a[:,2].mean()*vdd; G=[np.hypot(k[1+2*i],k[2+2*i])/2.5e-4 for i in range(4)]
    except Exception as x: return nm+' tran failed '+str(x)[:80]
    z=dict(re.findall(r'(\S+) = (\S+)',r.stdout)); on=float(z.get('onoise_total','nan'))
    nm=nm+' '+' '.join('%.3f'%q for q in a[-200:,3:].mean(0))
    return '%-5s I %.2f nA P %.1f nW | gain at 5/20/60/150 Hz %s | out dc %.3f | noise 1-150 Hz %.1f uV in | tail %.3f x %.3f%s'%(nm,itail*1e9,pw*1e9,' '.join('%.0f'%g for g in G),k[0],on/G[1]*1e6,float(z.get('v(tl)','nan')),float(z.get('v(x)','nan')),'' if 'fail' not in r.stderr else ' (op stepping warnings)')
if __name__=='__main__':
    A=dict(wn=100,ln=4,wp=150,lp=3,mp=3,ci=120,cf=10,cl=5e-12)
    J=[(n,A,8e-9,.35,v,c) for n,v,c in (('ff',.9,'ff'),('vlo',.81,'tt'))]
    def g(a):
        try: return run(*a)
        except Exception as e: return a[0]+' error '+str(e)[:100]
    for s in ThreadPoolExecutor(5).map(g,J): print(s,flush=True)
