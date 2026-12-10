#!/usr/bin/env python3
"""Wallet state-rollback lab (SIMULATION, synthetic seeds, pure Python, no network, no funds).
Question: what does restoring a stateful hash-based wallet from backup cost? Uses Lamport one-time signatures (256-bit, SHA-256) as a
stand-in for any one-time leaf (WOTS+C, LMS, XMSS leaves have the same reuse failure shape but different numbers; NOT a result about them).
Scenario: wallet signs msg A with OTS index i, is restored from an older backup (counter rolled back), signs msg B with the same index i.
Attacker sees both signatures and tries to forge on random messages M using only revealed preimages."""
import hashlib,os,random,json,sys
H=lambda b:hashlib.sha256(b).digest()
def bits(m):
    d=int.from_bytes(H(m),'big');return [(d>>(255-i))&1 for i in range(256)]
def keygen(seed,i):
    sk=[[H(seed+i.to_bytes(4,'big')+bytes([j>>8&255,j&255,b])) for b in (0,1)] for j in range(256)]
    return sk
def sign(sk,m):return [sk[j][bit] for j,bit in enumerate(bits(m))]
rng=random.Random(4004); seed=b"synthetic-seed-QBL004-not-a-real-key"
sk=keygen(seed,7)
def trial(n_forge=200):
    a=os.urandom(16);b=os.urandom(16);sa,sb=sign(sk,a),sign(sk,b)
    known=[{}for _ in range(256)]
    for j,(ba,bb) in enumerate(zip(bits(a),bits(b))):
        known[j][ba]=sa[j];known[j][bb]=sb[j]
    ok=0
    for _ in range(n_forge):
        m=os.urandom(16);bt=bits(m)
        if all(bt[j] in known[j] for j in range(256)): ok+=1
    revealed=sum(len(k) for k in known)/512
    return revealed,ok/n_forge
res=[trial() for _ in range(20)]
# exact: each position independent: P(position covered for random bit) = 1 - 0.5*P(both msgs agree)... compute analytic
# per position: revealed set size 1 w.p. 1/2 (bits agree, covers 1/2 of bit values), size 2 w.p. 1/2 -> P(cover)=0.5*0.5+0.5*1=0.75; all 256: 0.75**256
import math
out={"type":"SIMULATION (Lamport stand-in)","trials":len(res),"mean_fraction_of_preimages_revealed":sum(r[0] for r in res)/len(res),
 "empirical_forge_success_per_random_message":sum(r[1] for r in res)/len(res),"analytic_forge_prob_per_random_message_log2":256*math.log2(0.75),
 "note":"A single reuse reveals ~75% of preimages but a forgery on a RANDOM digest needs all 256 positions, so one reuse is not an immediate break (log2 p = -106). An attacker choosing messages by grinding, or multiple reuses, does better; each further reuse raises coverage. Do not read this as safety margin for WOTS+C/LMS/XMSS: their reuse failure was not simulated.",
 "recovery_policy_cost":{"source":"SHRINCS draft spec sizes (SHRINCS/shrincs-bip SHRINCS.md)","stateful_sig_bytes":"548-4619","stateless_fallback_sig_bytes":5777,"rule":"restore from backup => MUST use stateless path; tx weight then ~ SLH-class (see txsize_model)"}}
# grinding attacker: needs message whose digest bits fall in covered set; per attempt prob 0.75**256 ~ 2^-106 -> infeasible; with k reuses coverage 1-0.5**(k+1)... report log2 cost
out["grinding_cost_log2_attempts_by_signatures_under_same_index"]={str(k):round(-256*math.log2(1-0.5**k),1) for k in (2,3,4,6,8,16)}
json.dump(out,open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"results/migration_lab.json"),"w"),indent=1)
print(json.dumps(out,indent=1))
