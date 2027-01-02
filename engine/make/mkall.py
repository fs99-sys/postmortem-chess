# mkall.py <aggall out> <players.txt in> <out> <loss file>... : the table the app reads, from every game that reaches a position, by any order of moves.
# A line: position|games|move:share per mille at 1500:winning chances given up,...|one letter per level (1100 1900 2300) and move. Lines O (results) and S (starts) are kept as they are.
import sys,math,concurrent.futures as cf
S='/tmp/claude-0/s/488371266943/scratchpad/';sys.path.insert(0,S+'pylib')
import chess
exec(open(S+'lg/hash.py').read())
def imul(a,b):return (a*b)&0xffffffff
src=open(S+'lg/mk.py').read();i=src.index('def b36');j=src.index('out=[]');exec(src[i:j].replace("def hsh(s):raise NotImplementedError\n","").replace("exec(open('hash.py').read())\n",""))
MIN,LV,H,OUT,K=200,7,2,[0,4,6],15 # K: how many games' worth of trust the neighboring level gets
sq=lambda i:'abcdefgh'[i&7]+str((i>>3)+1)
code=lambda q:chr((lambda x:x+35+(x>=25))(min(87,round(87*math.sqrt(max(0,q))))))
def hp(p):return hsh(key(at(p)))
def main():
    A,IN,O,*F=sys.argv[1:];LS={};L=[];keep=[];old=set()
    for f in F:
        for l in open(f):p=l.rstrip('\n').split('|');L.append((p[0],p[5]))
    G=[l.rstrip('\n').split('|') for l in open(A)]
    with cf.ProcessPoolExecutor(2) as P:
        for (_,m),h in zip(L,P.map(hp,[p for p,_ in L],chunksize=2000)):
            d=LS.setdefault(h,{})
            for x in m.split():u,_,q=x.split(':');d.setdefault(u,float(q))
        GH=list(P.map(hp,[g[0] for g in G],chunksize=2000))
    for l in open(IN):
        l=l.rstrip('\n');p=l.split('|')
        if p[0] in 'OS':keep.append(l);continue
        old.add(p[0]);d=LS.setdefault(p[0],{})
        for x in p[2].split(','):u,_,q=x.split(':');d[u]=float(q) # these were checked again by hand where they looked wrong
    R=[];short=0
    for h,(path,n,w,mv) in zip(GH,G):
        n=int(n)
        if n<MIN and h not in old or h not in LS:continue
        W=[float(x) for x in w.split(',')];M={}
        for z in mv.split():a,c,x=z.split(':');a=int(a);M[sq(a&63)+sq(a>>6&63)+['','n','b','r','q'][a>>12]]=[float(y) for y in x.split(',')]
        B=[M[u][H]/W[H] if W[H] else 0 for u in M];U=list(M);r={H:B}
        for way in([3,4,5,6],[1,0]):
            pr=B
            for k in way:s=W[k];r[k]=pr=[(M[u][k]+K*y)/(s+K) for u,y in zip(U,pr)]
        I=[i for i,u in enumerate(U) if u in LS[h] and max(r[k][i] for k in(0,2,4,6))>=.005]
        gone=1-sum(B[i] for i in I);short+=gone>.1
        if not I or gone>.35:continue # too much of what people play has no verdict yet
        R.append(f"{h}|{n}|"+','.join(f'{U[i]}:{round(1000*B[i])}:{round(LS[h][U[i]])}' for i in I)+'|'+''.join(code(r[k][i]) for k in OUT for i in I))
    open(O,'w').write('\n'.join(keep+R)+'\n');print(len(R),'positions,',sum(len(x) for x in R)//1000,'KB; lines kept',len(keep),'; over 10% of the moves without a verdict:',short)
if __name__=='__main__':main()
