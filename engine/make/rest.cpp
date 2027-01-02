// PGN on stdin. gx.txt: the games filt.cpp dropped because a rating was outside 1000-2000 (now 600-2700), same format.
// ev.txt: rapid games that carry Lichess's engine scores: whiteElo blackElo result evals ("#n" = mate, from White's side).
#include <cstdio>
#include <cstring>
#include <string>
#include <iostream>
using namespace std;
int main(){ios::sync_with_stdio(false);string l,ev,term;int we=0,be=0;bool bot=false;char r=0;long long all=0,kx=0,ke=0;FILE*o=fopen("lv/gx.txt","w"),*e=fopen("lv/ev.txt","w");
 auto val=[](const string&s){size_t a=s.find('"'),b=s.rfind('"');return s.substr(a+1,b-a-1);};
 while(getline(cin,l)){if(l.empty())continue;if(l[0]=='#'){fprintf(stderr,"%s all %lld extra %lld evals %lld\n",l.c_str(),all,kx,ke);continue;}
  if(l[0]=='['){if(!l.compare(0,7,"[Event ")){ev=val(l);we=be=0;bot=false;r=0;term="";}
   else if(!l.compare(0,10,"[WhiteElo "))we=atoi(val(l).c_str());else if(!l.compare(0,10,"[BlackElo "))be=atoi(val(l).c_str());
   else if(!l.compare(0,8,"[Result ")){string v=val(l);r=v=="1-0"?'w':v=="0-1"?'b':v=="1/2-1/2"?'d':0;}
   else if(!l.compare(0,12,"[WhiteTitle ")||!l.compare(0,12,"[BlackTitle ")){if(val(l)=="BOT")bot=true;}
   else if(!l.compare(0,13,"[Termination "))term=val(l);continue;}
  all++;if(bot||!r||ev.find("ullet")!=string::npos||(term!="Normal"&&term!="Time forfeit")||we<600||be<600||we>2700||be>2700)continue;
  char sp=ev.find("Blitz")!=string::npos?'z':ev.find("Rapid")!=string::npos?'r':ev.find("Classical")!=string::npos?'c':ev.find("Correspondence")!=string::npos?'p':0;if(!sp)continue;
  if(sp=='r'&&l.find("[%eval")!=string::npos){fprintf(e,"%d %d %c",we,be,r);size_t i=0;while((i=l.find("[%eval ",i))!=string::npos){i+=7;size_t j=l.find_first_of(",]",i);fputc(' ',e);fwrite(l.data()+i,1,j-i,e);}fputc('\n',e);ke++;}
  if(we>=1000&&we<=2000&&be>=1000&&be<=2000)continue;
  string m;int n=0;size_t i=0,L=l.size();while(i<L&&n<36){char c=l[i];if(c==' '){i++;continue;}if(c=='{'){i=l.find('}',i);if(i==string::npos)break;i++;continue;}size_t j=i;while(j<L&&l[j]!=' ')j++;
   if((c>='a'&&c<='h')||strchr("NBRQKO",c)){size_t z=j;while(z>i&&strchr("+#!?",l[z-1]))z--;m+=' ';m.append(l,i,z-i);n++;}i=j;}
  if(n<4)continue;kx++;fprintf(o,"%d %d %c %c%s\n",we,be,r,sp,m.c_str());}
 fclose(o);fclose(e);}
