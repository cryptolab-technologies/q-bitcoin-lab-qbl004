# Independent verification plan (Division C)
A separate agent that has NOT seen our conclusions should:
1. Rebuild liboqs at the pinned commit with build.sh and confirm sizes equal FIPS 204/205 Table values (tests/test_lab.py does this for ML-DSA/SLH-DSA-128s/128f).
2. Re-run scripts/run_bench.py; confirm sizes identical and timings within the same order of magnitude (exact timings will differ).
3. Re-derive tx weights by hand from BIP-141 for P2WPKH, P2TR key-path and one PQ spend; compare with results/txsize_model.json and regtest_results.json (tests/test_model_matches_* check exact equality).
4. Re-run regtest_lab.py; confirm E3: 80 B witness item standard, 81 B non-standard, 520 B consensus-valid, 521 B consensus-invalid; negative control must fail.
5. Review src/oqs_bench.c (state-store callback is a counter, not durable storage), scripts/tap.py (tweak/control block) and docs/SECURITY_EVALUATION.md for unsupported claims.
6. Check BIP_STATUS.md claims against the primary URLs again at verification time.
Verifier must record disagreements; none may be removed.
