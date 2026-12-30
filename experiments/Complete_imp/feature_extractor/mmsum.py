"""front end with mismatch (corner.py, MM=1..): the same beat on every chip, against the spread that the ten-chip score assumes (score_chips.py). usage: mmsum.py"""
import re,glob,numpy as np; f=lambda p:np.array(eval(re.search(r'features mV (\[\[.*\]\])',open(p).read())[1]))[0]
n=f('log10/cor_tt_221_542.txt'); q=[p for p in sorted(glob.glob('log10/mm_run_*.txt')) if 'features' in open(p).read()]; X=np.array([f(p) for p in q])-n; np.set_printoptions(precision=1,suppress=True,linewidth=150); print('feature order F1 F4 F2 F5 F6 F3 F7 F8, difference to the chip without mismatch, mV')
for p,x in zip(q,X): t=open(p).read(); print(p[-5],x,'FIRE',re.search(r'FIRE (\[[^\]]*\])',t)[1],'GO after FIRE',re.search(r'float64\(([\d.]+)\)\] ms',t)[1],'ms,',re.search(r'sum ([\d.]+)',t)[1],'nW')
print('mean',X.mean(0),'\nrms ',np.sqrt((X**2).mean(0)))

# the part that the timer speed explains (the model at the GO time of the chip, record 221, median over its beats) is taken away: what is left is the chip's own error, offset or gain
import os; os.environ['TRIG']='first'; os.environ['V10']='1'
from train import *; import ftwin,sc; np.set_printoptions(precision=1,suppress=True,linewidth=150)
def m(ts): ftwin._ft.clear(); sc._c.clear(); return feat([221],ts=ts,k=.178,kick=.27)[0]
G=[float(re.search(r'float64\(([\d.]+)\)\] ms',open(p).read())[1]) for p in q]; G0=float(re.search(r'float64\(([\d.]+)\)\] ms',open('log10/cor_tt_221_542.txt').read())[1]); b=m(1.); T=np.array([np.median(m(v/G0)-b,0)*1e3 for v in G]); E=X-T
print('GO of the chip without mismatch',G0,'ms; timer spread %.1f %%'%(np.std(np.array(G)/G0,ddof=1)*100)); [print(p[-5],'left after timing',e) for p,e in zip(q,E)]; S=np.sqrt((E**2).mean(0)); print('rms left',S,'\nassumed in the ten-chip score [.6 1.5 .5 2.5 1.5 1. .3 1.5] and 1 % gain\nSO_='+','.join('%.2f'%max(a,s) for a,s in zip((.6,1.5,.5,2.5,1.5,1.,.3,1.5),S)))
