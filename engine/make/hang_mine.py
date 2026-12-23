# Finds real slips that leave a pawn (any stage) or a piece in the opening to be taken, in games with engine scores.
# mine.py <zst> <skip games> <max games> <out>
import sys,io,re,math,random
sys.path.insert(0,'pylib')
import zstandard,chess
f,skip,mx,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
T=re.compile(r'(?:\d+\.+ )?([KQRBNa-hO][^ ]*) \{ \[%eval ([^\]]+)\]')
V={1:1,2:3,3:3,4:5,5:9,6:100}
def ch(c):return 100/(1+math.exp(-.00368208*max(-1000,min(1000,c))))
def cp(x):return (1000 if x[1]!='-' else -1000) if x[0]=='#' else int(float(x)*100)
def see(b,m):
    # material won by capture m, best play on that square
    q=m.to_square;v=V[b.piece_at(q).piece_type] if b.piece_at(q) else 1
    b.push(m);r=[x for x in b.legal_moves if x.to_square==q];g=0
    if r:g=max(0,see(b,min(r,key=lambda x:V[b.piece_at(x.from_square).piece_type])))
    b.pop();return v-g
r=io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(open(f,'rb')),errors='ignore')
n=kept=0;ev='';we=be=0;o=open(out,'w')
for l in r:
    if l.startswith('[Event '):ev=l;we=be=0
    elif l.startswith('[WhiteElo '):x=l[11:-3];we=int(x) if x.isdigit() else 0
    elif l.startswith('[BlackElo '):x=l[11:-3];be=int(x) if x.isdigit() else 0
    elif l.startswith('1. '):
        n+=1
        if n<=skip:continue
        if n>skip+mx:break
        if '%eval' not in l or 'ullet' in ev or not(1000<=we<=1900 and 1000<=be<=1900):continue
        M=T.findall(l);E=[20]+[cp(e) for _,e in M];C=[]
        for i in range(8,len(M)):
            s=1 if i%2==0 else -1;a,b=s*E[i],s*E[i+1];d=ch(a)-ch(b)
            if d>=9 and -250<=a<=350 and abs(b)<900:C.append(i)
        if not C:continue
        b=chess.Board();prev=None
        try:
            for i,(san,_) in enumerate(M):
                m=b.parse_san(san.rstrip('?!'))
                if i in C and not b.is_check() and prev:
                    fen0=prev[0];took=b.piece_at(m.to_square);op=len(b.pieces(1,1))>=0
                    b.push(m)
                    X=[(see(b,x),x) for x in b.legal_moves if b.is_capture(x) and not b.is_en_passant(x)]
                    X=[(g,x) for g,x in X if g>=1 and not(took and x.to_square==m.to_square)]
                    if X:
                        g,x=max(X,key=lambda z:z[0]);full=b.fullmove_number;big=len([p for p in b.piece_map().values() if p.piece_type in(2,3,4,5)])
                        ph='end' if big<=6 else 'open' if full<=10 else 'mid'
                        pt=b.piece_at(x.to_square).piece_type
                        if pt==1 or ph=='open':o.write('|'.join([ph,'pnbrq'[pt-1],str(we if i%2==0 else be),fen0,prev[1],m.uci(),str(g)])+'\n');kept+=1
                    b.pop()
                prev=(b.fen(),m.uci());b.push(m)
        except Exception:continue
print('games',n-skip,'candidates',kept)
