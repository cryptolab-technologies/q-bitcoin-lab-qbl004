# q-bitcoin-lab QBL-004: post-quantum Bitcoin engineering lab (Crypto Lab Technologies)
Local only. Not pushed or published. Synthetic keys, regtest, test coins.
- `src/oqs_bench.c` liboqs benchmark/emit/tamper tool; `scripts/run_bench.py` harness -> results/bench_pq.*
- `scripts/txmodel.py` weight model -> results/txsize_model.json
- `scripts/tap.py`, `scripts/regtest_lab.py` regtest experiments E1-E3 -> results/regtest_results.json
- `tests/` 18 pytest tests; `docs/` plan, literature, BIP status, gap register, verification plan, security evaluation, assumptions, results.
- `build.sh` reproduces everything. Honest limits: see docs/GAP_REGISTER.md. No PQ signature is verified by Bitcoin Script in this lab.
