# Post-quantum signatures for Bitcoin: measured sizes, verification cost and a consensus-interpreter prototype (DRAFT, NOT FOR PUBLICATION; unverified by independent party)
## 1 Method
liboqs e4d6d6cc (main snapshot, OpenSSL ON) benchmarked 29 variants plus libsecp256k1 master 813a75ea baseline on one shared 1-vCPU AMD EPYC 9655 VM; medians of per-op CLOCK_MONOTONIC timings (5-500 iterations). Tx weights from exact BIP-141 arithmetic (MODEL), validated against measured regtest weights in cycle 1 (P2WPKH 561 WU, P2TR key-path 616 WU). Prototype: Bitcoin Core v32.1 local branch with OP_NOP10 repurposed in tapscript as an ML-DSA-44 verifier, exercised via the kernel script-verification API.
## 2 Results (see results/)
- Verify time vs Schnorr (32.7 us): ML-DSA-44 13.3 us, Falcon-512 31.3 us, SLH-DSA-128s 307.8 us, LMS H5_W4 47.6 us.
- Block-weight multiples vs P2TR key-path: LMS H5_W8 3.1x, Falcon-512 3.6x, ML-DSA-44 7.0x, SLH-DSA-128s 13.7x.
- Worst-case single-thread block verification (MODEL): ML-DSA-44 12.4 ms, Falcon-512 56.6 ms, all-Schnorr 212 ms.
- Prototype: valid ML-DSA-44 spend accepted, three corrupted variants rejected; ~32 us/script.
- SHRINCS (shrincs-cpp 7643d95, single run): stateful verify 0.128 ms, stateless 0.536 ms.
## 3 Limitations
Not tx-bound, no validation-weight accounting, no node/mempool test, single-run shared-VM timings, SHRINCS code predates spec change, BIP status not re-verified, no independent verification.
## 4 References
liboqs (github.com/open-quantum-safe/liboqs), Bitcoin Core v32.1, libsecp256k1, SHRINCS draft (github.com/SHRINCS/shrincs-bip), shrincs-cpp (github.com/BlockstreamResearch/shrincs-cpp), FIPS 204/205/206-draft sizes via liboqs. Further citations to be added with DOIs after verification; none invented here.
