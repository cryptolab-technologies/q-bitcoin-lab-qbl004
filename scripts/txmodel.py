#!/usr/bin/env python3
"""Transaction-size / block-space model (THEORY/MODEL, not measurement) for 1-input, 2-output spends.
Weight = 4*non_witness_bytes + witness_bytes (BIP-141). vbytes = weight/4.
Inputs: results/bench_pq.json sizes (measured from liboqs), plus Bitcoin constants.
PQ schemes are HYPOTHETICAL: no PQ output type is active on Bitcoin; layout assumptions are listed in docs/ASSUMPTIONS.md."""
import json,os,math,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def cs(n):return 1 if n<253 else 3 if n<=0xffff else 5
def item(n):return cs(n)+n
OVERHEAD_NW=4+1+1+4          # version, vin count, vout count, locktime (counts <253)
IN_NW=32+4+1+4               # outpoint, scriptSig len(0), sequence
OUT={"P2WPKH":8+1+22,"P2TR":8+1+34,"P2WSH":8+1+34,"HYPO_PQ_HASH32":8+1+34}  # value+len+spk
SEGWIT_MARKER_FLAG=2
def weight(nw,wit):
    w=4*nw+wit
    if wit>0:w+=SEGWIT_MARKER_FLAG
    return w
def spend(input_nw_extra,witness_bytes,out_types=("P2TR","P2TR")):
    nw=OVERHEAD_NW+IN_NW+input_nw_extra+sum(OUT[o] for o in out_types)
    return weight(nw,witness_bytes)
def p2wpkh_in(sig_len=71): return 0, cs(2)+item(sig_len)+item(33)
def p2tr_key_in(): return 0, cs(1)+item(64)
def pq_leaf_in(pk,sig,control=1+32*0,script_overhead=2):
    """HYPOTHETICAL PQ output whose spend reveals [sig, script, control]. script = <pk> + 1 opcode (like '<pk> OP_CHECKSIG_PQ');
    control block = 1 byte (leaf version/parity; P2MR-style, no internal key, single leaf). Items >520 bytes would need a consensus change today."""
    script=pk+(1 if pk<76 else 2 if pk<256 else 3)+script_overhead-1
    return 0, cs(3)+item(sig)+item(script)+item(control)
def hybrid_in(pk,sig,ecc_pk=32,ecc_sig=64):
    script=(pk+ (1 if pk<76 else 2 if pk<256 else 3)) + (ecc_pk+1) + 3
    return 0, cs(4)+item(sig)+item(ecc_sig)+item(script)+item(1)
def build(bench):
    rows=[]
    base_keypath=spend(*p2tr_key_in())
    for name,(nw,wit) in {"P2WPKH (ECDSA) now":p2wpkh_in(),"P2TR key-path (Schnorr) now":p2tr_key_in()}.items():
        rows.append({"scheme":name,"status":"deployed","witness_bytes":wit,"weight":spend(nw,wit),"basis":"model"})
    for r in bench["results"]:
        if r["kind"]=="classical-reference":continue
        a=r["alg"];pk=r["pk_bytes"];sg=r["sig_bytes"]
        nw,wit=pq_leaf_in(pk,sg)
        rows.append({"scheme":a+" (hypothetical PQ leaf)","status":"HYPOTHETICAL","pk":pk,"sig":sg,"witness_bytes":wit,"weight":spend(nw,wit),"basis":"model; sizes measured from liboqs"})
    for a in ("ML-DSA-44","Falcon-512"):
        r=[x for x in bench["results"] if x["alg"]==a]
        if r:
            nw,wit=hybrid_in(r[0]["pk_bytes"],r[0]["sig_bytes"])
            rows.append({"scheme":"Schnorr+"+a+" hybrid (hypothetical)","status":"HYPOTHETICAL","pk":r[0]["pk_bytes"],"sig":r[0]["sig_bytes"],"witness_bytes":wit,"weight":spend(nw,wit),"basis":"model"})
    for x in rows:
        x["vbytes"]=x["weight"]/4
        x["x_vs_p2tr_keypath"]=round(x["weight"]/base_keypath,2)
        x["max_txs_per_4MWU_block"]=int(4_000_000//x["weight"])
    return rows
if __name__=="__main__":
    b=json.load(open(os.path.join(ROOT,"results/bench_pq.json")))
    rows=build(b)
    json.dump(rows,open(os.path.join(ROOT,"results/txsize_model.json"),"w"),indent=1)
    for x in rows:print("%-52s wit=%6d wt=%6d vB=%8.1f x%-6s tx/block=%d"%(x["scheme"][:52],x["witness_bytes"],x["weight"],x["vbytes"],x["x_vs_p2tr_keypath"],x["max_txs_per_4MWU_block"]))
