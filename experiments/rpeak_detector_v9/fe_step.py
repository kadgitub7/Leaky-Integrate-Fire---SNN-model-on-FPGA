"""Amplifier recovery after an electrode step: beats of 1 mV every 0.8 s, step at t=1.0 s. Reports each later beat's gain relative to the first."""
from fe_only import *
def st(nm,mv,T=3.8,dt='1m'):
    SM=netlist9(True); SM=''.join(m+'\n' for m in re.findall(r'^\.subckt (?:smt|nor2|nand2|inv) .*?^\.ends',SM,re.S|re.M)); assert SM.count('.ends')==4
    n='fes_'+nm; t=np.arange(0,T,2e-3); B=np.arange(.6,T-.1,.8); v=(3. if nm=='big' else 1.)*sum(np.exp(-.5*((t-b)/.01)**2) for b in B)+mv/(1+np.exp(-(t-1.)/.002)); pts=np.c_[t,v*1e-3]; pw='\n'.join('+ '+' '.join('%.6g %.7g'%tuple(z) for z in pts[i:i+8]) for i in range(0,len(pts),8))
    open(os.path.join(RUN,n+'.spice'),'w').write(f"""* fe step
.lib {LIB} tt
.option scale=1.0u method=gear reltol=3e-3 abstol=1e-13 vntol=5e-6 trtol=10 gmin=1e-15 cshunt=1e-15 temp=37
Vdd vdd 0 .9
I0 0 vb 30p
XMb vb vb 0 0 {N} L=20 W=0.42 nf=1
Vs src 0 pwl(
{pw} )
{SM}{front()}Cl ecg 0 24p
.ic v(vb)=.298 v(ecg)=.256
.tran {dt} {T} 0 {dt} uic
.control
set wr_singlescale
run
wrdata {n}.txt v(ecg) v(xfe.out) v(xfe.lp) v(rs) i(vdd)
quit
.endc
.end
"""); f=os.path.join(RUN,n+'.txt')
    if os.path.exists(f): os.remove(f)
    subprocess.run([NG,'-b',n+'.spice'],capture_output=True,cwd=RUN,timeout=700); a=np.loadtxt(f); g=[]
    for b in B: w=abs(a[:,0]-b)<.04; q=(a[:,0]>b-.12)&(a[:,0]<b-.05); g.append(a[w,1].max()-np.median(a[q,1]))
    R=a[:,4]>.45; k=np.where(R[1:]&~R[:-1]&(a[1:,0]>.1))[0]; L=np.where(~R[1:]&R[:-1]&(a[1:,0]>.1))[0]; rst=[(round(float(a[i,0]),3),round(float((a[j,0]-a[i,0])*1e3),1)) for i,j in zip(k,L)]
    return '%s: beat height before %.1f mV, after step %s %%'%(nm,g[0]*1e3,[round(100*x/g[0]) for x in g[1:]])+' | resets (time s, length ms) %s | supply %.0f pA'%(rst,-np.median(a[a[:,0]<.9,5])*1e12)
def safe2(a):
    for dt in ('1m','.7m','.5m'):
        try: return st(*a,dt=dt)
        except Exception as e: err=type(e).__name__
    return a[0]+' FAILED '+err
if __name__=='__main__':
    J=[('p2',2.),('m2',-2.),('p10',10.),('m10',-10.),('big',3.),('zero',0.)]
    J=[j for j in J if len(sys.argv)<2 or j[0] in sys.argv[1:]]
    for s in ThreadPoolExecutor(2).map(safe2,J): print(s,flush=True)
