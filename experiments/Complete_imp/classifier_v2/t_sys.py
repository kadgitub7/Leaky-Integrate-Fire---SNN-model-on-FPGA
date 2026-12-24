"""the system as used: supply ramps from 0, the frontend raises 'go' once per beat, the sequencer powers the chip, stores the class and switches it off. Two beats, 300 us observed after each."""
from concurrent.futures import ThreadPoolExecutor
from t_full import *
def go(a):
    c,t,v,k=a; X,Y=beats(20+k,8); j=[k%4,(k+3)%4]; x,y=X[j],Y[j]; F=feat_v(x); g=weights(); MINI=os.environ.get('MINI'); g=(g[0][:,:4],g[1][:,:4],np.r_[g[2][:4],g[2][-1:]]) if MINI else g; tag=f'sys{MINI or ""}{c}{int(t)}{k}'
    q=['i(vdda)','i(v9)','v(en)','v(stb)','v(vdd)']+[f'v(y{i})' for i in range(5)]+[f'v(xseq.{z})' for z in ('run','rb','d1b','a2','d2','k1','k3','e')]
    d=run(tag,f'* sys\n{lib(c)}\n{OPT.replace("gear","trap") if c=="ff" else OPT} cshunt=1e-15\n.temp {t}\n{subckts()}\n{core(*g,probe=True)}\nXseq go en stb vdd09 vdda seq\nVdda vdda 0 pwl(0 0 2u {v})\nV9 vdd09 0 pwl(0 0 4u .9)\nVref vref 0 pwl(0 0 4u .3)\nVg go 0 pwl(0 0 10u 0 10.05u .9 100u .9 100.05u 0 310u 0 310.05u .9 400u .9 400.05u 0)\n'
      +'\n'.join(f'Vf{i} f{i} 0 pwl(0 0 4u {F[0,i]:.5f} 200u {F[0,i]:.5f} 201u {F[1,i]:.5f})' for i in range(8))+f'\n.save {" ".join(q)}\n.tran 20n 600u 0 2u uic\n.control\nrun\nwrdata @OUT@ {" ".join(q)}\nquit\n.endc\n.end\n',timeout=3000)
    T=d[:,0]*1e6; D=d[:,1::2]; i=-D[:,0]-D[:,1]; o=[]; tw=twin(x,g).argmax(1)
    for n,t0 in enumerate((10,310)):
        w=(T>t0-1)&(T<t0+250); en=D[:,2]>v/2; on=T[w&en]; yy=[np.interp(t0+250,T,D[:,5+m]) for m in range(5)]; on9=(T>t0+200)&(T<t0+280)
        o.append(f'true {y[n]} twin {tw[n]} stored {[m for m in range(5) if yy[m]>v/2]} on {on[-1]-on[0]:.2f} us, {np.trapezoid(i[w],T[w])*1e-6*v*1e9:.2f} nJ, peak {i[w].max()*1e3:.1f} mA, off current {np.trapezoid(i[on9],T[on9])/np.ptp(T[on9])*1e9:.2f} nA')
    return f'{c} {t}C {v}V: '+' | '.join(o)
if __name__=='__main__':
    torch.set_num_threads(1); J=[('tt',27.,1.8,0),('ff',50.,1.98,1),('ss',0.,1.62,2)]
    def h(j):
        try: return go(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-500:]
    for r_ in ThreadPoolExecutor(2).map(h,J if len(sys.argv)<2 else [J[int(q)] for q in sys.argv[1:]]): print(r_,flush=True)
