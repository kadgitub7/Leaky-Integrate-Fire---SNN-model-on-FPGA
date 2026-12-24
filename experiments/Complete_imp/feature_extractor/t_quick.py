from t_fe import *; import time
t=time.time(); a,d=one((sys.argv[1],60,0,float(sys.argv[2]))); print(d.shape,d[-1,::2],d[-1,1::2],time.time()-t)
