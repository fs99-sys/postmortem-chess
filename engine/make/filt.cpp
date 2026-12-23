// PGN on stdin -> one line per kept game in g<k>.txt: whiteElo blackElo result speed moves (first 36 half-moves). "#SNAP k" lines end a chunk.
#include <cstdio>
#include <cstring>
#include <string>
#include <iostream>
using namespace std;
int main(){ios::sync_with_stdio(false);string l,ev,term;int we=0,be=0,k=1;bool bot=false;char r=0;long long all=0,kept=0,bul=0,rng=0,oth=0;FILE*o=fopen("g1.tmp","w");
 auto val=[](const string&s){size_t a=s.find('"'),b=s.rfind('"');return s.substr(a+1,b-a-1);};
 while(getline(cin,l)){if(l.rfind("#SNAP",0)==0){fclose(o);string a="g"+to_string(k)+".tmp",b="g"+to_string(k)+".txt";rename(a.c_str(),b.c_str());fprintf(stderr,"GB %d: %lld games read so far, kept %lld | bullet %lld, rating outside 1000-2000 %lld, other %lld\n",k,all,kept,bul,rng,oth);k++;o=fopen(("g"+to_string(k)+".tmp").c_str(),"w");continue;}
  if(l.empty())continue;
  if(l[0]=='['){if(!l.compare(0,7,"[Event ")){ev=val(l);we=be=0;bot=false;r=0;term="";}
   else if(!l.compare(0,10,"[WhiteElo "))we=atoi(val(l).c_str());else if(!l.compare(0,10,"[BlackElo "))be=atoi(val(l).c_str());
   else if(!l.compare(0,8,"[Result ")){string v=val(l);r=v=="1-0"?'w':v=="0-1"?'b':v=="1/2-1/2"?'d':0;}
   else if(!l.compare(0,12,"[WhiteTitle ")||!l.compare(0,12,"[BlackTitle ")){if(val(l)=="BOT")bot=true;}
   else if(!l.compare(0,13,"[Termination "))term=val(l);continue;}
  all++;if(ev.find("ullet")!=string::npos){bul++;continue;}if(we<1000||we>2000||be<1000||be>2000){rng++;continue;}
  char sp=ev.find("Blitz")!=string::npos?'z':ev.find("Rapid")!=string::npos?'r':ev.find("Classical")!=string::npos?'c':ev.find("Correspondence")!=string::npos?'p':0;
  if(!sp||bot||!r||(term!="Normal"&&term!="Time forfeit")){oth++;continue;}
  string m;int n=0;size_t i=0,L=l.size();while(i<L&&n<36){char c=l[i];if(c==' '){i++;continue;}if(c=='{'){i=l.find('}',i);if(i==string::npos)break;i++;continue;}size_t j=i;while(j<L&&l[j]!=' ')j++;
   if((c>='a'&&c<='h')||strchr("NBRQKO",c)){size_t e=j;while(e>i&&strchr("+#!?",l[e-1]))e--;m+=' ';m.append(l,i,e-i);n++;}i=j;}
  if(n<4){oth++;continue;}kept++;fprintf(o,"%d %d %c %c%s\n",we,be,r,sp,m.c_str());}
 fclose(o);}
