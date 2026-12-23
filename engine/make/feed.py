# Decompresses c1.zst, c2.zst... as one stream, waiting for each; ends when a file called stop appears.
import sys,os,time
import zstandard
d=zstandard.ZstdDecompressor().decompressobj();o=sys.stdout.buffer;tail=b''
for k in range(1,6):
    while not os.path.exists(f'c{k}.zst'):
        if os.path.exists('stop'):sys.exit()
        time.sleep(1)
    with open(f'c{k}.zst','rb') as f:
        while b:=f.read(1<<20):
            while b:
                x=d.decompress(b);b=b''
                if d.eof:b=d.unused_data;d=zstandard.ZstdDecompressor().decompressobj()
                x=tail+x;i=x.rfind(b'\n')+1;o.write(x[:i]);tail=x[i:]
    o.write(b'#SNAP %d\n'%k);o.flush()
