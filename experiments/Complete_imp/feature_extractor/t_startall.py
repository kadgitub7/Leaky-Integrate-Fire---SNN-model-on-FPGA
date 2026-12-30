"""power-up of everything except the classifier: exported netlist (converter, reference, both amplifiers, detector, extractor) with every node at 0 V, the 1.8 V input rises in 1 ms, real ECG on the electrodes. No start value, no holding source. The converter has to start with the front end as its load.
usage: V10=1 NETL=spice/ecg_system_v10.spice NOCLS=1 TRIG=first t_startall.py record t0 T [dry]   -> results/startall_<record>.npz"""
import os,sys,io,contextlib; A=sys.argv[1:]; sys.argv=['x','none']; os.environ['DRY']='1'
import importlib.util as u; s=u.spec_from_file_location('fullnet','full.py'); m=u.module_from_spec(s); s.loader.exec_module(m); globals().update({a:b for a,b in vars(m).items() if a[:2]!='__'})
k,t0,T=A[0],float(A[1]),float(A[2])
with contextlib.redirect_stdout(io.StringIO()):
    try: full(k,t0,T,'tt')
    except SystemExit: pass
n=open('results/trig/dry.spice').read(); i=n.index('\nVin vdda'); h,b=n[:i],re.sub(r'\n\+',' ',n[i:])
b='\n'.join(l for l in b.split('\n') if not re.match(r'\.ic |Vrf |Bh\d|Bd\d|Vin vdda|stop when|run$|resume$|rusage|echo|delete all',l)); b=b.replace('wrdata @OUT@','run\nwrdata @OUT@',1)
n=h+'\nVin vdda 0 pwl(0 0 1m 1.8)'+b; left=[l[:70] for l in b.split('\n') if re.match(r'[BVIFEGHSRC]\S* ',l)]; print('elements outside the netlist:',left,'| .ic lines left:',len(re.findall(r'(?m)^\.ic',n)),flush=True); print(re.search(r'(?m)^\.option .*$',b)and re.search(r'(?m)^\.option .*$',b)[0],re.findall(r'(?m)^\.tran.*$',n),flush=True)
n=re.sub(r'(?m)^\.tran.*$',f'.tran 0.03m {T} 0 0.03m uic',n)
if 'dry' in A: sys.exit()
q=re.search(r'(?m)^wrdata @OUT@ (.*)$',n)[1].split(); _,r,lab,_=front_net(k,(round(t0*FU)+1e-4)/FU,T,'tt',vdd=VS); w=time.time(); d=runt(f'startall_{k}',n,T,timeout=20*3600); t=d[:,0]; C={a:d[:,j+1] for j,a in enumerate(q)}; np.savez(f'results/startall_{k}.npz',d=d.astype('f4'),t=t,q=q,r=r,lab=lab)
up=lambda x,l=.44:t[1:][(x[1:]>l)&(x[:-1]<=l)]; V=C['v(x1.v09)']; f,g=up(C['v(x1.trig)']),up(C['v(x1.go)']); print(f'startall_{k} {time.time()-w:.0f} s | R peaks',np.round(r,3),'\n internal supply reaches 0.5, 0.8, 0.87 V at',[round(float(t[np.argmax(V>x)]),3) if (V>x).any() else None for x in (.5,.8,.87)],'s, at the end %.1f mV'%(V[-1]*1e3),'\n FIRE',f.round(4),'\n go',g.round(4),'\n charge from 1.8 V: energy to the end %.0f nJ, last 0.3 s %.2f nW'%(-np.trapezoid(C['i(vin)'],t)*1.8e9,-1.8e9*np.trapezoid(C['i(vin)'][t>T-.3],t[t>T-.3])/.3))
