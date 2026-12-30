"""are the feature changes of the mismatch chips explained by their timer speed? The model evaluates the same beat (record 221) with the GO time of each chip. usage: t_mmts.py"""
import os; os.environ['TRIG']='first'; os.environ['V10']='1'
from train import *; import ftwin,sc; np.set_printoptions(precision=1,suppress=True,linewidth=150)
def f(ts):
    ftwin._ft.clear(); sc._c.clear(); X,y,r=feat([221],ts=ts,k=.178,kick=.27); return X
G0=121.48; b=f(1.); print('beats',len(b))
for s,go in ((1,120.17),(2,123.02),(5,125.93),(6,124.22)):
    d=(f(go/G0)-b)*1e3; print(f'chip {s} GO {go}: time factor {go/G0:.3f}; model change median',np.median(d,0),'rms over beats',np.sqrt((d**2).mean(0)))
