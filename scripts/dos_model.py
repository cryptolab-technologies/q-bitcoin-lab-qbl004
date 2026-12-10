#!/usr/bin/env python3
"""Worst-case block verification time (MODEL from MEASURED per-op times + MODEL tx weights).
Assumes a block of 4,000,000 WU filled entirely with 1-in/2-out spends of one scheme, single thread, no batch verification,
signature-verify time only (adds ~20us/input of taproot commitment/sighash overhead, measured separately in fork_throughput.txt)."""
import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b={r['alg']:r for r in json.load(open(R+'/results/bench_pq.json'))['results']}
m={x['scheme'].replace(' (hypothetical PQ leaf)',''):x for x in json.load(open(R+'/results/txsize_model.json'))}
BASE=32.7 # libsecp256k1 Schnorr verify us (measured, results/secp_baseline.json)
rows=[]
for alg,x in b.items():
    k=m.get(alg)
    if not k or 'verify_us_median' not in x: continue
    n=k['max_txs_per_4MWU_block']; t=n*x['verify_us_median']/1000
    rows.append({'scheme':alg,'weight_wu':k['weight'],'max_txs_per_block':n,'verify_us':x['verify_us_median'],'block_verify_ms':round(t,1),'verify_us_per_wu':round(x['verify_us_median']/k['weight'],4)})
p=m['P2TR key-path (Schnorr) now']; rows.append({'scheme':'P2TR key-path Schnorr (libsecp256k1)','weight_wu':p['weight'],'max_txs_per_block':p['max_txs_per_4MWU_block'],'verify_us':BASE,'block_verify_ms':round(p['max_txs_per_4MWU_block']*BASE/1000,1),'verify_us_per_wu':round(BASE/p['weight'],4)})
rows.sort(key=lambda r:-r['block_verify_ms'])
json.dump(rows,open(R+'/results/dos_model.json','w'),indent=1)
for r in rows: print(r['scheme'],r['weight_wu'],r['max_txs_per_block'],r['verify_us'],r['block_verify_ms'],'ms')
