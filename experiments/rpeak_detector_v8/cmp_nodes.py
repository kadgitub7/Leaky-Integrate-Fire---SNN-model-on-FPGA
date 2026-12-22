"""Node-by-node comparison of a transistor run (pickle) with the circuit-equation model on the same input."""
import sys,pickle,json; from ckt import *
def traces(v,dt,P):
    D=2*P['phi'];phi=P['phi'];t=lambda z:np.tanh(z);H=Pp=N=0.;ph=60.;V=40.;last=-1e9;arm=False;sg=0;y=v[0];o=[];tg=0
    for i in range(1,len(v)):
        T=i*dt;H+=v[i]-v[i-1]-dt*6.2832*P['f1']*D*t(H/D);Pp+=dt/P['t2']*D*t((H-Pp)/D);N+=dt/P['t2']*D*(t(-H/D)-t(N/D))
        E=max(Pp,N)+phi*np.log1p(np.exp(-abs(Pp-N)/phi))-.6931*phi; ph+=min(max(E-ph,0),P['SR']*dt)-P['LK']*dt*t((ph-P['F'])/D); r=T-last<P['refr']
        V+=dt/P['t3']*D*(P['k0']*t((ph-V)/D)-(0 if r else t(V/D))); y+=(1-math.exp(-dt/P['t4']))*(v[i]-y); s=v[i]>y
        if not arm and not r and E>V: arm=True;sg=s;tg=T
        elif arm and (s!=sg or T-tg>P['tto']): arm=False;last=T
        o.append((T,H,Pp,N,E,ph,V))
    return np.array(o).T
if __name__=='__main__':
    P=json.load(open('design_params.json'))
    for a in sys.argv[1:]:
        o=pickle.load(open(os.path.join(CACHE,a+'.pkl'),'rb')); t=o['t']; tt=np.arange(0,o['ecg_t'][-1],1/2880); v=np.interp(tt,o['ecg_t'],o['ecg']); b=traces(v,1/2880,P)
        S={'h':(o['h']-.42)*1e3,'p':(o['p']-.42)*1e3,'n':(o['n']-.42)*1e3,'e':(o['e']-o['e0'])*1e3,'ph':(o['ph']-np.median(o['e0']))*1e3,'vth':(o['vth']-np.median(o['e0']))*1e3}
        B=dict(zip(('h','p','n','e','ph','vth'),b[1:])); print(a,'[transistor | model] averaged over beats, mV')
        R=[x for x in o['ref'] if 2<x<o['ecg_t'][-1]-.6]
        pk=lambda t,y,x0,x1,f=max:np.mean([f(y[(t>x+x0)&(t<x+x1)]) for x in R])
        at=lambda t,y,d:np.mean([np.interp(x+d,t,y) for x in R])
        for k in ('h','p','n','e'): print('  %-4s QRS max %6.1f | %6.1f    T max %6.1f | %6.1f'%(k,pk(t,S[k],-.05,.05),pk(b[0],B[k],-.05,.05),pk(t,S[k],.2,.5),pk(b[0],B[k],.2,.5)))
        for k in ('ph','vth'): print('  %-4s at R-60ms %6.1f | %6.1f   R+50 %6.1f | %6.1f   R+220 %6.1f | %6.1f   R+380 %6.1f | %6.1f   R+600 %6.1f | %6.1f'%((k,)+sum([(at(t,S[k],d),at(b[0],B[k],d)) for d in (-.06,.05,.22,.38,.6)],())))
        print('  T margin (vth-e) min per beat: %.1f | %.1f'%(np.mean([min((S['vth']-S['e'])[(t>x+.23)&(t<x+.5)]) for x in R]),np.mean([min((B['vth']-B['e'])[(b[0]>x+.23)&(b[0]<x+.5)]) for x in R])))
