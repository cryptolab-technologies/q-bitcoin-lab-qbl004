# q-bitcoin-lab QBL-004: post-quantum Bitcoin engineering lab (Crypto Lab Technologies)
Synthetic keys, regtest, test coins.
- `src/oqs_bench.c` liboqs benchmark/emit/tamper tool; `scripts/run_bench.py` harness -> results/bench_pq.*
- `scripts/txmodel.py` weight model -> results/txsize_model.json
- `scripts/tap.py`, `scripts/regtest_lab.py` regtest experiments E1-E3 -> results/regtest_results.json
- `tests/` 22 pytest tests; `docs/` plan, literature, BIP status, gap register, verification plan, security evaluation, assumptions, results.
- `fork/` local-only Bitcoin Core v32.1 fork prototype: OP_NOP10 repurposed as OP_CHECKSIGPQ (ML-DSA-44 via liboqs), exercised through the kernel script-verify API. Limits: the signed message is a stack item, not the transaction sighash (no transaction authorisation); tested via the kernel library harness, not a live bitcoind node; not a soft-fork proposal.
- `results_cycle1/` superseded cycle-1 benchmark rows, kept for the record (the cycle-1 "OpenSSL off" label was wrong; stateful numbers were re-measured after a correct rebuild).
- `build.sh` reproduces everything. Honest limits: see docs/GAP_REGISTER.md.

## Status

Research code, unaudited by any external party. Benchmarks are medians from
one shared 1-vCPU VM. The Core fork is a local prototype: it demonstrates a
PQ verification path and its cost inside Core's script interpreter, not
transaction authorisation, and it has not been run as a live node.
