#include "lp.hpp"
#include <iostream>
#include <string>
int main(){
 long long l,h;
 while(cin>>n>>l>>h){
  if(n<1||n>M)return 2;
  nv=3*n;
  Order o{};
  for(int d=0;d<3;d++){
   unsigned seen=0;
   for(int i=0;i<n;i++){
    int &l=o[d][i];
    if(!(cin>>l)||l<0||l>=n||(seen>>l&1))return 2;
    seen|=1u<<l;
   }
  }
  Basis b;b.init();Model p;p.target(h/1e10);full(p,o);
  // Put a strict logarithmic gap between neighbors and below the sentinel.
  if(n>=11) for(int i=0;i<nv;i++)p.r[i].rhs=log(.999999);

  if(b.solve(p,1e-13)!=-1)return 3;
  cout<<n<<'\n';
  for(int i=0;i<nv;i++){
   int q;
   for(q=1;q<10000;q++){
    bool ok=true;
    for(int j=0;j<nv;j++)if(abs(q*b.inv[i][j]-round(q*b.inv[i][j]))>1e-7)ok=false;
    if(ok)break;
   }
   if(q==10000)return 4;
   cout<<q;
   for(int j=0;j<nv;j++)if(abs(b.inv[i][j])>.00001 && (b.b[j].s||b.b[j].rhs!=0))
    cout<<" "<<b.b[j].h<<" "<<(b.b[j].s?int(b.b[j].s<0):2)<<" "<<lround((b.b[j].s?b.b[j].s:-1)*q*b.inv[i][j]);
   cout<<'\n';
  }
 }
}
