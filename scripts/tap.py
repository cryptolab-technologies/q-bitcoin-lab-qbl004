"""Minimal Taproot (BIP-341) helpers in pure Python for the QBL-004 regtest lab.
Only public-key math (no private keys, no signing): used to build script-path-only outputs
with the BIP-341 NUMS internal key, so no key path exists. Test-only; never use with real funds."""
import hashlib
P=2**256-2**32-977
N=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G=(0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
NUMS_X=int("50929b74c1a04954b78b4b6035e97a5e078a5a0f28ec96d547bfee9ace803ac0",16)  # BIP-341 suggested unspendable internal key
def add(a,b):
    if a is None:return b
    if b is None:return a
    if a[0]==b[0] and (a[1]+b[1])%P==0:return None
    if a==b: l=3*a[0]*a[0]*pow(2*a[1],-1,P)%P
    else: l=(b[1]-a[1])*pow(b[0]-a[0],-1,P)%P
    x=(l*l-a[0]-b[0])%P
    return (x,(l*(a[0]-x)-a[1])%P)
def mul(k,pt):
    r=None
    while k:
        if k&1:r=add(r,pt)
        pt=add(pt,pt);k>>=1
    return r
def lift_x(x):
    y=pow((pow(x,3,P)+7)%P,(P+1)//4,P)
    if pow(y,2,P)!=(pow(x,3,P)+7)%P: raise ValueError("not on curve")
    return (x,y if y%2==0 else P-y)
def tagged(tag,m):
    t=hashlib.sha256(tag.encode()).digest();return hashlib.sha256(t+t+m).digest()
def cs(n):
    if n<253:return bytes([n])
    if n<=0xffff:return b"\xfd"+n.to_bytes(2,"little")
    return b"\xfe"+n.to_bytes(4,"little")
def push(b):
    n=len(b)
    if n<76:return bytes([n])+b
    if n<256:return b"\x4c"+bytes([n])+b
    return b"\x4d"+n.to_bytes(2,"little")+b
def leaf_hash(script,ver=0xc0):return tagged("TapLeaf",bytes([ver])+cs(len(script))+script)
def single_leaf_output(script,internal_x=NUMS_X):
    """returns (scriptPubKey, control_block) for a one-leaf tree under internal key."""
    px=internal_x.to_bytes(32,"big")
    t=int.from_bytes(tagged("TapTweak",px+leaf_hash(script)),"big")
    if t>=N:raise ValueError("bad tweak")
    Q=add(lift_x(internal_x),mul(t,G))
    parity=Q[1]&1
    return b"\x51\x20"+Q[0].to_bytes(32,"big"), bytes([0xc0|parity])+px
def chunk_hash_script(chunks):
    """Tapscript: for each witness chunk (top-of-stack first) OP_SHA256 <h> OP_EQUALVERIFY; then OP_1.
    This only proves the *data* was supplied; it does NOT verify any PQ signature (Script cannot, today)."""
    s=b""
    for c in reversed(chunks): s+=b"\xa8"+push(hashlib.sha256(c).digest())+b"\x88"
    return s+b"\x51"
def serialize_with_witness(raw_nowit_hex,witness_items):
    raw=bytes.fromhex(raw_nowit_hex)
    assert raw[4]!=0, "expected non-witness serialization"
    w=cs(len(witness_items))+b"".join(cs(len(i))+i for i in witness_items)
    return (raw[:4]+b"\x00\x01"+raw[4:-4]+w+raw[-4:]).hex()
