# Is the first solution move Stockfish's clear first choice? sol.py part parts -> ids to reject
import sys,math
sys.path.insert(0,'pylib');import chess,chess.engine
D='puz2/';a,n=int(sys.argv[1]),int(sys.argv[2])
e=chess.engine.SimpleEngine.popen_uci('/usr/games/stockfish');e.configure({'Hash':64});k=0;bad=[]
for i,l in enumerate(open(D+'new2.txt')):
    if i%n!=a:continue
    x=l.split('|');b=chess.Board(x[4]);m=x[5].split(' ');b.push_uci(m[0]);k+=1;r=e.analyse(b,chess.engine.Limit(depth=15,time=1))
    if not r.get('pv') or r['pv'][0].uci()!=m[1]:bad.append(x[0])
open(D+f'rej{a}.txt','w').write('\n'.join(bad)+('\n' if bad else ''));e.quit();print('checked',k,'engine prefers something else',len(bad))
