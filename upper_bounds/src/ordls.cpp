// Local search over rank orders. Every candidate order is scored by its exact fixed-order
// minimax value, computed by a warm-started dual simplex with full critical-grid pricing.
// x = -log(coordinate).  For a discrepancy level D and slack t:
//   closed box, count h:  x_a + x_b + x_c - t <= -log(h/n - D)
//   open box,   count h: -x_a - x_b - x_c - t <=  log(h/n + D)
// min t < 0  iff the order admits discrepancy below D.  A swap or cycle changes only
// right sides, so the incumbent basis stays dual feasible.
#include <algorithm>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>
#include <ctime>
using namespace std;
constexpr int NM=112, VM=3*NM+4;
int n,nv,dim;                      // nv = 3n coordinates, dim = nv+1 (slack last)
typedef unsigned __int128 B128;
static inline int pc(B128 a){return popcount(uint64_t(a))+popcount(uint64_t(a>>64));}
struct Row{int16_t a,b,c;int8_t s;int16_t p,q,r;int16_t h;double rhs;}; // s=1 closed,-1 open,0 order,2 floor on t
struct Order{int16_t pt[3][NM+2];B128 pre[3][NM+2];
  void seal(int d){pre[d][0]=0;for(int i=0;i<n;i++)pre[d][i+1]=pre[d][i]|((B128)1<<pt[d][i]);pre[d][n+1]=pre[d][n];}
  void seal(){for(int d=0;d<3;d++)seal(d);}
};
double RC[NM+2],RO[NM+2],curD;
void setD(double D){curD=D;for(int h=0;h<=n;h++){RC[h]=-log(max(1e-9,double(h)/n-D));RO[h]=log(double(h)/n+D);}}
static inline int cntOf(const Order&o,const Row&r){return pc(o.pre[0][r.p]&o.pre[1][r.q]&o.pre[2][r.r]);}
static inline double rhsOf(const Row&r){return r.s==1?RC[r.h]:r.s==-1?RO[r.h]:r.s==0?0.:1.;}
Row mk(const Order&o,int i,int j,int k,int s){ // i,j,k coordinate ranks (0..n-1), n = side one (open only)
  Row r;r.a=i<n?i:-1;r.b=j<n?n+j:-1;r.c=k<n?2*n+k:-1;r.s=s;int e=s==1;r.p=i+e;r.q=j+e;r.r=k+e;r.h=cntOf(o,r);r.rhs=rhsOf(r);return r;}
struct Tab{                        // inv = B^{-1}, stored by variable row
  Row b[VM];alignas(64) double inv[VM][VM];double x[VM+1],lam[VM];
};
int KT=1;double MG=getenv("MG")?atof(getenv("MG")):.3;long pivots=0,psum=0,solves=0,fullp=0,refac=0;
double eps_cost[VM];
struct LS{
  Order o;Tab T;vector<Row> pool;double D;
};
static inline double dotx(const Row&r,const double*x){
  if(r.s==0)return (r.b>=0?x[r.b]:0.)-x[r.a];
  if(r.s==2)return -x[nv];
  double v=(r.a>=0?x[r.a]:0)+(r.b>=0?x[r.b]:0)+(r.c>=0?x[r.c]:0);
  return r.s*v-x[nv];
}
void initTab(Tab&T){
  memset(&T,0,sizeof T);
  for(int i=0;i<nv;i++){Row r{};r.s=0;int d=i/n,k=i%n;(void)d;r.a=i;r.b=k+1<n?i+1:-1;r.c=-1;T.b[i]=r;}
  Row r{};r.s=2;r.a=r.b=r.c=-1;r.rhs=1.;T.b[nv]=r;
  // order rows: x[i+1]-x[i]<=0, last -x[n-1]<=0 : x_i = -(sum_{k>=i} row_k)
  for(int d=0;d<3;d++)for(int i=0;i<n;i++)for(int k=i;k<n;k++)T.inv[d*n+i][d*n+k]=-1;
  T.inv[nv][nv]=-1;
  for(int i=0;i<nv;i++)T.lam[i]=eps_cost[i];
  T.lam[nv]=1;
}
void recomputeX(Tab&T){for(int j=0;j<dim;j++){double v=0;for(int i=0;i<dim;i++)v+=T.inv[j][i]*T.b[i].rhs;T.x[j]=v;}}
bool refactor(Tab&T){            // Gauss-Jordan with partial pivoting
  refac++;static double A[VM][2*VM];
  for(int i=0;i<dim;i++){memset(A[i],0,sizeof(double)*2*dim);const Row&r=T.b[i];
    if(r.s==0){A[i][r.a]=-1;if(r.b>=0)A[i][r.b]=1;}else if(r.s==2)A[i][nv]=-1;
    else{if(r.a>=0)A[i][r.a]=r.s;if(r.b>=0)A[i][r.b]=r.s;if(r.c>=0)A[i][r.c]=r.s;A[i][nv]=-1;}
    A[i][dim+i]=1;}
  for(int c=0;c<dim;c++){int p=c;for(int i=c+1;i<dim;i++)if(fabs(A[i][c])>fabs(A[p][c]))p=i;
    if(fabs(A[p][c])<1e-9)return false;
    if(p!=c)for(int k=c;k<2*dim;k++)swap(A[p][k],A[c][k]);
    double f=1/A[c][c];for(int k=c;k<2*dim;k++)A[c][k]*=f;
    for(int i=0;i<dim;i++)if(i!=c&&A[i][c]!=0){double g=A[i][c];for(int k=c;k<2*dim;k++)A[i][k]-=g*A[c][k];}}
  for(int i=0;i<dim;i++)for(int k=0;k<dim;k++)T.inv[i][k]=A[i][dim+k];
  recomputeX(T);return true;}
// price every grid cell; append violated rows to pool. returns largest violation (count units)
double fullprice(const Order&o,const double*x,vector<Row>&pool,double tol,int cap){
  fullp++;
  static double X[3][NM+2];static double cnt[NM+2];static int rk[NM+2],rk0[NM+2];
  double E=exp(x[nv]);
  for(int d=0;d<3;d++){for(int i=0;i<n;i++)X[d][i]=exp(-x[d*n+i]);X[d][n]=1;}
  for(int i=0;i<n;i++){rk[o.pt[2][i]]=i;rk0[o.pt[0][i]]=i;}
  struct C{double e;int16_t i,j,k;int8_t s;};static vector<C> cand;cand.clear();
  const double nD=n*curD;double worst=0;
  for(int i=0;i<=n;i++){
    // open: count of points with ranks < i, < j, < k ; closed: <= 
    memset(cnt,0,sizeof cnt);   // cnt[k] = # with r0<i', r1<j', r2<k'
    for(int j=0;j<=n;j++){
      double v=n*X[0][i]*X[1][j]/E,m=0;const double*Z=X[2];
      for(int k=0;k<=n;k++){double e=v*Z[k]-cnt[k];m=e>m?e:m;}
      if(m>nD+tol){for(int k=0;k<=n;k++){double e=v*Z[k]-cnt[k];if(e>=m-1e-12){cand.push_back({e-nD,(int16_t)i,(int16_t)j,(int16_t)k,-1});break;}}}
      if(j<n){int q=o.pt[1][j];if(rk0[q]<i)for(int k=rk[q]+1;k<=n;k++)cnt[k]+=1;}
    }
    if(i<n){memset(cnt,0,sizeof cnt); // cnt[k] = # with r0<=i, r1<=j, r2<=k
      for(int j=0;j<n;j++){int q=o.pt[1][j];if(rk0[q]<=i)for(int k=rk[q];k<n;k++)cnt[k]+=1;
        double v=n*X[0][i]*X[1][j]*E,m=0;const double*Z=X[2];
        for(int k=0;k<n;k++){double e=cnt[k]-v*Z[k];m=e>m?e:m;}
        if(m>nD+tol)for(int k=0;k<n;k++){double e=cnt[k]-v*Z[k];if(e>=m-1e-12){cand.push_back({e-nD,(int16_t)i,(int16_t)j,(int16_t)k,1});break;}}
      }}
  }
  if((int)cand.size()>cap){nth_element(cand.begin(),cand.begin()+cap,cand.end(),[](auto&a,auto&b){return a.e>b.e;});cand.resize(cap);}
  for(auto&c:cand){worst=max(worst,c.e);pool.push_back(mk(o,c.i,c.j,c.k,c.s));}
  return worst;}
bool bad=false;
// dual simplex on pool + order rows. stops when slack value exceeds stop. returns final slack
double simplex(Tab&T,const vector<Row>&pool,double stop,double eps=1e-10,int itmax=60000){
  static double u[VM],w[VM];static const double Z[VM]={};
  auto column=[&](const Row&r,double*u){
    if(r.s==0){const double*A=T.inv[r.a];if(r.b>=0){const double*B=T.inv[r.b];for(int i=0;i<dim;i++)u[i]=B[i]-A[i];}else for(int i=0;i<dim;i++)u[i]=-A[i];}
    else{const double*A=r.a>=0?T.inv[r.a]:Z,*B=r.b>=0?T.inv[r.b]:Z,*C=r.c>=0?T.inv[r.c]:Z,*S=T.inv[nv];double s=r.s;
      for(int i=0;i<dim;i++)u[i]=s*(A[i]+B[i]+C[i])-S[i];}};
  struct Cd{double v;int id;};Cd top[128];                       // violated rows: id>=0 pool, <0 order row -1-id
  for(int it=0;it<itmax;it++){
    if(T.x[nv]>stop)return T.x[nv];
    int nt=0;auto push=[&](double v,int id){if(nt==KT&&v<=top[nt-1].v)return;int k=nt<KT?nt++:KT-1;while(k&&top[k-1].v<v){top[k]=top[k-1];k--;}top[k]={v,id};};
    for(int i=0;i<(int)pool.size();i++){double d=dotx(pool[i],T.x)-pool[i].rhs;if(d>eps)push(d,i);}
    for(int d=0;d<3;d++){const double*y=T.x+d*n;for(int i=0;i<n;i++){double v=(i+1<n?y[i+1]:0.)-y[i];if(v>eps)push(v,-1-(d*n+i));}}
    if(!nt)return T.x[nv];
    // among the most violated rows take the one with the largest objective gain
    double gain=-1,best=0,step=0;int l=-1;Row r{};
    for(int q=0;q<nt;q++){Row c{};if(top[q].id>=0)c=pool[top[q].id];else{int o=-1-top[q].id;c.s=0;c.a=o;c.b=o%n+1<n?o+1:-1;c.c=-1;c.rhs=0;}
      column(c,w);int lq=-1;double sq=1e100;for(int i=0;i<dim;i++)if(w[i]>1e-9&&T.lam[i]<sq*w[i]){sq=T.lam[i]/w[i];lq=i;}
      if(lq<0){bad=true;return 1e9;}
      if(sq<0)sq=0;if(sq*top[q].v>gain){gain=sq*top[q].v;best=top[q].v;step=sq;l=lq;r=c;memcpy(u,w,sizeof(double)*dim);}}
    pivots++;
    double sc=1/u[l];u[l]-=1;
    for(int i=0;i<dim;i++){T.lam[i]-=step*u[i];if(T.lam[i]<0)T.lam[i]=0;}
    T.lam[l]=step;
    for(int j=0;j<dim;j++){double t=T.inv[j][l]*sc;if(t==0)continue;T.x[j]-=best*t;double*I=T.inv[j];for(int i=0;i<dim;i++)I[i]-=t*u[i];I[l]=t;}
    T.b[l]=r;
  }
  bad=true;return 1e9;}
// slack at level curD for order o, warm basis T. >stop means the order cannot reach curD
double slack(const Order&o,Tab&T,vector<Row>&pool,double stop,double tol){
  solves++;double v;
  for(int r=0;r<2000;r++){v=simplex(T,pool,stop);if(v>stop)return v;
    if(fullprice(o,T.x,pool,tol,40)<=tol)return v;}
  bad=true;return 1e9;}
void relevel(LS&L,double D){setD(D);for(auto&r:L.pool)r.rhs=rhsOf(r);for(int i=0;i<dim;i++)L.T.b[i].rhs=rhsOf(L.T.b[i]);recomputeX(L.T);}
// exact fixed-order optimum by dual (Dinkelbach) iteration
double optimum(LS&L,double D0,double tol=2e-9){
  double D=D0;
  for(int it=0;it<60;it++){
    relevel(L,D);double v=slack(L.o,L.T,L.pool,1e8,tol);if(bad)return 9;
    // root in D of the current basis' slack: v(D) = sum inv[nv][i]*rhs_i(D)
    double E=D;
    for(int k=0;k<40;k++){double f=0,g=0;for(int i=0;i<dim;i++){const Row&r=L.T.b[i];double w=L.T.inv[nv][i];if(r.s==1){double y=max(1e-9,double(r.h)/n-E);f+=w*-log(y);g+=w/y;}else if(r.s==-1){double y=double(r.h)/n+E;f+=w*log(y);g+=w/y;}else if(r.s==2)f+=w;}
      if(!(g<-1e-9))break;double s=f/g;s=clamp(s,-.02,.02);E-=s;if(E<1e-4)E=1e-4;if(fabs(s)<1e-14)break;}
    if(fabs(E-D)<1e-12||(it>40&&fabs(E-D)<1e-10)){L.D=E;return E;}
    D=E;}
  bad=true;return 9;}
void trimPool(LS&L,double margin){ // keep rows near active at current x, refresh from full grid
  vector<Row> q;for(auto&r:L.pool)if((r.rhs-dotx(r,L.T.x))*n*exp(r.s==1?r.rhs*-1:r.rhs)<margin)q.push_back(r);
  sort(q.begin(),q.end(),[](auto&a,auto&b){return tie(a.p,a.q,a.r,a.s)<tie(b.p,b.q,b.r,b.s);});
  q.erase(unique(q.begin(),q.end(),[](auto&a,auto&b){return a.p==b.p&&a.q==b.q&&a.r==b.r&&a.s==b.s;}),q.end());L.pool.swap(q);}
void startLS(LS&L,double D0){L.pool.clear();initTab(L.T);setD(D0);L.pool.reserve(4000);
  optimum(L,D0);trimPool(L,MG);}
mt19937_64 rng;double U(){return (rng()>>11)*0x1p-53;}int R(int m){return int((__uint128_t(rng())*m)>>64);}
int geo(int lim){int k=1;while(k<lim&&U()<.55)k++;return k;}
struct Move{int kind,d,a,b,d2,a2,b2;};
const char*KN[]={"swap","insert","cycle3","dual_axis_swap","critical_swap","critical_insert"};
long tried[6],accd[6],impr[6];
bool propose(const LS&L,Order&o,Move&m){
  o=L.o;double u=U();m=Move{0,R(3),0,0,-1,0,0};auto&P=o.pt[m.d];
  if(u<.55){ // aim at a box carrying dual weight
    double tot=0;for(int i=0;i<dim;i++)if(abs(L.T.b[i].s)==1)tot+=max(0.,-L.T.inv[nv][i]);
    double z=U()*tot;const Row*r=nullptr;for(int i=0;i<dim;i++)if(abs(L.T.b[i].s)==1){z-=max(0.,-L.T.inv[nv][i]);r=&L.T.b[i];if(z<=0)break;}
    if(!r)return false;int c[3]={r->p,r->q,r->r};int d=m.d,B=(d+1)%3,C=(d+2)%3,g=c[d];if(g<1||g>=n)return false;
    B128 in=L.o.pre[B][min(c[B],n)]&L.o.pre[C][min(c[C],n)];
    // closed: move an inside point up past the limit, exchanging with an outside-in-other-axes point; open: reverse
    int lo[NM],hi[NM],nl=0,nh=0;bool wantIn=r->s==1;
    for(int i=g-1;i>=0&&nl<8;i--)if(bool((in>>P[i])&1)==wantIn)lo[nl++]=i;
    if(u<.40){for(int i=g;i<n&&nh<8;i++)if(bool((in>>P[i])&1)!=wantIn)hi[nh++]=i;
      if(!nl||!nh)return false;m.kind=4;m.a=lo[geo(nl)-1];m.b=hi[geo(nh)-1];swap(P[m.a],P[m.b]);}
    else{m.kind=5;if(U()<.5){if(!nl)return false;m.a=lo[geo(nl)-1];m.b=min(n-1,g-1+geo(5));if(m.b<g)m.b=g;}
      else{for(int i=g;i<n&&nh<8;i++)if(bool((in>>P[i])&1)!=wantIn)hi[nh++]=i;if(!nh)return false;m.a=hi[geo(nh)-1];m.b=max(0,g-geo(5));}
      if(m.a==m.b)return false;if(m.a<m.b)rotate(P+m.a,P+m.a+1,P+m.b+1);else rotate(P+m.b,P+m.a,P+m.a+1);}
  }else if(u<.75){m.kind=0;m.a=R(n);m.b=m.a+geo(8);if(m.b>=n)return false;swap(P[m.a],P[m.b]);}
  else if(u<.85){m.kind=1;m.a=R(n);m.b=m.a+(R(2)?1:-1)*(1+geo(6));if(m.b<0||m.b>=n)return false;if(m.a<m.b)rotate(P+m.a,P+m.a+1,P+m.b+1);else rotate(P+m.b,P+m.a,P+m.a+1);}
  else if(u<.90){m.kind=2;int a=R(n),b=a+geo(5),c=b+geo(5);if(c>=n)return false;m.a=a;m.b=b;m.a2=c;int16_t t=P[a];if(R(2)){P[a]=P[b];P[b]=P[c];P[c]=t;}else{P[a]=P[c];P[c]=P[b];P[b]=t;}}
  else{m.kind=3;m.a=R(n);m.b=m.a+geo(4);if(m.b>=n)return false;int pnt=P[m.a];swap(P[m.a],P[m.b]);
    m.d2=(m.d+1+R(2))%3;auto&Q=o.pt[m.d2];int k=0;while(Q[k]!=pnt)k++;m.a2=k;m.b2=k+(R(2)?1:-1)*geo(4);if(m.b2<0||m.b2>=n)return false;swap(Q[m.a2],Q[m.b2]);o.seal(m.d2);}
  o.seal(m.d);return true;}
void dump(FILE*f,const char*tag,const LS&L,double D0,long seed){ // D, tag, orders (points by rank), coordinates by rank
  fprintf(f,"%.17g %.17g %s %ld",L.D,D0,tag,seed);for(int d=0;d<3;d++)for(int i=0;i<n;i++)fprintf(f," %d",L.o.pt[d][i]);
  for(int d=0;d<3;d++)for(int i=0;i<n;i++)fprintf(f," %.17g",exp(-L.T.x[d*n+i]));fputs("\n",f);fflush(f);}
int main(int c,char**v){
  // ordls N seed seconds_per_start T0 T1 restarts out init  (init: tag + 3n ranks->points + optional floats ignored)
  if(c<9){fprintf(stderr,"ordls N seed sec T0 T1 reps out init [basis_out]\n");return 2;}
  n=atoi(v[1]);if(n<2||n>NM-2)return 2;nv=3*n;dim=nv+1;KT=n<=20?1:n<=32?4:n/5;long seed=atol(v[2]);rng.seed(seed);double sec=atof(v[3]),T0=atof(v[4]),T1=atof(v[5]);int reps=atoi(v[6]);
  for(int i=0;i<VM;i++)eps_cost[i]=1e-9*(1+U());
  FILE*f=fopen(v[8],"r");if(!f)return 3;vector<pair<string,Order>> init;char tg[256];
  while(fscanf(f,"%255s",tg)==1){Order o;for(int d=0;d<3;d++){B128 s=0;for(int i=0;i<n;i++){int p;if(fscanf(f,"%d",&p)!=1||p<0||p>=n)return 4;o.pt[d][i]=p;s|=(B128)1<<p;}if(pc(s)!=n)return 5;}o.seal();init.push_back({tg,o});}
  fclose(f);FILE*out=fopen(v[7],"a");if(!out)return 6;
  static LS L,Bst,Try;
  for(int rep=0;rep<reps;rep++)for(auto&[tag,o0]:init){
    L.o=o0;bad=false;startLS(L,1.6/n);if(bad){fprintf(stderr,"start failure %s\n",tag.c_str());return 7;}
    double D0=L.D;Bst=L;double c0=clock();long it=0,ac=0,fails=0;int since=0;
    if(sec>0)for(;;it++){
      double el=(clock()-c0)/CLOCKS_PER_SEC;if(el>sec)break;double fr=el/sec;double Tm=T0>0?T0*pow(T1/T0,fr):0; // temperature in count units
      Move m;if(!propose(L,Try.o,m))continue;tried[m.kind]++;
      double Dt=L.D-Tm/n*log(U()+1e-300);if(T0<=0)Dt=L.D+1e-12;
      // dual bound with the incumbent basis at level Dt
      setD(Dt);double lb=0;for(int i=0;i<dim;i++){const Row&r=L.T.b[i];double w=L.T.inv[nv][i];if(r.s==1||r.s==-1){Row q=r;q.h=cntOf(Try.o,q);lb+=w*rhsOf(q);}else if(r.s==2)lb+=w;}
      if(lb>1e-10)continue;
      memcpy(&Try.T,&L.T,offsetof(Tab,inv));for(int j=0;j<dim;j++)memcpy(Try.T.inv[j],L.T.inv[j],sizeof(double)*dim);memcpy(Try.T.lam,L.T.lam,sizeof Try.T.lam);
      Try.pool=L.pool;for(auto&r:Try.pool){r.h=cntOf(Try.o,r);r.rhs=rhsOf(r);}
      for(int i=0;i<dim;i++){Row&r=Try.T.b[i];if(abs(r.s)==1)r.h=cntOf(Try.o,r);r.rhs=rhsOf(r);}
      recomputeX(Try.T);bad=false;
      double s=slack(Try.o,Try.T,Try.pool,1e-10,1e-7);
      if(bad){fails++;bad=false;if(!refactor(L.T))startLS(L,L.D);continue;}
      if(s>1e-10)continue;
      optimum(Try,Dt);if(bad||Try.D>Dt+1e-8){fails++;bad=false;startLS(L,L.D);continue;}
      L.o=Try.o;L.D=Try.D;swap(L.pool,Try.pool);memcpy(&L.T,&Try.T,sizeof(Tab));accd[m.kind]++;ac++;
      trimPool(L,MG);psum+=L.pool.size();
      if(++since>=40){since=0;if(!refactor(L.T)){fails++;bad=false;startLS(L,L.D);}}
      if(L.D<Bst.D-1e-11){impr[m.kind]++;Bst.o=L.o;Bst.D=L.D;Bst.T=L.T;}
    }
    LS&F=Try;F.o=Bst.o;bad=false;startLS(F,Bst.D);if(bad){fprintf(stderr,"final failure\n");return 8;}
    if(fabs(F.D-Bst.D)>1e-8)fprintf(stderr,"note: cold re-solve %.12f vs warm %.12f\n",F.D,Bst.D);
    dump(out,tag.c_str(),F,D0,seed);
    if(c>9){FILE*g=fopen(v[9],"w");if(!g)return 6;for(int i=0;i<dim;i++){const Row&r=F.T.b[i];fprintf(g,"%d %d %d %d %d %d %d %d %.17g\n",r.s,r.a,r.b,r.c,r.p,r.q,r.r,r.h,-F.T.inv[nv][i]);}if(fclose(g))return 6;} // final basis
    fprintf(stderr,"N=%d %s start=%.9f best=%.9f it=%ld acc=%ld fail=%ld piv=%ld solves=%ld full=%ld refac=%ld pool=%ld\n",n,tag.c_str(),D0,F.D,it,ac,fails,pivots,solves,fullp,refac,ac?psum/ac:0);
  }
  for(int k=0;k<6;k++)fprintf(stderr,"%s tried=%ld acc=%ld improved=%ld\n",KN[k],tried[k],accd[k],impr[k]);
  fclose(out);return 0;}
