import os,sys,numpy as np
d=np.loadtxt(os.environ['TEMP']+f'/clf2/conv_{sys.argv[1]}.txt',skiprows=1); T=d[-1,0]; print('out vb f1 f2 q su iload k2 iin')
for x in np.r_[.005,.02,.05,.1,.2,np.linspace(.3,T,10)]: print(f'{x:.3f}',*[f'{np.interp(x,d[:,0],d[:,j])*(1e9 if j in (7,9) else 1):.3f}' for j in range(1,10)])
