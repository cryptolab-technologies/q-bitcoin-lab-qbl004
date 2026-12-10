#!/usr/bin/env python3
"""Generate synthetic tapscript-spend cases for the QBL_PQ_FORK OP_CHECKSIGPQ prototype (ML-DSA-44).
Synthetic keys from liboqs via ./oqs_bench emit. Output: cases.txt lines 'name txhex spkhex amount'. No real keys/funds."""
import json,subprocess,sys,os,hashlib
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","scripts"))
from tap import *
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
e=json.loads(subprocess.check_output([os.path.join(ROOT,"oqs_bench"),"emit","ML-DSA-44"]))
pk,sig,msg=bytes.fromhex(e["pk"]),bytes.fromhex(e["sig"]),bytes.fromhex(e["msg"])
def chunks(b,n):
    s=-(-len(b)//n);return [b[i:i+s] for i in range(0,len(b),s)]
def num(n):return bytes([n]) if n else b""
script=b"\xb9"   # OP_NOP10 == OP_CHECKSIGPQ in the fork
spk,ctrl=single_leaf_output(script)
def tx(witness):
    # non-witness serialisation: version, 1 in (fake prevout), 1 out (OP_TRUE-ish synthetic), locktime
    raw=(b"\x02\x00\x00\x00"+b"\x01"+b"\x11"*32+b"\x00\x00\x00\x00"+b"\x00"+b"\xff\xff\xff\xff"+
         b"\x01"+(50000).to_bytes(8,"little")+b"\x01\x51"+b"\x00\x00\x00\x00")
    return serialize_with_witness(raw.hex(),witness)
def wit(m,s,p):
    sc,pc=chunks(s,5),chunks(p,3)
    return [m]+sc+pc+[num(len(sc)),num(len(pc))]+[script,ctrl]
cases={}
cases["valid"]=wit(msg,sig,pk)
bad=bytearray(sig);bad[len(bad)//2]^=1
cases["tampered_sig"]=wit(msg,bytes(bad),pk)
m2=bytearray(msg);m2[0]^=1
cases["wrong_msg"]=wit(bytes(m2),sig,pk)
cases["truncated_pk"]=wit(msg,sig,pk[:-1])
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cases.txt"),"w") as f:
    for k,w in cases.items(): f.write("%s %s %s 100000\n"%(k,tx(w),spk.hex()))
print({k:sum(len(i) for i in w) for k,w in cases.items()})
