import json,os,subprocess,sys,pytest
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,"scripts"))
import tap,txmodel
def R(n):
    return json.load(open(os.path.join(ROOT,"results",n)))
def oqs(*a):
    return subprocess.run([ROOT+"/oqs_bench",*a],capture_output=True,text=True)
# ---- crypto self-checks of the pure-Python EC helper
def test_ec_basics():
    assert tap.mul(1,tap.G)==tap.G
    assert tap.mul(tap.N,tap.G) is None
    assert tap.lift_x(tap.G[0])==tap.G
def test_nums_point_on_curve():
    tap.lift_x(tap.NUMS_X)
def test_compact_size():
    assert tap.cs(252)==b"\xfc" and tap.cs(253)==b"\xfd\xfd\x00" and tap.cs(65536)==b"\xfe\x00\x00\x01\x00"
# ---- PQ correctness via liboqs
@pytest.mark.parametrize("alg",["ML-DSA-44","ML-DSA-65","ML-DSA-87","Falcon-512","Falcon-1024","SLH_DSA_PURE_SHA2_128F","MAYO-1"])
def test_stateless_roundtrip_and_tamper(alg):
    o=oqs("tamper",alg).stdout
    assert "good=1" in o and "tampered_msg_rejected=1" in o and "tampered_sig_rejected=1" in o
@pytest.mark.parametrize("alg",["XMSS-SHA2_10_256","LMS_SHA256_H5_W4"])
def test_stateful_roundtrip_and_tamper(alg):
    o=oqs("tamper",alg,"stateful").stdout
    assert "good=1" in o and "tampered_rejected=1" in o
def test_sizes_match_fips_parameter_sets():
    b={r["alg"]:r for r in R("bench_pq.json")["results"]}
    # FIPS 204 Table 2 / FIPS 205 Table 2 published sizes
    assert (b["ML-DSA-44"]["pk_bytes"],b["ML-DSA-44"]["sig_bytes"])==(1312,2420)
    assert (b["ML-DSA-65"]["pk_bytes"],b["ML-DSA-65"]["sig_bytes"])==(1952,3309)
    assert (b["ML-DSA-87"]["pk_bytes"],b["ML-DSA-87"]["sig_bytes"])==(2592,4627)
    assert (b["SLH_DSA_PURE_SHA2_128S"]["pk_bytes"],b["SLH_DSA_PURE_SHA2_128S"]["sig_bytes"])==(32,7856)
    assert b["SLH_DSA_PURE_SHA2_128F"]["sig_bytes"]==17088
def test_all_bench_verify_ok():
    for r in R("bench_pq.json")["results"]:
        if r["kind"]!="classical-reference": assert r["verify_ok"]==1,r["alg"]
# ---- model vs measured regtest weights (exact match expected: arithmetic only)
def test_model_matches_measured_baselines():
    e1={e["scheme"]:e for e in R("regtest_results.json")["experiments"] if e["id"]=="E1"}
    # measured txs: 1 input, 2 outputs of the same type as the input
    p2wpkh=txmodel.spend(*txmodel.p2wpkh_in(71),out_types=("P2WPKH","P2WPKH"))
    p2tr=txmodel.spend(*txmodel.p2tr_key_in(),out_types=("P2TR","P2TR"))
    assert p2tr==e1["P2TR key-path"]["weight"]
    # ECDSA DER sig length varies by 1 byte (71 or 72); accept the model within 1 weight unit
    assert abs(p2wpkh-e1["P2WPKH"]["weight"])<=1
def test_model_matches_measured_chunked_spends():
    for e in R("regtest_results.json")["experiments"]:
        if e["id"]!="E2" or "weight" not in e: continue
        data=e["pk_bytes"]+e["sig_bytes"]; n=e["n_chunks"]
        # witness = count + chunks (+ each length prefix) + script + control(33)
        full,rem=divmod(data,520)
        chunk_sizes=[520]*full+([rem] if rem else [])
        # chunk boundaries are applied separately to pk and sig, so recompute exactly
        pk,sg=e["pk_bytes"],e["sig_bytes"]
        cs_=[520]*(pk//520)+([pk%520] if pk%520 else [])+[520]*(sg//520)+([sg%520] if sg%520 else [])
        assert len(cs_)==n
        wit=txmodel.cs(n+2)+sum(txmodel.item(c) for c in cs_)+txmodel.item(e["script_bytes"])+txmodel.item(33)
        nw=txmodel.OVERHEAD_NW+txmodel.IN_NW+txmodel.OUT["P2WPKH"]
        assert txmodel.weight(nw,wit)==e["weight"],e["alg"]
def test_regtest_consensus_and_policy_findings():
    r=R("regtest_results.json"); assert r["chain"]=="regtest"
    for e in r["experiments"]:
        if e["id"]=="E2" and "weight" in e:
            assert e["consensus_block_accepted"] is True
            assert e["negative_control_rejected"] is True
            assert e["policy_testmempoolaccept"]["allowed"] is False
    e3={e["item_bytes"]:e for e in r["experiments"] if e["id"]=="E3"}
    assert e3[80]["policy_allowed"] is True and e3[81]["policy_allowed"] is False
    assert e3[520]["consensus_ok"] is True and e3[521]["consensus_ok"] is False
def test_no_real_key_material_in_repo():
    for dp,_,fs in os.walk(ROOT):
        if ".git" in dp: continue
        for f in fs:
            assert not f.endswith((".wif",".seed",".mnemonic"))
