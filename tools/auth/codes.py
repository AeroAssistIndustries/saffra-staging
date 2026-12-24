#!/usr/bin/env python3
"""Saffra authenticity codes.
  codes.py void --codes CODE [CODE ...]
  codes.py new --batch B01 --product her --lot 2701A --best-by 2028-12 --count 2500 --base https://DOMAIN/
Writes out/<batch>.csv (serial, code, url) for the seal printer and adds the batch to batches.json (upload that with the site).
A code is BATCH-SERIAL-SIGNATURE. The signature is an HMAC of batch+serial under the secret in secret.php,
so the site can tell a code we issued from one somebody made up, without storing every code."""
import argparse,hmac,hashlib,json,os,csv,secrets,sys
A='0123456789ABCDEFGHJKMNPQRSTVWXYZ'  # Crockford base32: no I, L, O, U
HERE=os.path.dirname(os.path.abspath(__file__))
def b32(n,ln): 
    s=''
    for _ in range(ln): s=A[n&31]+s; n>>=5
    return s
def key():
    p=os.path.join(HERE,'secret.php')   # a .php file, so a web server never sends its contents
    if not os.path.exists(p):
        open(p,'w').write("<?php return '"+secrets.token_hex(32)+"';\n"); os.chmod(p,0o600)
    return open(p).read().split("'")[1].encode()
def scramble(i,batch,k):   # serial order is hidden: a keyed permutation of 0..2^25-1
    h=int.from_bytes(hmac.new(k,('perm:'+batch).encode(),hashlib.sha256).digest()[:8],'big')
    mul=(h|1)&0x1FFFFFF; add=(h>>25)&0x1FFFFFF
    return (i*mul+add)&0x1FFFFFF
def sig(batch,ser,k):
    d=hmac.new(k,(batch+'-'+ser).encode(),hashlib.sha256).digest()
    return b32(int.from_bytes(d[:4],'big')>>2,6)
def code(batch,i,k):
    ser=b32(scramble(i,batch,k),5); return f'{batch}-{ser}-{sig(batch,ser,k)}'
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('cmd',choices=['new','void']); ap.add_argument('--batch'); ap.add_argument('--product',choices=['her','him']); ap.add_argument('--codes',nargs='*',default=[])
    ap.add_argument('--lot'); ap.add_argument('--best-by'); ap.add_argument('--count',type=int); ap.add_argument('--base'); ap.add_argument('--start',type=int,default=0)
    a=ap.parse_args()
    if a.cmd=='void':   # codes.py void --codes CODE CODE ...   (spoiled or unused seals stop verifying)
        vp=os.path.join(HERE,'voids.json'); V=json.load(open(vp)) if os.path.exists(vp) else []
        V=sorted(set(V)|{x.upper() for x in a.codes}); json.dump(V,open(vp,'w'),indent=1); print(len(V),'codes are void; upload voids.json'); sys.exit()
    for need in ('batch','product','lot','best_by','count','base'):
        if getattr(a,need) is None: sys.exit('--'+need.replace('_','-')+' is required')
    b=a.batch.upper()
    assert len(b)==3 and all(c in A for c in b),'batch id is 3 characters from '+A
    k=key(); bp=os.path.join(HERE,'batches.json'); B=json.load(open(bp)) if os.path.exists(bp) else {}
    if b in B and a.start==0: sys.exit(f'batch {b} already exists; use --start {B[b]["count"]} to add more')
    os.makedirs(os.path.join(HERE,'out'),exist_ok=True); base=a.base.rstrip('/')+'/'
    with open(os.path.join(HERE,'out',b+'.csv'),'a' if a.start else 'w',newline='') as f:
        w=csv.writer(f)
        if not a.start: w.writerow(['serial','code','url','product','lot','best_by'])
        for i in range(a.start,a.start+a.count):
            c=code(b,i,k); w.writerow([f'{b}-{i+1:06d}',c,f'{base}verify/?c={c}',a.product,a.lot,a.best_by])
    B[b]=dict(product=a.product,lot=a.lot,best_by=a.best_by,count=a.start+a.count); json.dump(B,open(bp,'w'),indent=1)
    print('wrote',a.count,'codes to out/'+b+'.csv')
