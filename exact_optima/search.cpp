#include "lp.hpp"
#include <fstream>
mt19937_64 gen;
double U(){return (gen()>>11)*0x1p-53;}
double targetD;
Model p;
double optimize(const Order &o,double upper,int loops){
 p.target(upper);full(p,o);
 Basis b;b.init();
 if(b.solve(p,1e-13)!=-1)return 1.;
 double lo=targetD-.02,hi=upper;
 for(int i=0;i<loops;i++){
  double d=(lo+hi)/2;p.update(d);b.init();
  if(b.solve(p,1e-13)==-1)hi=d;else lo=d;
 }
 return hi;
}
struct State{
 Order o;
 unsigned mask[3][M+1]={};
 double x[3][M+2]={};
 void init(){
  for(int a=0;a<3;a++){
   for(int i=0;i<n;i++){mask[a][i+1]=mask[a][i]|(1u<<o[a][i]);x[a][i+1]=(i+.5)/n;}
   x[a][n+1]=1;
  }
 }
 void flip(int a,int i,int j){
  unsigned change=(1u<<o[a][i-1])^(1u<<o[a][j-1]);
  for(int k=i;k<j;k++)mask[a][k]^=change;
  swap(o[a][i-1],o[a][j-1]);
 }
 double energy(int a,int l,int h,double cutoff){
  int b=(a+1)%3,c=(a+2)%3;double cost=0;
  for(int i=l;i<=h;i++)for(int j=0;j<=n;j++){
   unsigned t=mask[a][i]&mask[b][j];
   double low=n*x[a][i]*x[b][j],high=n*x[a][i+1]*x[b][j+1];
   for(int k=0;k<=n;k++){
    int count=popcount(t&mask[c][k]);
    double gap=max(0.,max(count-low*x[c][k],high*x[c][k+1]-count)-cutoff);
    cost+=gap*gap*gap*gap;
   }
  }
  return cost;
 }
 void anneal(int steps){
  int tabu[3][M+1][M+1]={};
  double cutoff=targetD*n-.03-.25*U();
  for(int it=1;it<=steps;it++){
   double f=double(it)/steps,T=.06*exp(-11*f);
   int a=gen()%3,i=1+gen()%n;
   if(gen()%100<52){
    int j=1+gen()%n;
    if(U()<.62)j=i+(gen()%2?1:-1);
    if(j<1||j>n||i==j)continue;
    if(i>j)swap(i,j);
    if(tabu[a][i][j]>it)continue;
    double old=energy(a,i,j-1,cutoff);flip(a,i,j);
    double delta=energy(a,i,j-1,cutoff)-old;
    if(delta>0&&U()>exp(-delta/T))flip(a,i,j);
    else tabu[a][i][j]=it+5+gen()%17;
   }else{
    double &v=x[a][i],old=v,w=v+(2*U()-1)*(.06+.8*(1-f)*(1-f))/n;
    if(w<=x[a][i-1]||w>=x[a][i+1])continue;
    double e=energy(a,i-1,i,cutoff);v=w;
    double delta=energy(a,i-1,i,cutoff)-e;
    if(delta>0&&U()>exp(-delta/T))v=old;
   }
  }
 }
};
int main(int argc,char**argv){
 if(argc!=6)return 2;
 n=atoi(argv[1]);if(n!=13)return 2;nv=3*n;targetD=.12948071;
 gen.seed(atoll(argv[2]));int restarts=atoi(argv[3]),steps=atoi(argv[4]);
 ifstream f(argv[5]);long long den,coords[M][3];f>>den;
 for(int i=0;i<n;i++)for(auto &v:coords[i])if(!(f>>v))return 3;
 Order seed{};
 for(int a=0;a<3;a++){
  iota(seed[a].begin(),seed[a].begin()+n,0);
  sort(seed[a].begin(),seed[a].begin()+n,[&](int i,int j){return coords[i][a]<coords[j][a];});
 }
 double best=1;int ties=0,better=0,proposals=0;
 for(int t=0;t<restarts && clock()/double(CLOCKS_PER_SEC)<70;t++){
  State s{};s.o=seed;
  if(t%3==1)for(auto &p:s.o)shuffle(p.begin(),p.begin()+n,gen);
  if(t%3==2)for(auto &p:s.o){
   int u=1+gen()%(n-1),v=gen()%n;while(gcd(u,n)!=1)u=1+gen()%(n-1);
   for(int i=0;i<n;i++)p[i]=(u*i+v)%n;
  }
  if(t%3==0&&t>0)for(int k=1+gen()%6;k;k--){auto &q=s.o[gen()%3];int i=gen()%n;swap(q[i],q[(i+1+gen()%3)%n]);}
  s.init();if(t>0)s.anneal(steps);
  double d=optimize(s.o,.35,11);
  for(int it=0;it<3*n;it++){
   auto q=s.o;int a=gen()%3,i=gen()%(n-1),j=it%4?i+1:int(gen()%n);
   if(i==j)continue;
   swap(q[a][i],q[a][j]);proposals++;
   double w=optimize(q,min(.35,d+1e-6),10);
   if(w<d){s.o=q;d=w;}
  }
  if(d<targetD+.0004||d<best){
   d=optimize(s.o,.35,39);
   if(d<targetD-1e-9)better++;
   if(abs(d-targetD)<1e-9)ties++;
   if(d<best){best=d;seed=s.o;printf("restart %d best %.13f",t,d);show(s.o);}
  }
 }
 printf("N=%d restarts=%d steps=%d LPswaps=%d solves=%lld pivots=%lld ties=%d better=%d cpu=%.3f\n",n,restarts,steps,proposals,solves,pivots,ties,better,clock()/double(CLOCKS_PER_SEC));
}
