# Joins everything into puzzles.txt: old lines keep their place and get tags; new ones are appended with the opponent's last move. "write" saves.
import sys,re,json,collections,random
sys.path.insert(0,'pylib');import chess
D='puz2/';F='/home/user/postmortem/engine/puzzles.txt';random.seed(4)
L=open(F).read().rstrip('\n').split('\n');T=json.load(open(D+'tags.json'));assert len(L)==len(T)
out=[]
for l,t in zip(L,T):
    p=(l.split('|')+['']*6)[:6];out.append('|'.join(p+t))
have={l.split('|')[3] for l in L};bad=set(l.strip() for l in open(D+'reject.txt')) if len(sys.argv)>2 else set()
G={};why=collections.Counter()
for l in open(D+'games.ndjson'):x=json.loads(l);G[x['id']]=x
new=[]
for l in open(D+'new2.txt'):
    x=l.rstrip('\n').split('|');pid,k,_,rt,fen,mv,url,pc,ph=x;g=G.get(re.search(r'lichess\.org/(?:game/)?(\w{8})',url)[1])
    if mv in have or pid in bad:why['dropped']+=1;continue
    if not g or g.get('variant')!='standard' or 'initialFen' in g:why['no game']+=1;continue
    b=chess.Board();hit=None;w=fen.split(' ')
    for s in g['moves'].split(' '):
        pf=b.fen();m=b.push_san(s);z=b.fen().split(' ')
        if z[:3]==w[:3] and z[5]==w[5]:hit=(pf,m.uci());break
    if not hit:why['no position']+=1;continue
    q=chess.Board(hit[0]);q.push_uci(hit[1])
    for u in mv.split(' '):assert chess.Move.from_uci(u) in q.legal_moves;q.push_uci(u)
    new.append((pid,'|'.join([rt,k,hit[0],mv,'',hit[1],pc,ph])))
W=[l.rstrip('\n').split('|') for k in(0,1,2) for l in open(D+f'w{k}.txt')];random.shuffle(W);C=collections.Counter();cap={'p':190,'b':90,'n':90}
for ph,p,elo,fen,pm,m0,pv in W:
    if C[ph,p]>=cap.get(p,40):continue
    q=chess.Board(fen);q.push_uci(pm);mv=(m0+' '+pv).split(' ')[:6];key=' '.join(mv)
    if key in have:continue
    have.add(key);
    for u in mv:assert chess.Move.from_uci(u) in q.legal_moves;q.push_uci(u)
    C[ph,p]+=1;new.append(('m','|'.join([elo,'hang',fen,key,'',pm,p,ph])))
print('old',len(out),'new',len(new),dict(why),dict(C))
if len(sys.argv)>1 and sys.argv[1]=='write':open(F,'w').write('\n'.join(out+[x[1] for x in new])+'\n');print('written')
