/* nichika の被験体(subjects.py)・ゲージ写像(rungs.py)・測定(measure.py)の C 移植。
   浮動小数点の演算順序を Python 版と同じにする(-ffp-contract=off、最適化は順序を変えない範囲)。
   Python 3.12 以降の組み込み sum() は補償つき加算(Neumaier)なので、sum() を使う箇所だけ同じ補償加算を使う。 */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MAXL 16
#define MAXW 128
typedef struct {int L; int sz[MAXL+1]; double *W[MAXL]; double *T[MAXL]; double *b[MAXL];} Net; /* W[o][i], T[i][o] */
typedef struct {int kind; int n1,n2; double A[20]; double *u1,*u2;} Kap; /* kind 0=なし 1=affine20 2=1層 3=2層。units は (w4,c4,v4) の並び */
static inline void cs(double*hi,double*lo,double x){double t=*hi+x; if(fabs(*hi)>=fabs(x)) *lo+=(*hi-t)+x; else *lo+=(x-t)+*hi; *hi=t;}
static inline double csd(double hi,double lo){ if(lo!=0.0 && isfinite(lo)) return hi+lo; return hi; }
static double sumsq4(const double*q){double h=0,l=0; for(int i=0;i<4;i++) cs(&h,&l,q[i]*q[i]); return csd(h,l);}
Net* net_new(int L,const int*sz){Net*n=calloc(1,sizeof(Net)); n->L=L; memcpy(n->sz,sz,(L+1)*sizeof(int)); for(int l=0;l<L;l++){size_t m=(size_t)sz[l]*sz[l+1]; n->W[l]=aligned_alloc(64,(m*8+63)/64*64); n->T[l]=aligned_alloc(64,(m*8+63)/64*64); n->b[l]=calloc(sz[l+1],8);} return n;}
void net_free(Net*n){for(int l=0;l<n->L;l++){free(n->W[l]);free(n->T[l]);free(n->b[l]);}free(n);}
static void retr(Net*n,int l){int ni=n->sz[l],no=n->sz[l+1]; for(int o=0;o<no;o++)for(int i=0;i<ni;i++)n->T[l][(size_t)i*no+o]=n->W[l][(size_t)o*ni+i];}
void net_set(Net*n,int l,const double*W,const double*b){memcpy(n->W[l],W,(size_t)n->sz[l]*n->sz[l+1]*8); memcpy(n->b[l],b,n->sz[l+1]*8); retr(n,l);}
void net_get(Net*n,int l,double*W,double*b){memcpy(W,n->W[l],(size_t)n->sz[l]*n->sz[l+1]*8); memcpy(b,n->b[l],n->sz[l+1]*8);}
static void fwd(const Net*n,const double*x,double act[MAXL+1][MAXW]){ memcpy(act[0],x,n->sz[0]*8);
  for(int l=0;l<n->L;l++){int ni=n->sz[l],no=n->sz[l+1]; double*restrict s=act[l+1]; const double*T=n->T[l]; memcpy(s,n->b[l],no*8);
    for(int i=0;i<ni;i++){double a=act[l][i]; const double*restrict t=T+(size_t)i*no; for(int o=0;o<no;o++) s[o]+=t[o]*a;}
    if(l<n->L-1) for(int o=0;o<no;o++) s[o]=tanh(s[o]); } }
/* trunc=1: 元の subjects.py と同じ(逆伝播の誤差を、1つ前の層の入力の長さで打ち切る)。trunc=0: 正しい勾配 */
void train(Net*n,const double*data,long steps,int batch,double lr,int trunc){ /* data: steps*batch*(8+4) */
  double *gw[MAXL],*gb[MAXL]; for(int l=0;l<n->L;l++){gw[l]=malloc((size_t)n->sz[l]*n->sz[l+1]*8);gb[l]=malloc(n->sz[l+1]*8);}
  static __thread double act[MAXL+1][MAXW]; double d[MAXW],nd[MAXW],lo[MAXW]; const int I=n->sz[0],O=n->sz[n->L];
  for(long s=0;s<steps;s++){ for(int l=0;l<n->L;l++){memset(gw[l],0,(size_t)n->sz[l]*n->sz[l+1]*8);memset(gb[l],0,n->sz[l+1]*8);}
    for(int k=0;k<batch;k++){ const double*x=data; const double*t=data+I; data+=I+O; fwd(n,x,act); for(int o=0;o<O;o++) d[o]=act[n->L][o]-t[o];
      for(int l=n->L-1;l>=0;l--){int ni=n->sz[l],no=n->sz[l+1]; const double*restrict a=act[l];
        for(int o=0;o<no;o++){ gb[l][o]+=d[o]/batch; double*restrict g=gw[l]+(size_t)o*ni; double dd=d[o]; for(int i=0;i<ni;i++) g[i]+=dd*a[i]/batch; }
        if(l>0){ for(int i=0;i<ni;i++){nd[i]=0;lo[i]=0;} for(int o=0;o<no;o++){const double*restrict w=n->W[l]+(size_t)o*ni; double dd=d[o]; for(int i=0;i<ni;i++){double v=w[i]*dd,h=nd[i],T=h+v; lo[i]+= fabs(h)>=fabs(v)? (h-T)+v : (v-T)+h; nd[i]=T;} }
          int keep=trunc&&n->sz[l-1]<ni? n->sz[l-1]:ni; for(int i=0;i<ni;i++){double v=csd(nd[i],lo[i]); d[i]= i<keep? v*(1.0-a[i]*a[i]) : 0.0;} } } }
    for(int l=0;l<n->L;l++){int ni=n->sz[l],no=n->sz[l+1]; for(int o=0;o<no;o++){ n->b[l][o]-=lr*gb[l][o]; double*restrict w=n->W[l]+(size_t)o*ni; const double*restrict g=gw[l]+(size_t)o*ni; for(int i=0;i<ni;i++) w[i]-=lr*g[i]; } retr(n,l);} }
  for(int l=0;l<n->L;l++){free(gw[l]);free(gb[l]);} }
static void qmul(const double*a,const double*b,double*r){ r[0]=a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3]; r[1]=a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2]; r[2]=a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1]; r[3]=a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0]; }
static void normq(double*q){double n=sqrt(sumsq4(q)); for(int i=0;i<4;i++) q[i]/=n;}
static double qdist(const double*a,const double*b){double d[4]; for(int i=0;i<4;i++) d[i]=a[i]-b[i]; return sqrt(sumsq4(d));}
Kap* kap_new(int kind,int n1,int n2,const double*A,const double*u1,const double*u2){Kap*k=calloc(1,sizeof(Kap)); k->kind=kind;k->n1=n1;k->n2=n2; if(kind==1)memcpy(k->A,A,160); if(n1){k->u1=malloc(n1*96);memcpy(k->u1,u1,n1*96);} if(n2){k->u2=malloc(n2*96);memcpy(k->u2,u2,n2*96);} return k;}
void kap_free(Kap*k){free(k->u1);free(k->u2);free(k);}
static void layer(const double*u,int n,double*q){double s[4]={0,0,0,0},t[4],r[4],o[4]; for(int j=0;j<n;j++){const double*w=u+12*j,*c=w+4,*v=w+8; qmul(w,q,t); for(int i=0;i<4;i++){r[i]=t[i]+c[i]; if(r[i]<0.0)r[i]=0.0;} qmul(v,r,o); for(int i=0;i<4;i++) s[i]+=o[i];} memcpy(q,s,32); normq(q);}
static void subj(const Net*n,const Kap*k,const double*x,double*out){ static __thread double act[MAXL+1][MAXW]; fwd(n,x,act); double*z=act[n->L]; double m=sqrt(sumsq4(z)); if(m<1e-12){out[0]=1;out[1]=out[2]=out[3]=0;} else for(int i=0;i<4;i++) out[i]=z[i]/m;
  if(!k||k->kind==0) return; if(k->kind==1){double r[4]; for(int i=0;i<4;i++) r[i]=k->A[4*i]*out[0]+k->A[4*i+1]*out[1]+k->A[4*i+2]*out[2]+k->A[4*i+3]*out[3]+k->A[16+i]; memcpy(out,r,32); normq(out);} else {layer(k->u1,k->n1,out); if(k->kind==3) layer(k->u2,k->n2,out);} }
void eval(const Net*n,const Kap*k,const double*X,long m,double*out){for(long i=0;i<m;i++) subj(n,k,X+8*i,out+4*i);}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b; return (x>y)-(x<y);}
static double med(double*v,int n){qsort(v,n,8,cmp); return n&1? v[n/2] : (v[n/2-1]+v[n/2])/2;}
static const double E[4]={1,0,0,0};
/* 1つの掃引角。base: f(x) を先に計算したもの。out: nontriv, consistency, hom の中央値(丸めなし) */
void measure_theta(const Net*n,const Kap*k,const double*xs,const double*finv,int nx,const double*gam,int ng,double*out){
  double*D=malloc((size_t)nx*32),*C=malloc((size_t)ng*32),*nt=malloc(ng*8),*cons=malloc(ng*8),*hom=malloc(ng*8),*tmp=malloc(nx*8),x[8],f[4];
  #define TR(g,dst) { double s[4]={0,0,0,0}; for(int j=0;j<nx;j++){ qmul(g,xs+8*j,x); memcpy(x+4,xs+8*j+4,32); subj(n,k,x,f); qmul(f,finv+4*j,D+4*j); for(int i=0;i<4;i++) s[i]+=D[4*j+i]; } memcpy(dst,s,32); normq(dst); }
  for(int g=0;g<ng;g++){ double*T=C+4*g; TR(gam+4*g,T); nt[g]=qdist(T,E); for(int j=0;j<nx;j++) tmp[j]=qdist(D+4*j,T); cons[g]=med(tmp,nx)/(qdist(T,E)+1e-9); }
  int np=0; for(int g=0;g+1<ng;g+=2){ double gh[4],T[4],p[4]; qmul(gam+4*g,gam+4*(g+1),gh); TR(gh,T); qmul(C+4*g,C+4*(g+1),p); hom[np++]=qdist(T,p)/(qdist(C+4*g,E)+qdist(C+4*(g+1),E)+1e-9); }
  out[0]=med(nt,ng); out[1]=med(cons,ng); out[2]=med(hom,np); free(D);free(C);free(nt);free(cons);free(hom);free(tmp); }
void base_inv(const Net*n,const Kap*k,const double*xs,int nx,double*finv){double f[4]; for(int j=0;j<nx;j++){subj(n,k,xs+8*j,f); double n2=sumsq4(f); finv[4*j]=f[0]/n2; for(int i=1;i<4;i++) finv[4*j+i]=-f[i]/n2;}}
