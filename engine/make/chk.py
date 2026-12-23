import sys,json,collections,random
import chess
O={o['i']:o for o in json.load(open('../ops.json')) if not o['vs']}
for l in open('a.txt'):
    if l[:3]=='OP ':
        _,i,n,w,d,se,raw=l.split();print(f"{O[int(i)]['n'][:28]}:{n}/{float(w):.3f}/±{float(se):.3f}",end='  ')
print()
P=[l.rstrip('\n').split('|') for l in open('pos.txt')];print(len(P));P.sort(key=lambda p:-int(p[2]))
def k(b):return (b.board_fen(),b.turn,b.castling_rights)
def at(p):
    b=chess.Board()
    for x in p.split():b.push_san(x)
    return b
random.seed(1);T=P[:3]+random.sample(P[:400],12);W={k(at(p[0])):[p,collections.Counter()] for p in T};S={k(at(' '.join(l.split()[1:]))) for l in open('seeds.txt')};N=60000
for li,l in enumerate(open('g1.txt'),1):
    if li>N:break
    if li%20==0:continue
    b=chess.Board();on=False
    for x in l.split()[4:28]:
        if k(b) in S:on=True
        m=b.parse_san(x)
        if on and k(b) in W:W[k(b)][1][m.from_square|m.to_square<<6]+=1
        b.push(m)
for p,c in W.values():
    f={int(a):int(n) for a,n,_ in (m.split(':') for m in p[4].split())};s=sum(c.values());print(p[0][:55].ljust(55),p[2],'| by hand',[(m,round(100*n/s)) for m,n in c.most_common(3)] if s else 0,'| counter',[(m,round(100*f.get(m,0)/int(p[2]))) for m,_ in c.most_common(3)])
