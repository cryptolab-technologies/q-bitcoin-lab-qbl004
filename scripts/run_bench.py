#!/usr/bin/env python3
"""Run oqs_bench per algorithm in its own process (so ru_maxrss is per-algorithm), plus an ECDSA secp256k1 reference via OpenSSL (python 'cryptography').
Output: results/bench_pq.json, results/bench_pq.csv. Synthetic keys only."""
import json, subprocess, os, platform, time, sys, statistics
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN=os.path.join(ROOT,"oqs_bench")
cfg=json.load(open(os.path.join(ROOT,"configs/bench.json")))
def run(args,timeout=900):
    t=time.time()
    p=subprocess.run([BIN]+args,capture_output=True,text=True,timeout=timeout)
    return p, time.time()-t
base=[]
for _ in range(3):
    p,_=run(["list"]); 
# baseline RSS of an idle process that only links liboqs (measured with /usr/bin/time-less approach: bench of tiny alg minus none) -> use ML-DSA-44 1 iter as floor
p,_=run(["bench","ML-DSA-44","1"]); floor=json.loads(p.stdout)["maxrss_kb"]
rows=[]; failures=[]
def go(alg,n,stateful):
    args=["bench",alg,str(n)]+(["stateful"] if stateful else [])
    try:
        p,dt=run(args)
    except subprocess.TimeoutExpired:
        failures.append({"alg":alg,"error":"timeout"});return
    if p.returncode!=0:
        failures.append({"alg":alg,"rc":p.returncode,"stderr":p.stderr.strip()[:200]});return
    r=json.loads(p.stdout); r["wall_s"]=round(dt,2); rows.append(r)
for a,n in cfg["stateless"].items(): go(a,n,False)
for a,n in cfg["stateful"].items(): go(a,n,True)
for a in cfg["skipped_stateful"]: failures.append({"alg":a,"error":"SKIPPED by config (keygen too slow on 1 vCPU)"})
# ECDSA reference (OpenSSL via python cryptography) - NOT libsecp256k1; timings not comparable with Bitcoin Core's verification speed
try:
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import hashes
    import cryptography
    k=ec.generate_private_key(ec.SECP256K1()); msg=b"\x01"*32
    N=300; ts=[];tv=[]
    for _ in range(N):
        t=time.perf_counter(); sig=k.sign(msg,ec.ECDSA(hashes.SHA256())); ts.append((time.perf_counter()-t)*1e6)
        t=time.perf_counter(); k.public_key().verify(sig,msg,ec.ECDSA(hashes.SHA256())); tv.append((time.perf_counter()-t)*1e6)
    rows.append({"alg":"ECDSA-secp256k1 (OpenSSL via python-cryptography %s; reference only, superseded by libsecp256k1 baseline)"%cryptography.__version__,"kind":"classical-reference","pk_bytes":33,"sk_bytes":32,"sig_bytes":"64 (compact) / 70-72 (DER)","sign_us_median":statistics.median(ts),"verify_us_median":statistics.median(tv),"iters":N,"maxrss_kb":None})
except Exception as e:
    failures.append({"alg":"ECDSA-reference","error":repr(e)})
for r in rows:
    if isinstance(r.get("maxrss_kb"),int): r["rss_over_floor_kb"]=r["maxrss_kb"]-floor
env={"host":platform.platform(),"cpu":[l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")][0],"vcpus":os.cpu_count(),"liboqs":"0.18.0-dev, git e4d6d6ccb7b79a4e33343a7e0f6ba2cc4e343c0a (main branch snapshot, no release tag; built Release, OpenSSL ON, XMSS+LMS ON, KEY_SIG_GEN ON, AVX2 impls where present)","floor_rss_kb":floor,"timing":"median of per-op wall-clock (CLOCK_MONOTONIC) in a single thread; virtualized cloud host, expect noise","date":time.strftime("%Y-%m-%d %H:%M:%S %z")}
json.dump({"env":env,"results":rows,"failures_or_skips":failures},open(os.path.join(ROOT,"results/bench_pq.json"),"w"),indent=1)
with open(os.path.join(ROOT,"results/bench_pq.csv"),"w") as f:
    f.write("alg,kind,pk_bytes,sk_bytes,sig_bytes,keygen_us,sign_us_median,verify_us_median,iters,max_sigs,maxrss_kb,rss_over_floor_kb\n")
    for r in rows: f.write(",".join('"%s"'%str(r.get(c,"")) for c in "alg kind pk_bytes sk_bytes sig_bytes keygen_us sign_us_median verify_us_median iters max_sigs maxrss_kb rss_over_floor_kb".split())+"\n")
print(len(rows),"rows",len(failures),"failures/skips")
