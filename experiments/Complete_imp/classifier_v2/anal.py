import sys; from t_full import *
np.set_printoptions(linewidth=170,suppress=True); g=weights()
v=lambda a:torch.tensor(a,dtype=torch.float32)
for tag in sys.argv[1:]:
    z=np.load(f'results/full_{tag}.npz'); 
    for k in range(len(z['y'])):
        s=z['S'][k]; vc=s[1]; h=s[13:77]-vc; rn=s[77:86]-vc; rp=s[86:95]-vc; X=np.r_[np.clip(z['x'][k],-4,4),4]*.0375
        I=sum(cell(v(q)[:,None],v(G)).sum(0) for q,G in ((X,g[0]),(-X,g[1]))).numpy(); Im=sum(cell(v(q)[:,None],v(G)).sum(0) for q,G in ((-rn*0+(-rn)*0+0*X+(-rn),g[0]),(-rp,g[1]))).numpy()   # with measured rows
        L2=lambda hh,b=.15:cell(v(np.r_[hh,b])[:,None],v(g[2])).sum(0).numpy()*1e6
        hi=lambda I:np.where(I>0,I*RF,I*RF*.02)
        print(tag,k,'row mV rp',((rp-X)*1e3).round(1),'rn',((rn+X)*1e3).round(1)); print('  hmax %.3f'%h.max(),'h err mV ideal rows: mean %.1f sd %.1f; with measured rows mean %.1f sd %.1f'%(*(lambda e:(e.mean()*1e3,e.std()*1e3))(h-hi(I)),*(lambda e:(e.mean()*1e3,e.std()*1e3))(h-hi(Im))),'| I',z['I'][k].round(1),'twin',z['ref'][k].round(1),'L2 of measured h',L2(h,rp[8]).round(1),'L2 of h from measured rows',L2(hi(Im)).round(1))
