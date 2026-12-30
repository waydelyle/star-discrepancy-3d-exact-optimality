#include "lp.hpp"
#include <gmpxx.h>
#include <string>
#include <iostream>
using LL=long long;
Model p;
Basis stackB[3*M+1];
mpq_class D;
long num,den,base[2][M+1];
bool strict=true,sym=true;
LL nodes,prunes,skipped,unknown,failed,live[3*M+1],cuts[3*M+1];
using Wide=unsigned __int128;
Wide covered,fac[M+1];
string decimal128(Wide v){
 string s;
 do{s.push_back('0'+v%10);v/=10;}while(v);
 reverse(s.begin(),s.end());return s;
}
Order o{};
unsigned mask[3][M+1]; // labels in top n-i positions
int lo[3];
double start;
double budget;
struct Term{Row r;int w;};
Term terms[S];int nt;
bool exact(Basis &b,Row in){
 if(!in.s){/* monotonicity itself can enter */}
 for(int scale=1;scale<=200;scale++){
  nt=0;
  if(in.s)terms[nt++]={in,scale};
  bool ok=true;
  for(int i=0;i<nv;i++)if(b.b[i].s&&b.u[i]<-1e-7){
   double val=-b.u[i]*scale;
   if(!(val>=.5 && val<255.5)){ok=false;break;}
   int w=int(val+.5);
   if(abs(val-w)>1e-5){ok=false;break;}
   terms[nt++]={b.b[i],w};
  }
  if(!ok||!nt)continue;
  int coeff[S]={},count=0;
  for(int i=0;i<nt;i++){
   auto [r,w]=terms[i];int t=r.s*w;count+=t;
   coeff[r.a]+=t;coeff[r.b]+=t;coeff[r.c]+=t;
  }
  for(int a=0;a<3;a++){
   int v=0;for(int i=a*n;i<a*n+n;i++)if((v+=coeff[i])<0)return false;
  }
  mpz_class L=1,R=1;
  for(int i=0;i<nt;i++){
   auto [r,w]=terms[i];long h=base[r.s<0][r.h];if(h<=0)return false;
   for(int j=0;j<w;j++)(r.s>0?L:R)*=h;
  }
  for(int j=0;j<abs(count);j++)(count>0?R:L)*=den;
  return strict?L>R:L>=R;
 }
 return false;
}
bool prune(int depth){
 Basis &b=stackB[depth];
 if(depth)b=stackB[depth-1];else b.init();
 for(int trial=0;trial<3;trial++){
  if(trial)b.init(27*trial);
  int e=b.solve(p,1e-12);
  if(e==-1)return false;
  if(e>=0&&exact(b,p.r[e]))return true;
  failed++;
 }
 b.init();return false;
}
bool canonical(int levels){
 // o is a restricted growth string in descending layer order.
 for(int a=0;a<3;a++)for(int b=0;b<3;b++)if(a!=b&&(a||b!=1)){
  int map[M]={},s=0,perm[3]={a,b,3-a-b};
  bool done=false;
  for(int i=n-1;i>=n-levels&&!done;i--)for(int d=0;d<3;d++){
   int &u=map[o[perm[d]][i]];
   if(!u)u=++s;
   if(u<o[d][i]+1)return false;
   if(u>o[d][i]+1){done=true;break;}
  }
 }
 return true;
}
void extend(int a,int i){
 int b=(a+1)%3,c=(a+2)%3,t[3];t[a]=i;
 unsigned f=1u<<o[a][i],A=mask[a][i];
 for(int j=lo[b];j<=n;j++){
  unsigned B=mask[b][j],g=j==n?0u:1u<<o[b][j];
  if((B&f)||(A&g))continue;
  t[b]=j;
  for(int k=lo[c];k<=n;k++){
   unsigned C=mask[c][k],h=k==n?0u:1u<<o[c][k];
   if((C&(f|g))||((A|B)&h))continue;
   t[c]=k;
   int q=n-popcount(A|B|C);
   if(q+double(num)/den*n<1.00000001*n)p.add(t[0],t[1],t[2],-1,q);
  }
 }
 if(!i)return;
 t[a]=i-1;
 for(int j=max(0,lo[b]-1);j<n;j++){
  unsigned B=mask[b][j+1],g=j<lo[b]?0u:1u<<o[b][j];
  if(A&g)continue;
  t[b]=j;
  for(int k=max(0,lo[c]-1);k<n;k++){
   unsigned C=mask[c][k+1],h=k<lo[c]?0u:1u<<o[c][k];
   if((C&g)||((A|B)&h))continue;
   t[c]=k;
   int q=n-popcount(A|B|C);
   if(base[0][q]>0)p.add(t[0],t[1],t[2],1,q);
  }
 }
}
int rank_of(int idx){return idx==V?n+1:idx%n+1;}
using Sink=void(*)(const unsigned char*,size_t);
Sink sink;
unsigned char buffer[65536];
size_t pending;
void flush_block(){if(pending)sink(buffer,pending);pending=0;}
void byte_out(int b){
 buffer[pending++]=b;
 if(pending==sizeof buffer)flush_block();
}
void u64(uint64_t v){for(int i=0;i<8;i++,v>>=8)byte_out(v&255);}
void emit(){
 byte_out(nt);
 for(int i=0;i<nt;i++){
  auto [r,w]=terms[i];
  byte_out(16*rank_of(r.a)+rank_of(r.b));
  byte_out(16*(r.s<0)+rank_of(r.c));
  byte_out(w);
 }
}
void visit(int depth,int used){
 nodes++;
 if(nodes%1000000==0){fprintf(stderr,"%lld nodes time=%.3f coverage=%.8f\n",nodes,clock()/double(CLOCKS_PER_SEC)-start,double(covered)/(fac[n]*fac[n]));}
 if((nodes&4095)==0 && budget && clock()/double(CLOCKS_PER_SEC)-start>budget){
  fprintf(stderr,"INCOMPLETE cpu=%.4f nodes=%lld\n",clock()/double(CLOCKS_PER_SEC)-start,nodes);
  exit(3);
 }
 Wide weight=fac[lo[0]]*fac[lo[1]]*fac[lo[2]]/fac[n-used];
 if(sym&&depth%3==0&&!canonical(depth/3)){byte_out(255);skipped++;covered+=weight;return;}
 if(prune(depth)){emit();prunes++;cuts[depth]++;covered+=weight;return;}
 byte_out(254);live[depth]++;
 if(depth==3*n){
  fprintf(stderr,"OPEN");
  for(auto &row:o)for(int i=0;i<n;i++)fprintf(stderr," %d",row[i]);
  fprintf(stderr," cpu=%.4f\n",clock()/double(CLOCKS_PER_SEC)-start);exit(4);
 }
 int a=depth%3,i=--lo[a],old=p.m;
 for(int label=0;label<min(n,used+1);label++)if(!(mask[a][i+1]>>label&1)){
  mask[a][i]=mask[a][i+1]|(1u<<label);o[a][i]=label;
  extend(a,i);visit(depth+1,max(used,label+1));p.m=old;
 }
 lo[a]++;
}
int generate(int argc,char**argv,Sink dest){
 if(argc<5||argc>6)return 2;
 n=stoi(argv[1]);if(n<1||n>M)return 2;nv=3*n;
 D=mpq_class(argv[2]);if(D.get_den()<=0)return 2;
 D.canonicalize();
 if(D<=0||D>=1||D.get_den()>10000000000000000UL)return 2;
 if((string(argv[3])!="0"&&string(argv[3])!="1")||
    (string(argv[4])!="0"&&string(argv[4])!="1"))return 2;
 strict=atoi(argv[3]);sym=atoi(argv[4]);budget=argc>5?stod(argv[5]):0;
 den=D.get_den().get_si()*n;num=D.get_num().get_si()*n;
 for(int i=0;i<=n;i++){base[0][i]=i*(den/n)-num;base[1][i]=i*(den/n)+num;fac[i]=i?i*fac[i-1]:1;}
 p.target(D.get_d()-(strict?0:1e-10));p.begin();p.add(n-1,n-1,n-1,1,n);
 for(auto &i:lo)i=n;
 start=clock()/double(CLOCKS_PER_SEC);
 sink=dest;
 for(char c:string("SD3P"))byte_out(c);
 byte_out(1);byte_out(n);u64(num/n);u64(den/n);byte_out(strict);byte_out(sym);
 visit(0,0);
 flush_block();
 fprintf(stderr,"N=%d D=%s strict=%d sym=%d nodes=%lld prunes=%lld skips=%lld covered=%s/%s retries=%lld pivots=%lld cpu=%.4f\n",n,argv[2],strict,sym,nodes,prunes,skipped,decimal128(covered).c_str(),decimal128(fac[n]*fac[n]).c_str(),failed,pivots,clock()/double(CLOCKS_PER_SEC)-start);
 return covered!=fac[n]*fac[n];
}
#ifndef STREAM
int main(int argc,char**argv){
 int status=generate(argc,argv,[](const unsigned char* data,size_t len){
  if(fwrite(data,1,len,stdout)!=len)exit(2);
 });
 return fclose(stdout)?2:status;
}
#endif
