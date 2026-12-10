import json,os,subprocess,pytest
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def test_fork_pq_cases():
    b=os.path.join(R,"kernel_pq_test")
    if not os.path.exists(b): pytest.skip("fork harness not built")
    out=subprocess.check_output([b,os.path.join(R,"fork/cases.txt")],text=True)
    res={l.split(":")[0]:int(l.split("verify=")[1].split()[0]) for l in out.splitlines()}
    assert res=={"valid":1,"tampered_sig":0,"wrong_msg":0,"truncated_pk":0}
def test_dos_rows_consistent():
    for r in json.load(open(os.path.join(R,"results/dos_model.json"))):
        assert abs(r["block_verify_ms"]-r["max_txs_per_block"]*r["verify_us"]/1000)<0.11
def test_secp_baseline_present():
    d=json.load(open(os.path.join(R,"results/secp_baseline.json")));assert d["schnorr_bip340"]["verify_us_median"]>0
def test_migration_sim_logic():
    d=json.load(open(os.path.join(R,"results/migration_lab.json")));assert 0.7<d["mean_fraction_of_preimages_revealed"]<0.8
