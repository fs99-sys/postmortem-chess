# How much each played move gives up, by Stockfish. loss.py <pos file> <out> <min games> : multi-process, resumable, same scale as the app.
import sys,math,subprocess,os,time
from concurrent.futures import ThreadPoolExecutor
import threading
P,O,K=sys.argv[1],sys.argv[2],int(sys.argv[3]);D=int(os.environ.get('D','15'));LIM=int(os.environ.get('LIM','0'));W=int(os.environ.get('W','4'))
sq=lambda i:'abcdefgh'[i&7]+str((i>>3)+1)
def uci(m):return sq(m&63)+sq(m>>6&63)+['','n','b','r','q'][m>>12]
def ch(c):return 100/(1+math.exp(-.00368208*max(-1000,min(1000,c))))
def fl(c):return 100/(1+math.exp(-.0015*max(-1200,min(1200,c))))
def given(a,p):return max(0,ch(a)-ch(p),.6*(fl(a)-fl(p)))
R=[]
for l in open(P):
    path,mask,n,w,mv=l.rstrip('\n').split('|');n=int(n)
    if n<K:continue
    w=float(w);M=[]
    for m in mv.split():
        a,c,x=m.split(':')
        if float(x)/w>=.01 and int(c)>=3:M.append((uci(int(a)),float(x)/w))
    if M:R.append((path,mask,n,M[:12]))
R.sort(key=lambda r:-r[2])
if LIM:R=R[:LIM]
done={}
if os.path.exists(O):
    for l in open(O):p=l.rstrip('\n').split('|');done.setdefault(p[0],set()).update(m.split(':')[0] for m in p[5].split())
todo=[r for r in R if r[0] not in done or any(m not in done[r[0]] and m+'q' not in done[r[0]] and q>=.02 for m,q in r[3])];print(len(R),'positions',sum(len(r[3]) for r in R),'moves; to do',len(todo),flush=True)
loc=threading.local();lock=threading.Lock();out=open(O,'a')
import chess
def eng():
    if not hasattr(loc,'p'):
        loc.p=subprocess.Popen(['/usr/games/stockfish'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1);loc.p.stdin.write('uci\nsetoption name Hash value 64\n');loc.p.stdin.flush()
    return loc.p
def go(p,fen,k,only=''):
    p.stdin.write(f'setoption name MultiPV value {k}\nposition fen {fen}\ngo depth {D}{only}\n');p.stdin.flush();r={}
    while True:
        l=p.stdout.readline()
        if l.startswith('bestmove'):return r
        if ' multipv ' in l and ' pv ' in l and 'bound' not in l:
            t=l.split();i=t.index('score');c=int(t[i+2]);c=(1200 if c>0 else -1200) if t[i+1]=='mate' else c;r[int(t[t.index('multipv')+1])]=(t[t.index('pv')+1],c)
def one(r):
    path,mask,n,M=r;b=chess.Board()
    for x in path.split():b.push_san(x)
    u=[m for m,_ in M]
    # Taking en passant is legal by one order of moves and not by another; the same position then stands for both.
    for m in u:
        if not b.is_legal(chess.Move.from_uci(m)):b.ep_square=chess.parse_square(m[2:4])
    u=[m for m in u if b.is_legal(chess.Move.from_uci(m))]
    if not u:return
    p=eng();p.stdin.write('ucinewgame\n');fen=b.fen()
    a=go(p,fen,len(u),' searchmoves '+' '.join(u));S={m:c for m,c in a.values()};top=go(p,fen,1)[1];best=max(top[1],max(S.values()))
    s='|'.join([path,mask,str(n),top[0],str(best),' '.join(f'{m}:{q:.4f}:{given(best,S[m]):.1f}' for m,q in M if m in S)])
    with lock:out.write(s+'\n');out.flush()
t=time.time()
with ThreadPoolExecutor(W) as X:list(X.map(one,todo))
print('done',len(todo),round(time.time()-t),'s')
