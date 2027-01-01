from lib import *
n_=ns
out,tp,ts,sk,ss,pg=[ns[x] for x in('taproot_output_script','taproot_tweak_pubkey','taproot_tweak_seckey','taproot_sign_key','taproot_sign_script','pubkey_gen')]
def tr(l,f):
    try: r=f(); print(l,'->',r if not isinstance(r,(list,tuple,bytes)) else str(r)[:160])
    except BaseException as e: print(l,'-> RAISES',type(e).__name__,str(e)[:80])
# vectors
d=json.load(open(PIN+'bip-0341/wallet-test-vectors.json'))
def conv(t):
    if t is None:return None
    return [conv(x) for x in t] if isinstance(t,list) else (t['leafVersion'],bytes.fromhex(t['script']))
ok=0
def leaves(t): return [] if t is None else sum((leaves(x) for x in t),[]) if isinstance(t,list) else [t]
for c in d['scriptPubKey']:
    pk=bytes.fromhex(c['given']['internalPubkey']);t=conv(c['given']['scriptTree'])
    spk=out(pk,t);assert spk.hex()==c['expected']['scriptPubKey']
    for i,cb in enumerate(c['expected'].get('scriptPathControlBlocks',[])):
        w=ss(pk,t,i,[]);assert w[1].hex()==cb;validate(spk,w);ok+=1
print('scriptPubKey vectors ok, control blocks',ok)
# SigMsg from text
import io
k=d['keyPathSpending'][0];raw=bytes.fromhex(k['given']['rawUnsignedTx']);f=io.BytesIO(raw)
def rc(f):
    b=f.read(1)[0];return b if b<253 else struct.unpack('<H',f.read(2))[0]
ver=f.read(4);ins=[(f.read(36),f.read(rc(f)),f.read(4)) for _ in range(rc(f))];outs=[f.read(8)+(lambda n:cs(n)+f.read(n))(rc(f)) for _ in range(rc(f))];lt=f.read(4)
ut=[(bytes.fromhex(u['scriptPubKey']),struct.pack('<q',u['amountSats'])) for u in k['given']['utxosSpent']]
S=lambda b:hashlib.sha256(b).digest()
def sigmsg(ht,ext,i,annex=None,chk=True):
    assert ht in(0,1,2,3,0x81,0x82,0x83)
    if ht&3==3 and i>=len(outs): raise Exception('single')
    m=bytes([ht])+ver+lt
    if ht&0x80!=0x80: m+=S(b''.join(x[0] for x in ins))+S(b''.join(u[1] for u in ut))+S(b''.join(cs(len(u[0]))+u[0] for u in ut))+S(b''.join(x[2] for x in ins))
    if ht&3 not in(2,3): m+=S(b''.join(outs))
    m+=bytes([ext*2+(annex is not None)])
    if ht&0x80: m+=ins[i][0]+ut[i][1]+cs(len(ut[i][0]))+ut[i][0]+ins[i][2]
    else: m+=struct.pack('<I',i)
    if annex is not None: m+=S(cs(len(annex))+annex)
    if ht&3==3: m+=S(outs[i])
    return m
for a in(None,b'\x50'):
  for ht in(0,1,2,3,0x81,0x82,0x83):
    L=len(sigmsg(ht,0,0,a));F=174-(ht>>7)*49-(ht&3==2)*32+(a is not None)*32
    assert L==F; print(hex(ht),a,L,end='; ')
print()
for c in k['inputSpending']:
    g=c['given'];i=g['txinIndex'];m=b'\0'+sigmsg(g['hashType'],0,i);assert m.hex()==c['intermediary']['sigMsg']
    sh=H('TapSighash',m);ns['sighash']=lambda h:sh
    tsk=ts(bytes.fromhex(g['internalPrivkey']),bytes.fromhex(g['merkleRoot'] or ''));assert tsk.hex()==c['intermediary']['tweakedPrivkey']
    sig=ns['schnorr_sign'](sh,tsk,bytes(32))+(bytes([g['hashType']]) if g['hashType'] else b'')
    assert sig.hex()==c['expected']['witness'][0]
print('keypath vectors ok',len(k['inputSpending']))
# identity claimed L176 "for any byte string h": edge seckeys
import os
n=ref.n
for name,v in(('0',0),('1',1),('n-1',n-1),('n',n),('n+1',n+1),('2^256-1',2**256-1)):
    b=v.to_bytes(32,'big'); tr('tweak_seckey '+name,lambda:ts(b,b'').hex())
for L in(0,1,31,32,33,64): tr('seckey len %d'%L,lambda:(ts(b'\1'*L,b'').hex()))
# internal key forms
skv=1
while pg(ref.bytes_from_int(skv))[0]!=0: skv+=1
sec=ref.bytes_from_int(skv);P=pg(sec);print('seckey',skv,'P',P.hex())
lf=(0xc0,b'\x20'+P+b'\xac'); ns['sighash']=lambda h:b'm'*32
for nm,pk in(('32',P),('31 stripped',P[1:]),('33 00||x',b'\0'+P),('33 02||x',b'\2'+P),('hex str',P.hex()),('empty',b''),('1 byte 01',b'\1')):
  for tree in(None,lf):
    try:
        spk=out(pk,tree)
    except BaseException as e: print('output_script',nm,type(tree).__name__,'RAISES',type(e).__name__);continue
    sig=sk(tree,sec,0,bytes(32))[0]
    kp=ref.schnorr_verify(b'm'*32,spk[2:],sig)
    sp='n/a'
    if tree:
        try: sp=validate(spk,ss(pk,tree,0,[b's']))[0]
        except BaseException as e: sp='FAIL '+str(e)
    print('output_script',nm,type(tree).__name__,spk.hex(),'| key path verifies:',kp,'| script path:',sp)
# leaf versions
pk=pg(b'\0'*31+b'\5')
res={}
for v in range(-1,258):
    try: spk=out(pk,(v,b'\x51'))
    except BaseException as e: r='output raises '+type(e).__name__
    else:
        try: w=ss(pk,(v,b'\x51'),0,[]);r=validate(spk,w);r='ok' if r[0]=='script' and r[1]==v else r[0]+' v=%s'%(r[1] if r[0]=='script' else '')
        except BaseException as e:r='sign/validate FAIL '+type(e).__name__+' '+str(e)
    res.setdefault(r,[]).append(v)
for r,v in res.items(): print('leafver',r,len(v),v[:6],'..',v[-3:])
# trees
L=[(0xc0,bytes([0x51+i])) for i in range(4)]
for nm,t in(('[]',[]),('[a]',[L[0]]),('[a,b,c]',L[:3]),('(a,b)',(L[0],L[1])),('(list leaf)',[0xc0,b'\x51']),('str','ab'),('None in list',[None,L[0]]),('[a,None]',[L[0],None])):
    tr('tree '+nm,lambda:out(pk,t).hex())
tr('sign_script None',lambda:ss(pk,None,0,[]));tr('sign_script -1',lambda:ss(pk,[L[0],L[1]],-1,[])==ss(pk,[L[0],L[1]],1,[]));tr('True hash_type',lambda:sk(None,sec,True,bytes(32))[0][-1])
t=L[0]
for d_ in range(1,131):
    t=[t,(0xc0,bytes([d_]))]
    if d_ in(128,129):
        spk=out(pk,t);w=ss(pk,t,0,[])
        tr('depth %d'%d_,lambda:validate(spk,w)[0])
tr('NUMS',lambda:S(b'\4'+ref.bytes_from_int(ref.G[0])+ref.bytes_from_int(ref.G[1])).hex())
