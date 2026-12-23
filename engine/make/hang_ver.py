# Keeps candidates where taking the pawn/piece is clearly best and the material stays won. ver.py <part> <parts> <per cell> <seconds> <out>
import sys,math,random,time,collections
sys.path.insert(0,'pylib')
import chess,chess.engine
part,parts,per,sec,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
V={1:1,2:3,3:3,4:5,5:9,6:0};D='puz2/'
def ch(c):return 100/(1+math.exp(-.00368208*max(-1000,min(1000,c))))
def sc(x,t):return ch(x['score'].pov(t).score(mate_score=100000))
def bal(b,t):return sum((1 if p.color==t else -1)*V[p.piece_type] for p in b.piece_map().values())
R=[l.rstrip('\n').split('|') for k in(0,1,2) for l in open(f'{D}m{k}.txt')];random.Random(5).shuffle(R)
G=collections.defaultdict(list)
for i,x in enumerate(R):G[x[0],x[1]].append(x)
Q=[];keys=sorted(G)
for i in range(max(map(len,G.values()))):
    for k in keys:
        if i<len(G[k]):Q.append(G[k][i])
Q=Q[part::parts];e=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish');e.configure({'Hash':64});t0=time.time();C=collections.Counter();why=collections.Counter();o=open(out,'w');n=0
for ph,p,elo,fen0,pm,m0,g in Q:
    if time.time()-t0>sec:break
    if C[ph,p]>=per:continue
    n+=1;b=chess.Board(fen0);b.push_uci(pm);me=b.turn
    m=chess.Move.from_uci(m0);b1=b.copy();b1.push(m);op=b1.turn
    q=e.analyse(b1,chess.engine.Limit(nodes=25000)).get('pv')
    if not q or not b1.piece_at(q[0].to_square) or 'pnbrq'[b1.piece_at(q[0].to_square).piece_type-1]!=p:why['quick look']+=1;continue
    a=e.analyse(b,chess.engine.Limit(depth=13))
    L=e.analyse(b1,chess.engine.Limit(depth=14),multipv=4);top=L[0]
    if not top.get('pv'):continue
    x=top['pv'][0];lost=b1.piece_at(x.to_square)
    if not lost or lost.color!=me or 'pnbrq'[lost.piece_type-1]!=p:why['other best move']+=1;continue
    if sc(a,me)-(100-sc(top,op))<10:why['small mistake']+=1;continue
    if b.piece_at(m.to_square) and x.to_square==m.to_square:why['trade']+=1;continue
    alt=[z for z in L[1:] if z['pv'][0].to_square!=x.to_square]
    if alt and sc(top,op)-sc(alt[0],op)<7:why['not the only good move']+=1;continue
    pv=top['pv'][:9];z=b1.copy();s=bal(b,op);bs=[]
    for y in pv:z.push(y);bs.append(bal(z,op)-s)
    if len(pv)<6 or min(bs[3],bs[5])<V[lost.piece_type] :why['taken back']+=1;continue
    C[ph,p]+=1;o.write('|'.join([ph,p,elo,fen0,pm,m0,' '.join(y.uci() for y in pv[:7])])+'\n');o.flush()
e.quit();print(part,'checked',n,'kept',sum(C.values()),dict(C),dict(why))
