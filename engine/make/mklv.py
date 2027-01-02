# mklv.py <agglv stats> <agglv positions> <players.txt in> <out>: adds the other rating levels to the table the app reads.
# Every line keeps what it has (Lichess 1500). Added at the end, for 1100 1900 2300 (the levels between are close to a mix of their neighbors): O: games,wins,draws;...  S: positions,...  a position: one letter per level and move, the square root of its share (see played() in src.html).
import sys,collections,math
sys.path.insert(0,'/tmp/claude-0/s/488371266943/scratchpad/pylib')
import chess
exec(open('/tmp/claude-0/s/488371266943/scratchpad/lg/hash.py').read())
def imul(a,b):return (a*b)&0xffffffff
src=open('/tmp/claude-0/s/488371266943/scratchpad/lg/mk.py').read();i=src.index('def b36');j=src.index('out=[]');exec(src[i:j].replace("def hsh(s):raise NotImplementedError\n","").replace("exec(open('hash.py').read())\n",""))
AT=[1100,1300,1500,1700,1900,2100,2300];H=2;OUT=[0,4,6];K=15 # K: how many games' worth of trust the neighboring level gets
sq=lambda i:'abcdefgh'[i&7]+str((i>>3)+1)
O=collections.defaultdict(dict)
for l in open(sys.argv[1]):
    if l.startswith('OP'):_,a,k,n,ne,p,d,se=l.split();O[a][int(k)]=(round(float(ne)),round(1000*float(p)),round(1000*float(d)))
N={}
for l in open(sys.argv[2]):
    path,mask,n,w,mv=l.rstrip('\n').split('|');M={}
    for z in mv.split():
        a,c,x=z.split(':');a=int(a);M[sq(a&63)+sq(a>>6&63)+['','n','b','r','q'][a>>12]]=[float(y) for y in x.split(',')]
    N[hsh(key(at(path)))]=([float(y) for y in w.split(',')],M)
code=lambda q:chr((lambda x:x+35+(x>=25))(min(87,round(87*math.sqrt(max(0,q))))))
out=[];miss=0;mx={1:[],3:[],5:[]};lost=[[0,0] for _ in AT];kl=[[0,0,0] for _ in AT]
for l in open(sys.argv[3]).read().split('\n'):
    p=l.split('|')
    if p[0]=='O':out.append(l+'|'+';'.join(','.join(map(str,O[p[1]][k])) for k in OUT));continue
    if p[0]=='S':
        h=hsh(key(at(p[3])));w=N[h][0];out.append(l+'|'+','.join(str(round(w[k])) for k in OUT));continue
    if p[0] not in N:miss+=1;out.append(l);continue
    W,M=N[p[0]];L=[x.split(':') for x in p[2].split(',')];U=[x[0] for x in L];tot=sum(int(x[1]) for x in L);base=[int(x[1])/tot for x in L];R={H:base}
    for path in([3,4,5,6],[1,0]):
        pr=base
        for k in path:
            c=[M.get(u,[0]*7)[k] for u in U];s=sum(c);R[k]=pr=[(x+K*y)/(s+K) for x,y in zip(c,pr)]
    for k,(a,b) in{1:(0,2),3:(2,4),5:(4,6)}.items():
        if W[k]>=300:mx[k].append(max(abs(x-(y+z)/2) for x,y,z in zip(R[k],R[a],R[b])))
    for k in range(7):
        lost[k][0]+=W[k]-sum(M.get(u,[0]*7)[k] for u in U);lost[k][1]+=W[k]
        if k!=H:
            for u,a,b in zip(U,R[k],base):
                c=M.get(u,[0]*7)[k]
                if c:kl[k][0]+=c*math.log(a/b) if b else 0;kl[k][1]+=c
                kl[k][2]+=W[k]*0+c*0
    out.append(l+'|'+''.join(code(x) for k in OUT for x in R[k]))
open(sys.argv[4],'w').write('\n'.join(out));print('positions without new counts',miss,'size',round(sum(map(len,out))/1e6,2),'MB')
print('moves not listed, by level',[round(a/b,3) for a,b in lost]);print('gain over the 1500 table (nats a move)',[round(a/max(1,b),4) for a,b,_ in kl])

for k in mx:L=sorted(mx[k]);print('level',AT[k],'mixed instead of counted:',len(L),'positions with 300+ games, biggest error in a share: typical %.1f%%, 95th percentile %.1f%%'%(100*L[len(L)//2],100*L[len(L)*95//100]))
for k,(a,b) in{1:(0,2),3:(2,4),5:(4,6)}.items():D=sorted(abs(O[i][k][1]-(O[i][a][1]+O[i][b][1])/2)/10 for i in O);print('win %% at %d: mixed is off by %.1f points typically, %.1f at most'%(AT[k],D[len(D)//2],D[-1]))
