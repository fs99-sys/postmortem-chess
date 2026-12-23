def hsh(s):
    h=5381
    for c in s:h=((h*33)^ord(c))&0xffffffff
    return b36(h)
