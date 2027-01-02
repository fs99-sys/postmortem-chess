// aggall <K> <posfile> g1.txt ... : what players do in every position that at least K games reach, by any order of moves, from move 1 on.
// One line per position: path|games|weight per level|move:games:weight per level ...
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <unordered_map>
#include <map>
#include <fstream>
#include <sstream>
#include <iostream>
#include <algorithm>
#include <random>
#include <thread>
#include <atomic>
#include <mutex>
using namespace std;typedef unsigned long long U;
U Z[13][64],ZT,ZC[4];int idx(char p){const char*s="PNBRQKpnbrqk";return strchr(s,p)-s;}
struct B{char b[64];bool w;int c;int ep;};// a1=0; c bits KQkq
void init(B&x){const char*r="RNBQKBNR";memset(x.b,0,64);for(int i=0;i<8;i++){x.b[i]=r[i];x.b[8+i]='P';x.b[48+i]='p';x.b[56+i]=r[i]+32;}x.w=true;x.c=15;x.ep=-1;}
U hk(const B&x){U h=x.w?0:ZT;for(int i=0;i<64;i++)if(x.b[i])h^=Z[idx(x.b[i])][i];for(int i=0;i<4;i++)if(x.c>>i&1)h^=ZC[i];return h;}
bool ray(const B&x,int f,int t){int dx=(t&7)-(f&7),dy=(t>>3)-(f>>3),sx=(dx>0)-(dx<0),sy=(dy>0)-(dy<0);int q=f+sx+8*sy;while(q!=t){if(x.b[q])return false;q+=sx+8*sy;}return true;}
bool hits(const B&x,int f,int t){char p=x.b[f];int dx=abs((t&7)-(f&7)),dy=abs((t>>3)-(f>>3));switch(p|32){case 'n':return dx*dy==2;case 'k':return max(dx,dy)==1;case 'b':return dx==dy&&dx&&ray(x,f,t);case 'r':return (!dx!=!dy)&&ray(x,f,t);case 'q':return (dx==dy||!dx||!dy)&&(dx||dy)&&ray(x,f,t);case 'p':return dx==1&&(t>>3)-(f>>3)==(p=='P'?1:-1);}return false;}
bool safe(const B&x,bool w){int k=-1;for(int i=0;i<64;i++)if(x.b[i]==(w?'K':'k'))k=i;for(int i=0;i<64;i++)if(x.b[i]&&(x.b[i]<'a')!=w&&hits(x,i,k))return false;return true;}
B mk(B x,int f,int t,char pr){char p=x.b[f];int ep=x.ep;x.ep=-1;if((p|32)=='p'){if(t==ep&&!x.b[t]&&((f^t)&7))x.b[t+(x.w?-8:8)]=0;if(abs(t-f)==16)x.ep=(t+f)/2;}
 if((p|32)=='k'&&abs((t&7)-(f&7))==2){int y=f&56;if((t&7)==6){x.b[y+5]=x.b[y+7];x.b[y+7]=0;}else{x.b[y+3]=x.b[y];x.b[y]=0;}}
 x.b[t]=pr?(x.w?pr:pr+32):p;x.b[f]=0;auto cl=[&](int q){if(q==4)x.c&=~3;if(q==7)x.c&=~1;if(q==0)x.c&=~2;if(q==60)x.c&=~12;if(q==63)x.c&=~4;if(q==56)x.c&=~8;};cl(f);cl(t);x.w=!x.w;return x;}
// SAN -> packed move; -1 when it cannot be played
int san(const B&x,const string&s,B&o){if(s[0]=='O'){int f=x.w?4:60,t=s.size()>3?f-2:f+2;o=mk(x,f,t,0);return f|t<<6;}
 size_t n=s.size();char pr=0;if(n>2&&s[n-2]=='='){pr=s[n-1];n-=2;}if(n<2)return -1;int t=(s[n-2]-'a')+8*(s[n-1]-'1');if(t<0||t>63)return -1;char P='P';size_t i=0;if(s[0]<'a'){P=s[0];i=1;}int df=-1,dr=-1;for(;i<n-2;i++){char c=s[i];if(c>='a'&&c<='h')df=c-'a';else if(c>='1'&&c<='8')dr=c-'1';}
 char me=x.w?P:P+32;bool cap=x.b[t]||(P=='P'&&df>=0);
 for(int f=0;f<64;f++){if(x.b[f]!=me||(df>=0&&(f&7)!=df)||(dr>=0&&(f>>3)!=dr))continue;bool ok;if(P=='P'&&!cap){int d=x.w?8:-8;ok=f+d==t||((f>>3)==(x.w?1:6)&&f+2*d==t&&!x.b[f+d]);}else ok=hits(x,f,t);if(!ok)continue;B y=mk(x,f,t,pr);if(!safe(y,x.w))continue;o=y;return f|t<<6|(pr?(string("NBRQ").find(pr)+1)<<12:0);}
 return -1;}

const int LV=7;const double AT[LV]={1100,1300,1500,1700,1900,2100,2300};struct Mv{int n=0;float w[LV]={};};struct Nd{int n=0;float w[LV]={};string path;vector<pair<int,Mv>>mv;};
int main(int c,char**v){int K=atoi(v[1]);mt19937_64 R(5);for(auto&a:Z)for(U&q:a)q=R();ZT=R();for(U&q:ZC)q=R();
 static float TW[4000][LV];for(int e=0;e<4000;e++)for(int k=0;k<LV;k++)TW[e][k]=exp(-(e-AT[k])*(e-AT[k])/(2*200.*200.));
 // pass 1: a 32-bit-indexed counter per position; a clash can only let an extra position into pass 2, where it is counted exactly
 const U SZ=1ULL<<32;atomic<unsigned char>*A=(atomic<unsigned char>*)calloc(SZ,1);const int SH=64;static unordered_map<U,Nd>P[SH];static mutex M[SH];atomic<long long>games{0},bad{0};
 for(int pass=0;pass<2;pass++){vector<thread>T;atomic<int>nx{3};for(int w=0;w<4;w++)T.emplace_back([&]{for(int a;(a=nx++)<c;){FILE*f=fopen(v[a],"r");char L[600];while(fgets(L,600,f)){int we,be,off;char r,sp;if(sscanf(L,"%d %d %c %c%n",&we,&be,&r,&sp,&off)<4||we>3999||be>3999)continue;if(!pass)games++;
   B x;init(x);char*sv;string path;for(char*t=strtok_r(L+off," \n",&sv);t;t=strtok_r(0," \n",&sv)){U h=hk(x);B y;if(!pass){auto&q=A[h&(SZ-1)];if(q.load(memory_order_relaxed)<255)q.fetch_add(1,memory_order_relaxed);}int m=san(x,t,y);if(m<0){bad++;break;}
    if(pass&&A[h&(SZ-1)]>=min(K,200)){int s=h>>58;lock_guard<mutex>g(M[s]);Nd&d=P[s][h];if(!d.n)d.path=path;d.n++;Mv*e=0;for(auto&z:d.mv)if(z.first==m)e=&z.second;if(!e){d.mv.push_back({m,Mv()});e=&d.mv.back().second;}e->n++;float*q=TW[x.w?we:be];for(int k=0;k<LV;k++)d.w[k]+=q[k],e->w[k]+=q[k];}
    if(pass){if(!path.empty())path+=' ';path+=t;}x=y;}}fclose(f);}});for(auto&t:T)t.join();}
 FILE*o=fopen(v[2],"w");long long n=0,N[6]={};int TH[6]={50,100,200,300,500,1000};for(auto&Q:P)for(auto&e:Q){Nd&d=e.second;if(d.n<K)continue;n++;for(int k=0;k<6;k++)N[k]+=d.n>=TH[k];sort(d.mv.begin(),d.mv.end(),[](auto&a,auto&b){return a.second.n>b.second.n;});
  fprintf(o,"%s|%d|",d.path.c_str(),d.n);for(int k=0;k<LV;k++)fprintf(o,k?",%.2f":"%.2f",d.w[k]);fputc('|',o);bool z=0;for(auto&m:d.mv){fprintf(o,z?" %d:%d:":"%d:%d:",m.first,m.second.n);z=1;for(int k=0;k<LV;k++)fprintf(o,k?",%.2f":"%.2f",m.second.w[k]);}fputc('\n',o);}fclose(o);
 printf("games %lld bad %lld positions %lld; with 50/100/200/300/500/1000+ games:",(long long)games,(long long)bad,n);for(auto x:N)printf(" %lld",x);puts("");}
