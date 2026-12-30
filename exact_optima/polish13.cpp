#include "lp.hpp"
#include <iostream>
#include <iomanip>
int main(){
 n=13;nv=3*n;
 Order o{};
 for(auto &row:o)for(int i=0;i<n;i++)if(!(std::cin>>row[i])||row[i]<0||row[i]>=n)return 1;
 Model m;Basis b;double l=.1,h=.14;
 m.target(h);full(m,o);
 for(int step=0;step<48;step++){
  double mid=(l+h)/2;
  m.update(mid);b.init();
  if(b.solve(m,1e-14)==-1)h=mid;else l=mid;
 }
 m.update(h+2e-15);b.init();if(b.solve(m,1e-14)!=-1)return 2;
 constexpr long long Q=10000000000000000LL;
 cout<<Q<<'\n';
 for(int label=0;label<n;label++){
  for(int a=0;a<3;a++)for(int i=0;i<n;i++)if(o[a][i]==label){
   cout<<clamp(llround(exp(-b.x[a*n+i])*Q),1LL,Q-1)<<(a==2?'\n':' ');
  }
 }
}
