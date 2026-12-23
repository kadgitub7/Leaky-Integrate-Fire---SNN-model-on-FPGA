from sp import *; from cells import *; from reram import *; from concurrent.futures import ThreadPoolExecutor
H=f'* r\n{lib()}\n{OPT}\n'
def acc(_):   # access transistor: conductance seen between row and cell, for candidate devices, vs source level
    o=[]
    for t,w,l in ((NH,5,.5),(NH,3,.5),(N,1,.15)):
        d=run('acc%s%g'%(t[-5:],w),H+m('1','d','g','s','0',t,w,l)+'\nVg g 0 1.8\nVs s 0 .3\nVd d s 1m\n.control\ndc Vs 0 .7 .1\nwrdata @OUT@ i(vd)\nquit\n.endc\n.end\n'); o.append(f'access {t[13:]} {w}/{l}: Ron kohm at Vs=0..0.7 {np.round(1e-3/-d[:,1]/1e3,2)}')
    return '\n'.join(o)
def prog(_):  # PDK 1T1R #5 pulse table: SET WL 1.7 BL 2.4; RESET WL 2.5 SL 2.6; 1 us; HV access transistor
    d=run('prog',H+RRAM_DYN+f'''
X1 bl n x rram_dyn Tf0=3.4
{m('a','n','wl','sl','0',NH,5,.5)}
Vbl bl 0 pwl(0 0 1u 0 1.05u 2.4 2.05u 2.4 2.1u 0)
Vwl wl 0 pwl(0 0 .8u 0 .85u 1.7 2.3u 1.7 2.35u 0 2.8u 0 2.85u 2.5 4.3u 2.5 4.35u 0)
Vsl sl 0 pwl(0 0 3u 0 3.05u 2.6 4.05u 2.6 4.1u 0)
.tran 2n 5u uic
.control
run
wrdata @OUT@ v(x)
quit
.endc
.end
'''); f=lambda t:float(np.interp(t,d[:,0],d[:,1])); return 'program (dynamic model): filament start %.2f, after SET %.2f nm = %.0f uS, after RESET %.2f nm = %.2f uS'%(f(.5e-6),f(2.5e-6),G0(f(2.5e-6))*1e6,f(4.7e-6),G0(f(4.7e-6))*1e6)
def disturb(_):  # closed form with the same equations: relative conductance change per second of reading
    o=[]
    for V in (.15,.36):
        for T in (300,323):
            k=8.617333e-5*T; tf=Tf(20e-6); g=16.5-1.25*(5-tf)**3; r=max(abs(150e9*(np.exp((-1.501+s*g*.05*V)/k)-np.exp((-1.5-s*g*.05*V)/k))) for s in (1,-1)); o.append('%.2fV %dK: %.1e %%/s'%(V,T,r/DT*100))
    return 'read disturb: '+', '.join(o)+' (one read = 3 us per beat; 10 years at 75 bpm = %.0f s of reading)'%(10*365.25*1440*75*3e-6)
def iv(_):    # dynamic and read models agree at read voltages
    s=run('iv',H+RRAM+'\n'+RRAM_DYN+'\nVa a 0 0\nVb b 0 0\nX1 a 0 rram Tf=4.4\nX2 b 0 x rram_dyn Tf0=4.4\nVr r 0 pwl(0 -.36 72u .36)\nEa a1 0 r 0 1\n.control\nquit\n.endc\n.end\n'.replace('Va a 0 0\nVb b 0 0\n','Va a 0 pwl(0 -.36 72u .36)\nVb b 0 pwl(0 -.36 72u .36)\n').replace('.control\nquit','.tran .5u 72u uic\n.control\nrun\nwrdata @OUT@ i(va) i(vb)\nquit'))
    ref=-K['Ik1']*np.exp(-(5-4.4)/DT)*np.sinh((-.36+.01e6*s[:,0])/.43); k=abs(ref)>1e-8
    return 'read model vs .va equation: max error %.3f %%, dynamic vs read %.3f %%'%(100*abs(s[k,1]/ref[k]-1).max(),100*abs(s[k,3]/s[k,1]-1).max())
if __name__=='__main__':
    def g(f):
        try: return f(0)
        except Exception as e: return f.__name__+' ERR '+str(e)[-900:]
    for x in ThreadPoolExecutor(3).map(g,(acc,prog,iv,disturb)): print(x,flush=True)
