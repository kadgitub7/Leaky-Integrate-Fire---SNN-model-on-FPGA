"""ctypes wrapper for kernel.c: 32 detector variants per record pass (parameter search, Monte Carlo)."""
from ckt import *
import ctypes, subprocess
K=32; _so=os.path.join(CACHE,'kernel.dll'); _c=os.path.join(HERE,'kernel.c'); GCC=r'C:\msys64\ucrt64\bin\gcc.exe'
def _build():
    if not os.path.exists(_so) or os.path.getmtime(_so)<os.path.getmtime(_c):
        env={**os.environ,'PATH':os.path.dirname(GCC)+os.pathsep+os.environ['PATH']}
        subprocess.run([GCC,'-O3','-msse4.2','-ffast-math','-shared','-static','-o',_so,_c],check=True,env=env)
os.makedirs(CACHE,exist_ok=True); _build(); _l=ctypes.CDLL(_so)
_l.simk.argtypes=[np.ctypeslib.ndpointer(np.float32),ctypes.c_int,ctypes.c_float,np.ctypeslib.ndpointer(np.float32),np.ctypeslib.ndpointer(np.float32),ctypes.c_int,np.ctypeslib.ndpointer(np.float64),np.ctypeslib.ndpointer(np.int32),ctypes.c_int]
def fires(d,ps,up,noise=None):
    """list of 32 arrays of fire times [s]"""
    assert len(ps)==K; Pm=np.ascontiguousarray(np.array([[p[k] for p in ps] for k in CK],np.float32)); x=np.ascontiguousarray(d['x'][prim(d)],np.float32)
    cap=K*12000; ot=np.empty(cap); oj=np.empty(cap,np.int32); nz=np.zeros(1,np.float32) if noise is None else noise.astype(np.float32); dt=1/(FS*up)
    n=_l.simk(x,len(x),dt,Pm,nz,0 if noise is None else len(nz),ot,oj,cap); t,j=ot[:n]*dt,oj[:n]
    return [t[j==k] for k in range(K)]
def runK(d,ps,up,noise=None):
    """(K,6): TP FN FP n(|e-own median|>4ms) n(|e-1.98|>2.8ms), sum e"""
    a=d['ann']/FS; ref=d['ref'][a>=SETTLE_S]; out=[]
    for f in fires(d,ps,up,noise):
        r=score(f,d); ok=r[4]>=0; e=(f[f>=SETTLE_S][r[4][ok]]-ref[ok])*1e3; m=np.median(e) if len(e) else 0
        out.append((r[0],r[1],r[2],(abs(e-m)>4).sum(),(abs(e-1.98)>2.8).sum(),e.sum()))
    return np.array(out)
