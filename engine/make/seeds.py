# Where each opening begins: its own moves, plus named lines that get there by another move order.
import sys,json
import chess
O=[o for o in json.load(open('ops.json')) if not o['vs']]
def keys(mv):
    b=chess.Board();r=[]
    for x in mv:b.push_san(x);r.append(b.board_fen()+str(b.turn)+b.castling_xfen())
    return r
out=[]
for o in O:
    S={keys(o['mv'])[-1]};out.append(f"{o['i']} "+' '.join(o['mv']));n=1
    if o['i']==10:
        for x in ['Nc6','e6','g6','a6','Nf6','b6','Qc7']:mv=['e4','c5','Nf3',x,'d4'];S.add(keys(mv)[-1]);n+=1;out.append(f"{o['i']} "+' '.join(mv))
    for name,mv in sorted(o['L'],key=lambda l:len(l[1].split())):
        mv=mv.split()
        if len(mv)<len(o['mv']):continue
        if mv[:len(o['mv'])]==o['mv']:continue
        K=keys(mv)
        if any(k in S for k in K):continue
        S.add(K[-1]);n+=1;out.append(f"{o['i']} "+' '.join(mv))
    print(o['i'],o['n'],n,end='; ')
open('seeds.txt','w').write('\n'.join(out).replace('+','').replace('#','')+'\n');print(len(out))
