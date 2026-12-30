"""the classifier in the corner of its front end: held voltages of the corner.py runs through the transistor classifier at the same corner and supplies. Doubtful beats are repeated with fine steps as in recheck.py. usage: clscor.py corner   -> results/clscor_<corner>.npz (finished beats are kept)"""
from clsfast import *; from recheck import dec_; import glob
VS=dict(tt=(.879,1.8),ss=(.830,1.71),ff=(.974,1.98),sf=(.871,1.8),fs=(.885,1.8))
if __name__=='__main__':
    co=sys.argv[1]; v9,va=VS[co]; f=f'{R_}/clscor_{co}'+os.environ.get('TAG','')+'.npz'; old=dict(np.load(f)) if os.path.exists(f) else None; have=set(old['key'].tolist()) if old else set(); V,lab,key=[],[],[]
    for q in sorted(glob.glob(f'{R_}/cor_*_{co}{os.environ.get('FE','')}.npz')):
        z=np.load(q); n=len(z['go'])
        if n!=len(z['lab']): print(os.path.basename(q),'captures',n,'beats',len(z['lab'])); 
        for b in range(n):
            i=int(np.argmin(abs(z['go'][b]-.12-z['r']))) if len(z['r']) else -1; k=f'{os.path.basename(q)[:-4]}:{b}'
            if k in have: continue
            V.append(held(z,b)); lab.append(int(z['lab'][i]) if i>=0 and abs(z['go'][b]-.12-z['r'][i])<.05 else -1); key.append(k)
    if not V: print(co,'nothing new'); sys.exit()
    kw=dict(v9=v9,va=va); I,y,E,ts,X,ys=batch(f'clscor_{co}'+os.environ.get('TAG',''),V,co,**kw); d=np.array([dec_(q) for q in y])
    for b in range(len(V)):
        if d[b]!=np.argmax(I[b]) or dec_(ys[b])!=d[b] or np.isnan(E[b]): r=batch(f'clscor_{co}_f'+os.environ.get('TAG',''),[V[b]],co,step='5n 14.5u 0 20n',rel='1e-4',**kw); o=d[b]; d[b]=dec_(r[1][0]); I[b],E[b],ts[b]=r[0][0],r[2][0],r[3][0]; print(key[b],'repeated:',o,'->',d[b],flush=True)
    new=dict(I=I,E=E,ts=ts,X=X,dec=d,lab=np.array(lab),key=np.array(key),V=np.array(V)); new={a:np.concatenate([old[a],b]) if old else b for a,b in new.items()}; np.savez(f,**new)
    for k,l,q,e,t,i in zip(*[new[a] for a in('key','lab','dec','E','ts','I')]): print(co,k,'annotated','NSVFQ'[l] if l>=0 else 'none','answer','NSVFQ'[q] if q>=0 else '-',f'{e:.2f} nJ, {t:.2f} us, currents uA',(i*1e6).round(1))
