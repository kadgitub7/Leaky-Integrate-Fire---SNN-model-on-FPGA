/* SIMD kernel: K detector instances (columns of p, CK order) over one record. Same equations as ckt.sim.
   nz: optional additive input noise [mV], length nn. Returns number of events written to ot (time index, fractional) / oj. */
#include <math.h>
#include <xmmintrin.h>
#define K 32
#define L for(int j=0;j<K;j++)
typedef float V[K] __attribute__((aligned(64)));
static inline float th(float z){z=z>3?3:z;z=z<-3?-3:z;float q=z*z;return z*(27+q)/(27+9*q);}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
__declspec(dllexport) int simk(const float*x,int n,float dt,const float*pp,const float*nz,int nn,double*ot,int*oj,int cap){ _mm_setcsr(_mm_getcsr()|0x8040);
  V G,iD,phi,ip,a1,a2,sr,F,lk,a3,rn,a4,oc,ol,on,oh,k0,H,P,N,ph,Vt,ref,arm,sg,y,dp,go,fi,to,ac; int ne=0;
  L{const float*p=pp+j; float D=2*p[13*K]; G[j]=p[0];phi[j]=p[13*K];ip[j]=1/phi[j];iD[j]=1/D;a1[j]=dt*6.2831853f*p[K]*D;a2[j]=mn(dt/p[2*K],.9f)*D;
    sr[j]=p[3*K]*dt;F[j]=p[4*K];lk[j]=p[5*K]*dt;a3[j]=dt/p[6*K]*D;rn[j]=p[7*K]/dt;a4[j]=1-expf(-dt/p[8*K]);oc[j]=p[9*K];ol[j]=p[10*K];on[j]=p[11*K];oh[j]=p[12*K];k0[j]=p[14*K];to[j]=p[15*K]/dt;ac[j]=0;
    H[j]=P[j]=N[j]=ref[j]=arm[j]=sg[j]=dp[j]=0;ph[j]=60;Vt[j]=40;y[j]=x[0]*G[j];}
  float xo=x[0];
  for(int i=1;i<n;i++){ float xi=x[i]+(nn?nz[i%nn]:0),du=xi-xo; xo=xi; float any=0;
    #pragma GCC ivdep
    for(int j=0;j<K;j++){
      float h=H[j]; h+=du*G[j]-a1[j]*th((h-oh[j])*iD[j]); H[j]=h;
      float p=P[j]+a2[j]*th((h-P[j])*iD[j]); float q=N[j]+a2[j]*(th((on[j]-h)*iD[j])-th(N[j]*iD[j])); q=mx(mn(q,350),-350); P[j]=p;N[j]=q;
      float d=fabsf(p-q)*ip[j]; float e=1+d*.125f+d*d*.0078125f; e*=e;e*=e;e=1/(e*e);
      float E=mx(p,q)+phi[j]*(e*(6+e)/(6+4*e)-.6931f);
      float z=ph[j]; z+=mn(mx(E-z,0),sr[j]); z-=lk[j]*th((z-F[j])*iD[j]); ph[j]=z;
      float r=mx(ref[j]-1,0); ref[j]=r; float act=r<=0?1.f:0.f;
      float v=Vt[j]; v+=a3[j]*(k0[j]*th((z-v)*iD[j])-act*th(v*iD[j])); Vt[j]=v;
      y[j]+=a4[j]*(xi*G[j]-y[j]); float dn=xi*G[j]-y[j]+ol[j]; float s=dn>0?1.f:0.f; go[j]=dn;
      float a=arm[j]; ac[j]=a>0?ac[j]+1:0; float fire=a*((s!=sg[j]||ac[j]>=to[j])?1.f:0.f); fi[j]=fire; any+=fire;
      float nw=(1-a)*act*(E+oc[j]>v?1.f:0.f); sg[j]=nw>0?s:sg[j]; arm[j]=a+nw-fire; ref[j]=fire>0?rn[j]:r; }
    if(any>0) L if(fi[j]>0&&ne<cap){ot[ne]=(dp[j]>0)==(go[j]>0)?i:i-(1-fabsf(dp[j])/(fabsf(dp[j])+fabsf(go[j])+1e-12f));oj[ne++]=j;}
    L dp[j]=go[j];
  } return ne; }
