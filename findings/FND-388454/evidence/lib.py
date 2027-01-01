import re,sys,importlib.util,html,struct,hashlib,json
PIN='/home/claude/hunt/pin/'
s=importlib.util.spec_from_file_location('ref',PIN+'bip-0340/reference.py');ref=importlib.util.module_from_spec(s);s.loader.exec_module(ref)
ns={k:v for k,v in vars(ref).items() if not k.startswith('__')}
ns['SECP256K1_ORDER']=ref.n
def cs(n): return bytes([n]) if n<253 else b'\xfd'+struct.pack('<H',n) if n<65536 else b'\xfe'+struct.pack('<I',n)
ns['ser_script']=lambda b: cs(len(b))+b
txt=open(PIN+'bip-0341.mediawiki').read()
for b in re.findall(r'<source lang="python">\n(.*?)</source>',txt,re.S): exec(compile(b,'bip341','exec'),ns)
# validator transcribed from L61-81
H=ref.tagged_hash
def validate(spk,wit):
    """returns ('key',sig)|('script',v,s,stack)| raises on fail"""
    q=spk[2:]; w=list(wit)
    if not w: raise Exception('empty')
    if len(w)>=2 and w[-1][:1]==b'\x50': w.pop()
    if len(w)==1: return ('key',w[0])
    c=w[-1];s=w[-2]
    if not(33<=len(c)<=33+32*128 and (len(c)-33)%32==0): raise Exception('control length')
    p=c[1:33];P=ref.lift_x(int.from_bytes(p,'big'))
    if P is None: raise Exception('P')
    v=c[0]&0xfe; k=H('TapLeaf',bytes([v])+cs(len(s))+s)
    for j in range((len(c)-33)//32):
        e=c[33+32*j:65+32*j]; k=H('TapBranch',k+e if k<e else e+k)
    t=int.from_bytes(H('TapTweak',p+k),'big')
    if t>=ref.n: raise Exception('t')
    Q=ref.point_add(P,ref.point_mul(ref.G,t))
    if q!=ref.bytes_from_int(Q[0]) or c[0]&1!=Q[1]%2: raise Exception('Q mismatch')
    return ('script',v,s,w[:-2])
