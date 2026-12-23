"""Can the cell be SET, RESET and tuned to a target through the high-voltage access transistor? Dynamic model, 1 us pulses."""
from t_reram import *
def one(a):
    w,wr,sr,ws=a
    d=run('pg%g_%g_%g_%g'%a,H+RRAM_DYN+f'''
X1 bl n x rram_dyn Tf0=3.4
{m('a','n','wl','sl','0',NH,w,.5)}
Vbl bl 0 pwl(0 0 1u 0 1.05u 2.4 2.05u 2.4 2.1u 0)
Vwl wl 0 pwl(0 0 .8u 0 .85u {ws} 2.3u {ws} 2.35u 0 2.8u 0 2.85u {wr} 4.3u {wr} 4.35u 0)
Vsl sl 0 pwl(0 0 3u 0 3.05u {sr} 4.05u {sr} 4.1u 0)
.tran 4n 5u uic
.control
run
wrdata @OUT@ v(x) v(n)
quit
.endc
.end
'''); f=lambda t:float(np.interp(t,d[:,0],d[:,1]))
    return 'access %g/0.5, SET WL %.1f BL 2.4, RESET WL %.1f SL %.1f: SET %.2f uS, RESET %.3f uS (cell voltage at RESET start %.2f)'%(w,ws,wr,sr,G0(f(2.5e-6))*1e6,G0(f(4.7e-6))*1e6,-float(np.interp(3.06e-6,d[:,0],d[:,3])))
if __name__=='__main__':
    J=[(3,2.5,2.6,1.7),(5,2.5,2.6,1.7),(3,3.3,3.0,1.7),(5,3.3,3.0,1.7),(3,3.3,3.3,1.3),(3,3.3,2.6,1.1),(3,3.3,2.8,1.0)]
    def g(j):
        try: return one(j)
        except Exception as e: return str(j)+' ERR '+str(e)[-300:]
    for x in ThreadPoolExecutor(4).map(g,J): print(x,flush=True)
