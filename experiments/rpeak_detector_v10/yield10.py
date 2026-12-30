"""detection yield of v10 with device mismatch: rpeak_detector_v9/17_yield_final.py (behavioural model, every beat of every record) with the offsets of the new low-threshold loads. The model itself, its gain and its floor (18 mV) are those of v9.
load mismatch: 15.6 mV um (0.011 x sqrt 2, sky130 lvt PFET) against 9.9 in v9; areas from build10.LOAD. usage: yield10.py v9|v10 chips [gain,floor]"""
import sys,os,math; A=sys.argv[1:]; H=os.path.dirname(os.path.abspath(__file__)); V9=os.path.join(H,'..','rpeak_detector_v9')
sys.path[:0]=[H,V9]; sys.argv=['x','1']; os.chdir(V9); import importlib; Y=importlib.import_module('17_yield_final'); m=Y.m; import build10, numpy as np
AL=15.6; ar=lambda x:build10.LOAD[x][0]*build10.LOAD[x][1]*build10.LOAD[x][2]*build10.LOAD[x][3]; o9=lambda an,ap:math.hypot(m.AN/math.sqrt(an),m.AP/math.sqrt(ap)); o10=lambda an,x:math.hypot(m.AN/math.sqrt(an),AL/math.sqrt(ar(x)))
R=dict(gate=o10(289,'XO9')/o9(289,289),avg=o10(576,'XO7')/o9(576,576),pm=max(o10(400,x) for x in('XO3','XO4'))/o9(400,320),hp=max(o10(400,x) for x in('XO1','XO2'))/o9(400,320))
if __name__=='__main__':
    if A[0]=='v10': Y.FIN=dict(oc=math.sqrt(Y.s**2/2*R['gate']**2+Y.s**2/4/2*R['avg']**2+2*Y.f**2/2),on=Y.h/2*2**.5*R['pm'],oh=Y.h/2*R['hp'])
    print(A[0],'offset ratios v10/v9',{k:round(v,2) for k,v in R.items()},'sigma mV',{k:round(v,2) for k,v in Y.FIN.items()},flush=True)
    s=open(os.path.join(V9,'17_yield_final.py')).read(); g=Y.__dict__; g['__name__']='__main__'; sys.argv=['x',A[1]]+A[2:]; b=s[s.index("if __name__=='__main__':"):].replace('workers=6',f"workers={os.environ.get('WK','3')}"); exec(b,g)
