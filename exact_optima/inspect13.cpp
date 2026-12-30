#include "lp.hpp"
#include <iostream>
#include <iomanip>
int main(){
 n=13;nv=3*n;
 Order o{};
 for(auto &row:o)for(int i=0;i<n;i++)if(!(cin>>row[i])||row[i]<0||row[i]>=n)return 1;
 Model m;Basis b;double l=.1,h=.14;
 m.target(h);full(m,o);
 for(int step=0;step<48;step++){
  double mid=(l+h)/2;
  m.update(mid);b.init();
  if(b.solve(m,1e-14)==-1)h=mid;else l=mid;
 }
 cout<<setprecision(16)<<h<<'\n';
 m.update(l-1e-11);b.init();int ix=b.solve(m,1e-13);
 if(ix<0)return 2;
 auto row=[](Row r,double v){
  cout<<(r.s==1?"C":r.s==-1?"O":"M")<<r.h<<" "<<v<<" "<<r.a<<","<<r.b<<","<<r.c<<"\n";
 };
 row(m.r[ix],1);
 for(int i=0;i<nv;i++)if(b.u[i]<-1e-7)row(b.b[i],-b.u[i]);
}
