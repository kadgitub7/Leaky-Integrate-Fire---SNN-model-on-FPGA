"""second lead's amplifier: the team's fe9 with a smaller tail current and without its output follower (that one is only there to drive the R-peak detector). Checked against the model like fe9. usage: fe2.py [corner]"""
from fx import *; import amp
def fe2(wt=9.):
    s=v9('fe9').replace('.subckt fe9 inp inn ecg por','.subckt fe2 inp inn out por'); s='\n'.join(l for l in s.split('\n') if not re.match(r'X(MF|MG|MFt) ',l))
    a=re.search(r'(?m)^XMt tl vb vss vss \S+ w=\S+u l=4u( mult=\d+)?$',s)[0]; n=int(np.ceil(wt/7)); return s.replace(a,f'XMt tl vb vss vss {N} w={wt/n:g}u l=4u'+(f' mult={n}' if n>1 else ''))
if __name__=='__main__':
    k,t0,l,T,wt=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),4,float(sys.argv[4]); co=sys.argv[5] if len(sys.argv)>5 else 'tt'; t,x=ecg(k,t0,T,l)
    p0=presets(0); ic=ics(0,x[0]).replace('v(ecg0)=0.256','v(ecg0)=0.391')
    p0=p0.replace('xfe0.out','ecg0'); ic=re.sub(r'v\(xfe0\.out\)=\S+ ','',ic)
    d=run(f'fe2_{k}_{co}_{wt:g}',f"* fe2\n{lib(co)}\n{SLOW}\n.temp 37\n{v9('smt','nor2','nand2','inv')}\n{fe2(wt)}\nVdd vdd 0 .9\nI0 0 vb 95p\n{DIO}\n{pwl('ep','ep0',t,.3+x/2)}\n{pwl('en','en0',t,.3-x/2)}\nXfe0 ep0 en0 ecg0 por0 rs0 vb vdd 0 fe2\nCl ecg0 0 .7p\n.ic v(vb)=.298 v(vdd)=.9\n{ic}\n{FORCE}\n{p0}\n.tran 1m {T} 0 1m uic\n.control\nrun\nwrdata @OUT@ v(ecg0) v(rs0) v(vb) i(vdd) v(xfe0.vr)\nquit\n.endc\n.end\n",timeout=1500)
    u=np.arange(len(x))/FU; O=np.interp(u,d[:,0],d[:,1]); w=slice(int(.05*FU),-3); best=None
    for fl in (15,20,25,30,35,40,45,50,55,60,70,80,100):
        for Cp in (4.5e-12,5.3e-12,6e-12):
            y,_=amp.fe(x,1/FU,amp.CIN,amp.CF,Cp,amp.PV,amp.PI,amp.OD,amp.OV,d[-1,9],float(fl),True,15e-12,2e-15*140*140,.108,0); q=(y-O)[w]
            if best is None or q.std()<best[0]: best=(q.std(),fl,Cp,q.mean(),abs(q-q.mean()).max())
    print(k,co,f'wt {wt} supply {-np.trapezoid(d[:,7],d[:,0])/T*1e9:.2f} nA | best model bandwidth {best[1]} Hz Cp {best[2]*1e12:.1f} pF, misfit rms {best[0]*1e3:.2f} max {best[4]*1e3:.1f} mV, offset {best[3]*1e3:.1f} mV, swing {np.ptp(O[w])*1e3:.0f} mV, vr {d[-1,9]:.3f}')
