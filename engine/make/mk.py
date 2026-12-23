# mk.py <agg out> <loss file> <out>: the compact table the app reads.
import sys,json,re
import chess
def b36(n):
    s=''
    while n:s='0123456789abcdefghijklmnopqrstuvwxyz'[n%36]+s;n//=36
    return s or '0'
def imul(a,b):return (a*b)&0xffffffff
def hsh(s):raise NotImplementedError
exec(open('hash.py').read())
def key(b):
    c=''.join(x for x,y in zip('KQkq',(chess.BB_H1,chess.BB_A1,chess.BB_H8,chess.BB_A8)) if b.castling_rights&y) or '-'
    return f"{b.board_fen()} {'w' if b.turn else 'b'} {c}"
def at(p):
    b=chess.Board()
    for x in p.split():b.push_san(x)
    return b
out=[]
for l in open(sys.argv[1]):
    if l.startswith('OP'):
        _,i,n,w,d,se,raw=l.split();out.append(f'O|{i}|{n}|{round(1000*float(w))}|{round(1000*float(d))}')
# shares from the newest counts, losses from the engine run (by path; the two list the same position the same way)
LS={}
for l in open(sys.argv[2]):
    p=l.rstrip('\n').split('|');LS.setdefault(p[0],{}).update({x.split(':')[0]:float(x.split(':')[2]) for x in p[5].split()})
sq=lambda i:'abcdefgh'[i&7]+str((i>>3)+1)
R={}
for l in open(sys.argv[4]):
    path,mask,n,w,mv=l.rstrip('\n').split('|')
    if path not in LS:continue
    b=at(path);w=float(w);M=[]
    for z in mv.split():
        a,c,x=z.split(':');a=int(a);u=sq(a&63)+sq(a>>6&63)+['','n','b','r','q'][a>>12]
        if u in LS[path] and float(x)/w>=.005:M.append((u,float(x)/w,LS[path][u]))
    if M:R[hsh(key(b))]=(int(n),M)
S={}
for l in open('seeds.txt'):
    i,mv=l.rstrip('\n').split(' ',1);h=hsh(key(at(mv)))
    if h in R:S.setdefault(i,[]).append((R[h][0],mv))
for i,L in S.items():
    for n,mv in L:out.append(f'S|{i}|{n}|{mv}')
for h,(n,M) in R.items():out.append(f"{h}|{n}|"+','.join(f'{u}:{round(1000*float(q))}:{round(float(x))}' for u,q,x in M))
open(sys.argv[3],'w').write('\n'.join(out));print(len(R),'positions',len(S),'openings with a start',round(sum(map(len,out))/1e6,2),'MB; missing',[i for i in range(59) if str(i) not in S])
