#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <random>
#include <vector>
#include <ctime>
using namespace std;
constexpr int M=14, V=3*M, S=V+1, H=2*(M+1)*(M+1)*(M+1)+3*M;
int n, nv;
long long solves,pivots;
struct Row{
 // x = -log(coord). closed sign +1, open -1. monotone x[b]<=x[a].
 int a,b,c,s,h;
 double rhs;
 double dot(const double*x)const{return s?s*(x[a]+x[b]+x[c]):x[b]-x[a];}
};
struct Model{
 int m;
 Row r[H];
 double rhs[2][M+1];
 void target(double D){
  for(int i=0;i<=n;i++){
   rhs[0][i]=-log(max(1e-100,double(i)/n-D));
   rhs[1][i]=log(double(i)/n+D);
  }
 }
 void begin(){
  m=0;
  for(int i=0;i<nv;i++)r[m++]={i,(i+1)%n?i+1:V,V,0,0,0};
 }
 void add(int i,int j,int k,int s,int h){
  r[m++]={i<n?i:V,j<n?j+n:V,k<n?k+2*n:V,s,h,rhs[s<0][h]};
 }
 void update(double D){
  target(D);
  for(int i=nv;i<m;i++)r[i].rhs=rhs[r[i].s<0][r[i].h];
 }
};
struct Basis{
 Row b[V];
 double inv[S][V],x[S],lambda[V],u[V];
 void init(int salt=0){
  memset(this,0,sizeof *this);
  for(int i=0;i<nv;i++){
   b[i]={i,V,V,0,0,0};inv[i][i]=-1;
   lambda[i]=1.+((i*1103515245u+12345u+salt*314159u)*2654435761u%100003)/100003.;
  }
 }
 // Dual simplex. Basis rows satisfy B*x=rhs, inv=B^{-1}.
 // If an incoming row has no positive coefficient in r*inv, return its ray.
 int solve(const Model& p,double eps=1e-10){
  ++solves;
  for(int iter=0;iter<500;iter++){
   int e=-1;
   double best=eps;
   for(int i=0;i<p.m;i++){
    auto &r=p.r[i];double d=r.dot(x)-r.rhs;
    if(d>best){e=i;best=d;}
   }
   if(e<0)return -1;
   ++pivots;
   auto &r=p.r[e];
   for(int i=0;i<nv;i++)
    u[i]=r.s?r.s*(inv[r.a][i]+inv[r.b][i]+inv[r.c][i]):inv[r.b][i]-inv[r.a][i];
   int l=-1;double step=1e100;
   for(int i=0;i<nv;i++)if(u[i]>1e-8 && lambda[i]<step*u[i]){step=lambda[i]/u[i];l=i;}
   if(l<0)return e;
   double scale=1/u[l];
   u[l]-=1;
   for(int i=0;i<nv;i++)lambda[i]-=step*u[i];
   lambda[l]=step;
   for(int j=0;j<nv;j++){
    double t=inv[j][l]*scale;
    if(t==0)continue;
    x[j]-=best*t;
    for(int i=0;i<nv;i++)inv[j][i]-=t*u[i];
    inv[j][l]=t;
   }
   b[l]=r;
  }
  return -2;
 }
};
using Order=array<array<int,M>,3>; // axis -> rank -> point label
void full(Model &p,const Order&o){
 unsigned mask[3][M+2]={},bit[3][M+1]={};
 for(int d=0;d<3;d++){
  for(int i=0;i<n;i++){
   bit[d][i]=1u<<o[d][i];mask[d][i+1]=mask[d][i]|bit[d][i];
  }
  mask[d][n+1]=mask[d][n];
 }
 p.begin();
 for(int i=0;i<=n;i++)for(int j=0;j<=n;j++){
  unsigned a=mask[0][i+1]&mask[1][j+1],b=mask[0][i]&mask[1][j];
  for(int k=0;k<=n;k++){
   unsigned c=a&mask[2][k+1],w=bit[0][i]|bit[1][j]|bit[2][k];
   if(i<n&&j<n&&k<n&&(c&w)==w)p.add(i,j,k,1,popcount(c));
   if((i==n||(bit[0][i]&mask[1][j]&mask[2][k])) &&
      (j==n||(bit[1][j]&mask[0][i]&mask[2][k])) &&
      (k==n||(bit[2][k]&b)))p.add(i,j,k,-1,popcount(b&mask[2][k]));
  }
 }
}
void show(const Order&o){
 for(int a=0;a<3;a++){printf(" ");for(int i=0;i<n;i++)printf(" %d",o[a][i]);}
 puts("");fflush(stdout);
}
