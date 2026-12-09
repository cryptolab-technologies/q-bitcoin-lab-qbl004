#!/usr/bin/env python3
"""QBL-004 regtest lab. Local, isolated regtest node (no network, no peers), synthetic wallets, test coins only.
Experiments:
  E1 baseline: measured vsize/weight of P2WPKH and P2TR key-path spends (wallet-made).
  E2 PQ-sized-witness spends via a script-path-only Taproot output (NUMS internal key). The leaf script only checks SHA256 of witness
     chunks (data carrier). It does NOT verify a PQ signature -- Bitcoin Script cannot today. Purpose: measure real weight and test
     relay-policy vs consensus acceptance of PQ-sized data. Real liboqs-generated synthetic pk/sig bytes are used.
Results -> results/regtest_results.json. Failures are recorded, not hidden."""
import json,os,subprocess,sys,time,shutil,tempfile,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import tap
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BD=os.path.expanduser("~/bitcoin-32.1/bin")
DATA=tempfile.mkdtemp(prefix="qbl004-regtest-")
RPCPORT=18999
def cli(*a,wallet=None,raw=False):
    cmd=[BD+"/bitcoin-cli","-regtest","-datadir="+DATA,"-rpcport=%d"%RPCPORT]+(["-rpcwallet="+wallet] if wallet else [])+[str(x) for x in a]
    p=subprocess.run(cmd,capture_output=True,text=True)
    if p.returncode!=0: raise RuntimeError(p.stderr.strip())
    o=p.stdout.strip()
    if raw:return o
    try:return json.loads(o)
    except Exception:return o
def start():
    subprocess.Popen([BD+"/bitcoind","-regtest","-datadir="+DATA,"-rpcport=%d"%RPCPORT,"-port=18998","-listen=0","-dnsseed=0","-fixedseeds=0","-connect=0","-daemon=0","-fallbackfee=0.0002","-txindex=1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    for _ in range(60):
        try: cli("getblockcount");return
        except Exception: time.sleep(0.5)
    raise RuntimeError("node did not start")
def stop():
    try: cli("stop")
    except Exception: pass
    time.sleep(2); shutil.rmtree(DATA,ignore_errors=True)
def emit(alg,stateful=False):
    p=subprocess.run([ROOT+"/oqs_bench","emit",alg]+(["stateful"] if stateful else []),capture_output=True,text=True,check=True)
    j=json.loads(p.stdout);return bytes.fromhex(j["pk"]),bytes.fromhex(j["sig"])
def chunks(b,n=520):return [b[i:i+n] for i in range(0,len(b),n)]
def main():
    res={"node":cli("getnetworkinfo")["subversion"],"chain":cli("getblockchaininfo")["chain"],"experiments":[],"failures":[]}
    cli("createwallet","miner");
    mine=cli("getnewaddress",wallet="miner")
    cli("generatetoaddress",101,mine,wallet="miner")
    # E1 baselines
    for name,typ in (("P2WPKH","bech32"),("P2TR key-path","bech32m")):
        try:
            cli("createwallet","w_"+typ)
            a=cli("getnewaddress","",typ,wallet="w_"+typ)
            for _ in range(2):cli("sendtoaddress",a,1.0,wallet="miner")
            cli("generatetoaddress",1,mine,wallet="miner")
            dest=cli("getnewaddress","",typ,wallet="miner")
            r=cli("send",json.dumps({dest:0.5}),"null","unset","null",json.dumps({"change_type":typ,"inputs":[]}),wallet="w_"+typ) if False else None
            txid=cli("sendtoaddress",dest,0.5,wallet="w_"+typ)
            d=cli("getrawtransaction",txid,"true")
            res["experiments"].append({"id":"E1","scheme":name,"txid":txid,"n_in":len(d["vin"]),"n_out":len(d["vout"]),"weight":d["weight"],"vsize":d["vsize"],"size":d["size"],"basis":"measured on regtest (wallet-made, includes change output)"})
            cli("generatetoaddress",1,mine,wallet="miner")
        except Exception as e: res["failures"].append({"id":"E1","scheme":name,"error":str(e)})
    # E2 PQ-sized witness spends
    sets=[("ML-DSA-44",False),("ML-DSA-65",False),("Falcon-512",False),("SLH_DSA_PURE_SHA2_128S",False),("SLH_DSA_PURE_SHA2_128F",False),("XMSS-SHA2_10_256",True),("LMS_SHA256_H10_W4",True)]
    dest=cli("getnewaddress","",wallet="miner")
    for alg,stf in sets:
        rec={"id":"E2","alg":alg}
        try:
            pk,sig=emit(alg,stf); data=chunks(pk)+chunks(sig)
            script=tap.chunk_hash_script(data)
            spk,ctrl=tap.single_leaf_output(script)
            addr=cli("getdescriptorinfo","rawtr(%s)"%spk[2:].hex())["descriptor"]
            addr=cli("deriveaddresses",addr)[0]
            ftx=cli("sendtoaddress",addr,0.01,wallet="miner")
            cli("generatetoaddress",1,mine,wallet="miner")
            fd=cli("getrawtransaction",ftx,"true")
            vout=[v["n"] for v in fd["vout"] if v["scriptPubKey"]["hex"]==spk.hex()][0]
            amt=0.01-0.0009
            nw=cli("createrawtransaction",json.dumps([{"txid":ftx,"vout":vout}]),json.dumps([{dest:round(amt,8)}]))
            full=tap.serialize_with_witness(nw,data+[script,ctrl])
            rec.update({"pk_bytes":len(pk),"sig_bytes":len(sig),"n_chunks":len(data),"script_bytes":len(script),"witness_items":len(data)+2,"funding_txid":ftx})
            dec=cli("decoderawtransaction",full)
            rec.update({"weight":dec["weight"],"vsize":dec["vsize"]})
            tm=cli("testmempoolaccept",json.dumps([full]))[0]
            rec["policy_testmempoolaccept"]={"allowed":tm["allowed"],"reject_reason":tm.get("reject-reason")}
            # consensus-only acceptance: put the tx directly into a regtest block, bypassing mempool policy
            try:
                gb=cli("generateblock",mine,json.dumps([full]))
                rec["consensus_block_accepted"]=True; rec["block"]=gb["hash"]
            except Exception as e:
                rec["consensus_block_accepted"]=False; rec["consensus_error"]=str(e)[:200]
            # negative control: corrupt one chunk -> must be rejected by consensus
            bad=list(data); bad[0]=bytes([bad[0][0]^1])+bad[0][1:]
            ftx2=cli("sendtoaddress",addr,0.01,wallet="miner"); cli("generatetoaddress",1,mine,wallet="miner")
            fd2=cli("getrawtransaction",ftx2,"true"); v2=[v["n"] for v in fd2["vout"] if v["scriptPubKey"]["hex"]==spk.hex()][0]
            nw2=cli("createrawtransaction",json.dumps([{"txid":ftx2,"vout":v2}]),json.dumps([{dest:round(amt,8)}]))
            badtx=tap.serialize_with_witness(nw2,bad+[script,ctrl])
            try:
                gb2=cli("generateblock",mine,json.dumps([badtx])); rec["negative_control_rejected"]=False
            except Exception as e:
                rec["negative_control_rejected"]=True; rec["negative_control_error"]=str(e)[:160]
        except Exception as e:
            rec["error"]=str(e)[:300]; res["failures"].append(rec.copy())
        res["experiments"].append(rec)
    # E3 policy probe: smallest single witness item rejected by relay policy (consensus limit is 520 for tapscript stack items)
    for size in (80,81,100,520,521):
        rec={"id":"E3","item_bytes":size}
        try:
            d=bytes([7])*size
            script=tap.chunk_hash_script([d]); spk,ctrl=tap.single_leaf_output(script)
            ad=cli("deriveaddresses",cli("getdescriptorinfo","rawtr(%s)"%spk[2:].hex())["descriptor"])[0]
            ft=cli("sendtoaddress",ad,0.01,wallet="miner"); cli("generatetoaddress",1,mine,wallet="miner")
            fd=cli("getrawtransaction",ft,"true"); vo=[v["n"] for v in fd["vout"] if v["scriptPubKey"]["hex"]==spk.hex()][0]
            nw=cli("createrawtransaction",json.dumps([{"txid":ft,"vout":vo}]),json.dumps([{dest:0.0099}]))
            full=tap.serialize_with_witness(nw,[d,script,ctrl])
            tm=cli("testmempoolaccept",json.dumps([full]))[0]
            rec["policy_allowed"]=tm["allowed"]; rec["policy_reason"]=tm.get("reject-reason")
            try: cli("generateblock",mine,json.dumps([full])); rec["consensus_ok"]=True
            except Exception as e: rec["consensus_ok"]=False; rec["consensus_error"]=str(e)[:160]
        except Exception as e: rec["error"]=str(e)[:200]
        res["experiments"].append(rec)
    return res
if __name__=="__main__":
    start()
    try: res=main()
    except Exception as e: res={"fatal":repr(e)}
    finally: stop()
    os.makedirs(os.path.join(ROOT,"results"),exist_ok=True)
    json.dump(res,open(os.path.join(ROOT,"results/regtest_results.json"),"w"),indent=1)
    print(json.dumps(res,indent=1)[:4000])
