# After each GB: count, compare with the GB before, and fetch another only if the last one still helped. At most 5.
import os,time,subprocess,glob
F='https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst';prev=None;log=open('gb.log','a')
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
for k in range(1,6):
    if k>1:
        t=time.time()
        for z in range(8):
            have=os.path.getsize(f'c{k}.part') if os.path.exists(f'c{k}.part') else 0
            if have>=10**9:break
            a=(k-1)*10**9+have;subprocess.run(f'curl -sS -r {a}-{k*10**9-1} {F} >> c{k}.part',shell=True);time.sleep(3)
        if os.path.getsize(f'c{k}.part')!=10**9:say('GB',k,'incomplete',os.path.getsize(f'c{k}.part'));open('stop','w');break
        os.rename(f'c{k}.part',f'c{k}.zst');say(f'GB {k} downloaded in {(time.time()-t)/60:.0f} min')
    while not os.path.exists(f'g{k}.txt'):time.sleep(2)
    out=subprocess.run(['./agg','30','1',f'pos{k}.txt']+[f'g{i}.txt' for i in range(1,k+1)],capture_output=True,text=True).stdout.split('\n');open(f'a{k}.txt','w').write('\n'.join(out))
    h=out[0].split();cov=100*float(h[9]);ll=float(h[11]);O=[l.split() for l in out if l.startswith('OP')];rel=sum(1.96*float(o[5])<=.02 for o in O);win=[float(o[3]) for o in O]
    s=f'GB {k}: {h[1]} games kept, {h[3]} in a listed opening | positions with 30+ games {h[7]} | coverage {cov:.1f}% | by move {" ".join(h[13:])} | logloss {ll:.4f} | win rate within 2 points: {rel} of 59'
    if prev:s+=f' | gain {cov-prev[0]:+.1f} points, {rel-prev[1]:+d} openings, win rates moved {100*sum(abs(a-b) for a,b in zip(win,prev[2]))/59:.2f} points on average'
    say(s)
    if prev and cov-prev[0]<1.5 and rel-prev[1]<3:say('STOP: the last GB no longer helped enough');open('stop','w');break
    prev=(cov,rel,win)
else:say('STOP: reached the 5 GB limit')
