F=https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst; T=940000000
for z in 1 2 3 4 5 6 7 8; do h=$(stat -c %s c5.part); [ $h -ge $T ] && break; curl -sS -r $((4000000000+h))-$((4000000000+T-1)) $F >> c5.part; sleep 3; done
stat -c %s c5.part; mv c5.part c5.zst; mkdir -p re; cd re; for i in 1 2 3 4 5; do ln -sf ../c$i.zst; done; python3 ../feed.py 2>feed.err | ../filt 2>filt.log; tail -2 filt.log; cat feed.err
cmp g1.txt ../g1.txt && cmp g4.txt ../g4.txt && echo same-as-before; ls -la g5*; mv g5.txt ../g5.txt; rm -f g1.txt g2.txt g3.txt g4.txt; cd ..; ./agg 30 1 pos5.txt g1.txt g2.txt g3.txt g4.txt g5.txt > a5.txt; head -1 a5.txt; echo ready
