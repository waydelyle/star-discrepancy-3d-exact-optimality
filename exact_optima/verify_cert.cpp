// Iterative replay. No LP headers or producer state. Feed in arbitrary blocks.
#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <gmpxx.h>
#include <openssl/evp.h>
#include <zlib.h>
using namespace std;
namespace {
using U=unsigned __int128;
using Byte=unsigned char;
using Exps=array<int,30>;
void require(bool ok,const char* msg){if(!ok)throw runtime_error(msg);}
string dec(U u){return (u>=10?dec(u/10):"")+char('0'+u%10);}
uint64_t get64(const Byte *p){
 uint64_t x=0;
 for(int i=7;i>=0;i--)x=x*256+p[i];
 return x;
}
int number(string s){
 int v;
 auto [p,e]=from_chars(s.data(),s.data()+s.size(),v);
 require(e==errc{}&&p==s.data()+s.size(),"bad integer");return v;
}
struct Target{
 long p,q;
 Target(string s){
  mpq_class a(s,10);
  require(a.get_den()>0,"denominator");a.canonicalize();
  require(a>0&&a<1&&a.get_den()<=10000000000000000UL,"target range");
  p=a.get_num().get_si();q=a.get_den().get_si();
 }
};
struct Reader{
 int N,strict,sym;
 Target D,hi;
 bool lift;
 Exps root{};
 U fac[15]={1},coverage=0;
 int depth=0,seen[43]={},seq[42]={},length[3]={};
 unsigned masks[3][15]={};
 uint64_t nodes=0,duals=0,cuts=0,equal=0,crossings=0,bytes=0;
 int maxweight=0;
 bool started=false,done=false;
 Byte data[256];
 size_t have=0,need=24;
 EVP_MD_CTX *hash=EVP_MD_CTX_new();
 gzFile archive=nullptr;
 mpz_class left,right;
 Reader(int argc,char **v):N(number(v[1])),strict(number(v[3])),sym(number(v[4])),
 D(v[2]),hi(argc==8?v[6]:v[2]),lift(argc==8){
  require(N>=1&&N<=14&&(strict==0||strict==1)&&(sym==0||sym==1),"header parameters");
  for(int j=1;j<=N;j++)fac[j]=fac[j-1]*j;
  require(hash&&EVP_DigestInit_ex(hash,EVP_sha256(),nullptr)==1,"hash init");
  if(lift){
   require(strict&&U(D.p)*hi.q<U(hi.p)*D.q,"interval");
   string r=v[7];
   for(size_t i=0;i<r.size();){
    char c=r[i++];require(c=='C'||c=='O',"bad product");
    size_t end=r.find(',',i);
    int h=number(r.substr(i,end-i));require(h>=0&&h<=N,"bad factor");
    root[15*(c=='O')+h]++;
    if(end==string::npos)break;
    i=end+1;
   }
   require(compare(root,D)>0&&compare(root,hi)<0,"root not isolated");
  }
 }
 ~Reader(){EVP_MD_CTX_free(hash);}
 // Positive closed factors go on the left, positive open factors on the right.
 int compare(const Exps &e,const Target &t){
  left=right=1;int balance=0;
  for(int j=0;j<30;j++)if(int w=e[j]){
   bool open=j>=15;
   long h=(j%15)*t.q+(open?t.p:-t.p)*N;
   require(h>0,"nonpositive base");
   balance+=open?-w:w;
   mpz_class &v=open?right:left;
   while(w--)v*=h;
  }
  for(int j=0;j<abs(balance);j++)(balance>0?right:left)*=N*t.q;
  return cmp(left,right);
 }
 bool smaller(){
  array<int,3> axes={0,1,2};
  while(next_permutation(axes.begin(),axes.end())){
   int map[14]={},fresh=0;
   for(int j=0;j<depth;j++){
    int &value=map[seq[j-j%3+axes[j%3]]];
    if(!value)value=++fresh;
    if(value<seq[j]+1)return true;
    if(value>seq[j]+1)break;
   }
  }
  return false;
 }
 void dual(int k){
  int c[3][16]={};Exps powers{};
  for(int j=0;j<k;j++){
   int a=data[1+3*j],b=data[2+3*j],w=data[3+3*j],s=b>>4;
   int rank[]={a>>4,a&15,b&15};unsigned out=0;
   require(s<=1&&w>0,"sense or weight");maxweight=max(maxweight,w);
   for(int d=0;d<3;d++){
    int r=rank[d];require(r>=1&&r<=N+1,"rank");
    int high=max(0,N-r+s);require(high<=length[d],"unrevealed label");
    out|=masks[d][high];c[d][r]+=s?-w:w;
   }
   powers[s*15+N-popcount(out)]+=w;
  }
  for(auto &axis:c){
   int sum=0;
   for(int r=1;r<=N;r++){sum+=axis[r];require(sum>=0,"negative prefix");}
  }
  int cmp=compare(powers,hi);
  if(lift&&cmp<=0){
   require(powers==root,"unjustified crossing");crossings++;
  }else{
   require(strict?cmp>0:cmp>=0,"false product");equal+=cmp==0;
  }
  duals++;
 }
 bool descend(int first){
  int d=depth%3,m=length[d];
  for(int j=first;j<min(N,seen[depth]+1);j++){
   if(masks[d][m]&(1u<<j))continue;
   masks[d][m+1]=masks[d][m]|(1u<<j);
   length[d]++;
   seq[depth]=j;seen[depth+1]=max(seen[depth],j+1);depth++;
   return true;
  }
  return false;
 }
 void consume(){
  if(!started){
   require(!memcmp(data,"SD3P",4)&&data[4]==1&&data[5]==N&&
    get64(data+6)==D.p&&get64(data+14)==D.q&&data[22]==strict&&data[23]==sym,"header mismatch");
   started=true;return;
  }
  nodes++;
  if(data[0]==254){
   require(depth<3*N&&descend(0),"illegal branch");return;
  }
  if(data[0]==255){
   require(sym&&depth%3==0&&smaller(),"invalid symmetry");cuts++;
  }else dual(data[0]);
  U w=1;
  for(int m:length)w*=fac[N-m];
  coverage+=w/fac[N-seen[depth]];
  while(depth){
   depth--;length[depth%3]--;
   if(descend(seq[depth]+1))return;
  }
  done=true;
 }
 void feed(const Byte*p,size_t n){
  bytes+=n;
  require(EVP_DigestUpdate(hash,p,n)==1,"hash update");
  if(archive)require(gzwrite(archive,p,n)==int(n),"gzip write");
  while(n){
   require(!done,"trailing bytes");
   if(started&&!have){
    int tag=*p;require((tag>0&&tag<=3*N+1)||tag>=254,"term count");
    need=tag<254?1+3*tag:1;
   }
   size_t k=min(n,need-have);
   memcpy(data+have,p,k);have+=k;p+=k;n-=k;
   if(have==need){consume();have=0;}
  }
 }
 void finish(){
  require(started&&!have&&done&&coverage==fac[N]*fac[N],"incomplete coverage");
  if(lift)require(crossings>0,"missing root");
  unsigned char md[32];unsigned len;
  require(EVP_DigestFinal_ex(hash,md,&len)==1&&len==32,"hash final");
  printf("ACCEPT N=%d T=%ld/%ld strict=%d sym=%d nodes=%llu dual=%llu cuts=%llu equal=%llu crossings=%llu covered=%s maxweight=%d bytes=%llu sha256=",
   N,D.p,D.q,strict,sym,(unsigned long long)nodes,(unsigned long long)duals,(unsigned long long)cuts,(unsigned long long)equal,(unsigned long long)crossings,dec(coverage).c_str(),maxweight,(unsigned long long)bytes);
  for(unsigned char b:md)printf("%02x",b);
  puts("");require(fflush(stdout)==0,"log output");
 }
};
#ifdef STREAM
Reader *reader;
#endif
}
#ifdef STREAM
int generate(int,char**,void(*)(const unsigned char*,size_t));
#endif
int main(int argc,char**argv)try{
 require(argc==6||argc==8,"usage: N T strict sym file [hi product]");
 Reader r(argc,argv);
#ifdef STREAM
 reader=&r;
 if(strcmp(argv[5],"-")){
  r.archive=gzopen(argv[5],"wb6");require(r.archive,"open output");
 }
 argv[5]=getenv("CPU_LIMIT");
 int status=generate(argv[5]?6:5,argv,[](const Byte*p,size_t n){reader->feed(p,n);});
 if(r.archive)require(gzclose(r.archive)==Z_OK,"close output");
 require(!status,"producer failed");
#else
 // Exactly one gzip member or an uncompressed proof. Reject trailing padding.
 FILE *in=strcmp(argv[5],"-")?fopen(argv[5],"rb"):stdin;
 require(in,"open input");
 Byte buf[65536],out[65536];
 size_t got=fread(buf,1,sizeof buf,in);
 bool gzip=got>=2&&buf[0]==31&&buf[1]==139;
 z_stream z{};
 if(gzip)require(inflateInit2(&z,31)==Z_OK,"gzip init");
 bool end=false;
 while(got){
  require(!end,"trailing compressed bytes");
  if(!gzip)r.feed(buf,got);
  else{
   z.next_in=buf;z.avail_in=got;
   while(z.avail_in){
    z.next_out=out;z.avail_out=sizeof out;
    int status=inflate(&z,Z_NO_FLUSH);
    require(status==Z_OK||status==Z_STREAM_END,"corrupt gzip");
    r.feed(out,sizeof out-z.avail_out);
    if(status==Z_STREAM_END){
     require(z.avail_in==0,"trailing compressed bytes");
     end=true;break;
    }
   }
  }
  got=fread(buf,1,sizeof buf,in);
 }
 require(feof(in)&&!ferror(in)&&fclose(in)==0,"read failure");
 if(gzip)require(inflateEnd(&z)==Z_OK&&end,"truncated gzip");
#endif
 r.finish();return 0;
}catch(const exception &e){cerr<<"REJECT "<<e.what()<<'\n';return 1;}
