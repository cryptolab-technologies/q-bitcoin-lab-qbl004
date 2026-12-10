# Gap register (Division C)
| ID | Gap | Why it matters | Next step |
|---|---|---|---|
| C-G1 | Script cannot verify any PQ signature today; E2 only proves data placement, not PQ authorisation | The "transaction authorisation" prototype requirement is NOT met; only size/relay/consensus behaviour of PQ-sized data is | Prototype a PQ opcode or P2MR leaf in a private regtest Core fork (needs approval for a fork; nothing published) |
| C-G2 | Relay policy rejects witness items >80 B (E3); ML-DSA/SLH-DSA need 520 B chunking and out-of-band mining | Practical PQ spends need policy and/or consensus change | Review Core policy source to name the exact rule (not done) |
| C-G3 | SHRINCS/SHRIMPS not benchmarked | Most Bitcoin-specific candidate | Build libshrincs and add to harness |
| C-G4 | Memory metric is coarse (ru_maxrss in 128 KB steps; all schemes show ~2 MB) | Memory requirement for hardware wallets unanswered | Re-measure with heap profiler / stack analysis |
| C-G5 | Timings on a shared 1-vCPU AMD EPYC VM, single run per alg, no CPU pinning | Not suitable for publication-grade claims | Repeat on pinned hardware, report variance |
| C-G6 | No ARM/embedded timings | Hardware wallet compatibility unknown | Cortex-M benchmarks (pqm4) from primary source |
| C-G7 | Signature aggregation not evaluated | Block space | Literature review |
| C-G8 | XMSS H16/H20, LMS H20+ skipped; LMS H10_W8 aborted (keygen >110 s) | Large-state schemes untested | Run on faster host |
| C-G9 | ECDSA/Schnorr timing baseline is OpenSSL via Python, not libsecp256k1 | PQ vs classical speed ratios are not valid | Benchmark libsecp256k1 |
| C-G10 | BIP-361 factual claims (34% exposed keys, CRQC timelines) unverified | Policy arguments rest on them | Compute exposed-key share from a chain-data source (read-only, no keys) |
| C-G11 | Wallet recovery/migration, hybrid signatures, HD (BIP-32) PQ derivation not prototyped | Required prototypes 4,5,6,8 | Next cycle |
| C-G12 | No independent code review of tap.py / oqs_bench.c / lab scripts | Directive requires it | See VERIFICATION_PLAN.md |

## Cycle 2 status updates
| ID | Status |
|---|---|
| C-G1 | PARTIAL: local fork verifies real ML-DSA-44 in Core's interpreter (kernel lib + harness, fork/). Not tx-bound (message on stack, not sighash), no validation-weight charge, no running regtest node (no libevent), mempool/standardness untested |
| C-G2 | DONE: exact rules named, docs/RELAY_CONSENSUS_ANALYSIS.md |
| C-G3 | PARTIAL: shrincs-cpp benchmarked once (results/shrincs_cpp_bench.md); implementation predates a spec change; Rust crate not run |
| C-G8 | CLOSED for LMS H10_W8 (0.76 s keygen; cycle-1 abort was an artefact) and H15_W4 benchmarked. XMSS H16/H20, LMS H20+ still skipped |
| C-G9 | DONE: libsecp256k1 baseline (results/secp_baseline.json) |
| C-G11 | PARTIAL: state-rollback simulation only (scripts/migration_lab.py, Lamport stand-in); no wallet/HD/hybrid prototype |
| NEW C-G13 | liboqs XMSS/LMS signatures are 4 B larger than RFC 8391/8554 wire formats per verifier; not re-checked here |
| NEW C-G14 | Cycle-1 env label said OpenSSL off; stateful schemes need OpenSSL + KEY_SIG_GEN flag; cycle-1 stateful timings superseded (results_cycle1/ kept) |
| NEW C-G15 | No independent verification of cycle-2 work; ARM/embedded, pinned-CPU variance still open |
