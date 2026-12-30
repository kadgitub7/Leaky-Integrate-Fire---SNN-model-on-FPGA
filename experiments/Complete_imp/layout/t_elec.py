"""drawn amplifiers (extracted wiring) behind real electrodes: gain at 10 Hz and rejection of 60 Hz common mode when the two electrodes differ. Electrode = series resistor + (R || C). The unequal case 'iec' is the network of the common ambulatory-recorder test: 0.62 Mohm || 4.7 nF in one lead only. Every pin also has 5 pF of pad and protection capacitance; 'cable' adds 100 pF per lead; 'dc' adds 300 mV electrode offset.
usage: V10=1 t_elec.py fe9|fe2 -> one line per case"""
import t_pex as P; from t_pex import *; n=sys.argv[1]
def el(tag,a,b,cp):      # source nodes sp, sn -> amplifier inputs
    q=[]
    for x,(s,r,c) in (('p',a),('n',b)): q+=[f'Rs{x} s{x} m{x} {s}',f'Rp{x} m{x} e{x}0 {r}']+([f'Ce{x} m{x} e{x}0 {c}'] if c else [])+[f'Cpad{x} e{x}0 0 {cp}p']
    return '\n'.join(q)
O=(1,1,0); GEL=(1e3,51e3,'47n'); DRY=(1e3,1e6,'10n'); IEC=(1,.62e6,'4.7n'); CASE=dict(none=(O,O,5,0),gel=(GEL,GEL,5,0),dry=(DRY,DRY,5,0),iec=(IEC,O,5,0),iec_cable=(IEC,O,105,0),iec_dc=(IEC,O,5,.3))
def one(a):
    c,mode=a; ea,eb,cp,dc=CASE[c]; T=1.2; t=np.arange(0,T+.001,.001); on=np.clip((t-.1)/.05,0,1); dx=.5e-3*np.sin(2*np.pi*10*t)*on if mode=='dm' else 0*t; cm=10e-3*np.sin(2*np.pi*60*t)*on if mode=='cm' else 0*t; fx=lambda t:t if n=='fe9' else re.sub(r'v\(ecg0\)=\S+','',t).replace('xfe0.out','ecg0')
    ic=re.sub(r'v\(ep0\)=\S+',f'v(ep0)={.3+dc/2} v(mp)={.3+dc/2}',re.sub(r'v\(en0\)=\S+',f'v(en0)={.3-dc/2} v(mn)={.3-dc/2}',fx(ics(0,0.))))
    d=run(f'elec_{n}_{c}_{mode}',f"* electrodes\n{lib('tt')}\n{SLOW}\n.temp 37\n{v9('smt','nor2','nand2','inv')}\n{ext(n,'pex')}\nVdd vdd 0 .879\nI0 0 vb 88.3p\n{DIO}\n{pwl('ep','sp',t,.3+dc/2+dx/2+cm)}\n{pwl('en','sn',t,.3-dc/2-dx/2+cm)}\n{el(c,ea,eb,cp)}\n{front(0).replace(' fe9',' '+n)}\nCl ecg0 0 {12 if n=='fe9' else 6}p\n.ic v(vb)=.295 v(vdd)=.879\n{ic}\n{FORCE}\n{fx(presets(0))}\n.tran .5m {T} 0 .5m uic\n.control\nrun\nwrdata @OUT@ v(ecg0)\nquit\n.endc\n.end\n",timeout=1500); t=d[:,0]; u=np.arange(.6,1.2-1e-9,.0002); f=10 if mode=='dm' else 60; y=np.interp(u,t,d[:,1]); A=np.c_[np.sin(2*np.pi*f*u),np.cos(2*np.pi*f*u),np.ones(len(u)),u]; q=np.linalg.lstsq(A,y,rcond=None)[0]; return a,np.hypot(q[0],q[1])/(.5e-3 if mode=='dm' else 10e-3)
R=dict(ThreadPoolExecutor(3).map(one,[(c,m_) for c in CASE for m_ in ('dm','cm')]))
for c in CASE: print(f"{n} {c:10s} gain at 10 Hz {R[c,'dm']:.1f} | common mode 60 Hz {R[c,'cm']:.3f} | rejection {20*np.log10(R[c,'dm']/R[c,'cm']):.1f} dB",flush=True)
