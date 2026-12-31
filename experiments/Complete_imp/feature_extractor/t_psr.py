"""how does the converter ripple reach the amplifier outputs? The two amplifiers alone, started from the state of the complete run, with the supply and the bias line recorded there: both, only one of them, none (= mean values).
usage: t_psr.py run [netlist] [extra fF text]  e.g. t_psr.py 213_1429   -> prints ripple at ecg1/ecg2 and, against the quiet case, the change of the slope; npz results/psr_<run><TAG>.npz"""
import sys,os,re,numpy as np,concurrent.futures as cf; A=sys.argv[1:]; sys.argv=['x']; os.environ.setdefault('TRIG','first'); import e2e; from t_ref import lib2; from fx import CAP; import sp
RUN=A[0]; NET=A[1] if len(A)>1 else 'spice/ecg_system_v12.spice'; TAG=os.environ.get('TAG',''); SFX='_v10m' if RUN[:3]=='232' else '_v10'; CO='tt'
T_=os.environ['TEMP'].replace('\\','/')+'/clf2/'; z=np.load(f'results/rec/mono_{RUN}_tt{SFX}.npz'); d=z['d']; t=d[:,0]; q=[str(x)[2:-1].replace('x1.','') for x in z['q']]; M={a:d[:,i+1] for i,a in enumerate(q)}; SN=dict(zip(('221','228','232','213'),(.345,.285,.386,.312)))[RUN[:3]]
F=t[1:][(M['trig'][1:]>.45)&(M['trig'][:-1]<=.45)][0]; m=(t<=F+.006)&np.r_[True,np.diff(t)>0]; t=t[m]-SN; M={a:v[m] for a,v in M.items()}; TE=t[-1]
deck=open(T_+f'mono_{RUN}_tt{SFX}.spice').read(); src='\n'.join(re.findall(r'(?ms)^V(?:ep|en)\d .*?\)$',deck)); assert src.count('pwl(')==4
S0={k:re.search(rf'(?m)^V{k} \S+ 0 pwl\(\s*0 (\S+)',src)[1] for k in('ep0','en0','ep1','en1')}
import glob; sf=glob.glob(T_+f'snap_{RUN[:3]}_*_tt_{SN:g}_v10.ic'); assert len(sf)==1,sf; ic=[(a,v) for a,v in re.findall(r'v\((x1\.\S+?)\) = (\S+)',open(sf[0]).read()) if re.match(r'x1\.(xfe[12]\.|ecg[12]$|por[12]$|rs[12]$)',a)]; ic='\n'.join(f'.ic v({a[3:]})={v}' for a,v in ic)
n=open(NET).read(); subs=re.sub(r'(?m)^(X\S* \S+ \S+) sky130_fd_pr__cap_mim_m3_1',r'\1 cap_mim',n[:n.index('.subckt ecg_system')])      # MIM capacitors without the 0.1 mOhm of the model, as in the complete runs: rounding would make false currents of 0.1 pA
def thin(v,w):
    K=[0]
    for i in range(1,len(t)-1):
        if t[i]-t[K[-1]]>2e-7 and (abs(v[i]-v[K[-1]])>1e-5 or abs(w[i]-w[K[-1]])>1e-5 or t[i]-t[K[-1]]>5e-5): K.append(i)
    return np.array(K+[len(t)-1])
K=thin(M['v09'],M['vb']); pw=lambda v:'pwl('+'\n+ '.join(' '.join(f'{a:.9g} {b:.7g}' for a,b in zip(t[K][i:i+8],v[i:i+8])) for i in range(0,len(K),8))+')'
slow=lambda v:np.convolve(np.pad(np.interp(np.arange(0,TE,2e-5),t,v),59,'edge'),np.ones(119)/119,'same')[59:-59]
def quiet(v): g=np.arange(0,TE,2e-5); return np.interp(t[K],g,slow(v)[:len(g)])
V,B=M['v09'][K],M['vb'][K]; CASE={'both':(V,B),'supply only':(V,quiet(M['vb'])),'bias only':(quiet(M['v09']),B),'none':(quiet(M['v09']),quiet(M['vb']))}
def one(c):
    v,b=CASE[c]; dk=f"""* amplifiers with recorded ripple: {c}
{lib2(CO)}
{os.environ.get('OPTS','.option gmin=1e-16 reltol=1e-4 abstol=1e-14 vntol=1e-7 chgtol=1e-16 trtol=5 itl1=500 itl4=100 method=gear klu cshunt=1e-15')}
.temp 37
{CAP}
{subs}
{src}
Vdd v09 0 {pw(v)}
Vb vb 0 {pw(b)}
Xfe1 ep0 en0 ecg1 por1 rs1 vb v09 0 fe9
Xfe2 ep1 en1 ecg2 por2 rs2 vb v09 0 fe2
.ic v(ep0)={S0['ep0']} v(en0)={S0['en0']} v(ep1)={S0['ep1']} v(en1)={S0['en1']} v(vb)={b[0]:.6f} v(v09)={v[0]:.6f}
Cl1 ecg1 0 {os.environ.get('CL1','24p')}
Cl2 ecg2 0 {os.environ.get('CL2','8p')}
{ic}
.tran {os.environ.get('STEP','5u')} {TE:.6g} 0 {os.environ.get('MAXS','10u')} uic
.control
set num_threads=1
set wr_singlescale
run
wrdata @OUT@ v(ecg1) v(ecg2)
quit
.endc
.end
"""
    return c,sp.run(f'psr_{RUN}{TAG}_{c[:4].strip()}',dk,timeout=1500)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(int(os.environ.get('NP','4'))) as x: R=dict(x.map(one,CASE))
    g=np.arange(.003,TE-.0001,1e-5); o={}
    for j in (1,2):
        r0=np.interp(g,R['none'][:,0],R['none'][:,j]); rec=np.interp(g,t,M[f'ecg{j}']); o[f'none{j}']=r0
        print(f'{RUN} ecg{j}: complete run minus quiet: rms {(rec-r0-np.mean(rec-r0)).std()*1e3:.2f} mV, pp {np.ptp(rec-r0)*1e3:.2f}')
        for c in list(CASE)[:3]: y=np.interp(g,R[c][:,0],R[c][:,j]); e=y-r0; o[c+str(j)]=y; print(f'    {c:12s} rms {e.std()*1e3:.2f} mV, pp {np.ptp(e)*1e3:.2f}, largest slope {abs(np.gradient(e,g)).max():.1f} V/s, correlation with the complete run {np.corrcoef(e,rec-r0)[0,1]:.2f}')
    np.savez(f'results/psr_{RUN}{TAG}.npz',t=g+SN,rec1=np.interp(g,t,M['ecg1']),rec2=np.interp(g,t,M['ecg2']),**{a.replace(' ','_'):v for a,v in o.items()})
