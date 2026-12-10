# Security evaluation, first pass (labels: MEASURED / THEORY / PUBLISHED). No independent code review yet.
| Area | ML-DSA | Falcon / FN-DSA | SLH-DSA | XMSS / LMS (stateful) |
|---|---|---|---|---|
| Assumption (PUBLISHED, standards text) | Module-lattice problems | NTRU lattice | Hash function security only | Hash function security only |
| Standardisation (as of 2026-12-09) | FIPS 204 final | FIPS 206 **not published** (pqc-forum 2026-09-28; secondary sources) | FIPS 205 final | SP 800-208 / RFC 8391, 8554 |
| Key/sig size (MEASURED) | pk 1312, sig 2420 (-44) | pk 897, sig 666-752 (-512) | pk 32, sig 7,856 (128s) to 49,856 (256f) | XMSS-H10 sig 2,500; LMS H5/W8 1,296, H10/W4 2,512 |
| Speed (MEASURED, this host) | sign ~37 us, verify ~16 us | keygen ~4.4 ms, sign ~150 us | sign 0.37 s (128s, SHA2) vs 17.7 ms (128f); verify 0.4-1.1 ms | keygen 0.3-1.7 s even at height 10 |
| State / misuse | none | none | none | **One-time keys: reusing state breaks security (THEORY, per RFC 8391/8554)**; seed-only recovery cannot restore the counter; XMSS-H10 in liboqs allows 1,023 sigs/key (MEASURED max_sigs) |
| Side channels / randomness (THEORY, not tested) | Rejection sampling, secret-dependent timing risks; hedged randomness | Floating-point Gaussian sampling is hard to make constant-time; NIST proposes fixed-point FN-DSA (excerpt) | Large number of hash calls, simple | State-update atomicity is the main implementation risk |
| Hardware wallet fit (THEORY) | Plausible | Floating point is awkward on small MCUs | 0.4-1 s signing on this x86; embedded likely far slower (unmeasured) | Needs secure non-volatile counter |
| Bitcoin-specific | pk+sig 3.7 KB witness | smallest lattice option | tiny pk, largest sig | tiny sigs, state problem; SHRINCS (draft) targets this |

Findings that are MEASURED on regtest:
- Relay policy: a single tapscript witness item up to 80 bytes is standard; 81 bytes is non-standard (`bad-witness-nonstandard`), though consensus accepts up to 520 bytes and rejects 521 (Push value size limit exceeded). So a 2,420-byte ML-DSA-44 signature must be chunked and cannot be relayed through default policy; it only confirms if a miner includes it.
- A script that only checks SHA256 of witness chunks accepts the right data and rejects a one-bit change (negative control), but verifies **no PQ signature**.

Replay/malleability, DoS and resource exhaustion (THEORY, to be tested next cycle): PQ verify costs differ by 10x (ML-DSA 16 us vs SLH-DSA-128f 1.1 ms vs ECDSA via OpenSSL 231 us); Tapscript's sigop budget (50 weight units per sig op in BIP-342, constant in script.h) would need a PQ-specific cost model. Not evaluated.

## Cycle 2 security review (self-review by the builder; NOT independent)
1. Fork opcode OP_CHECKSIGPQ (fork/0001-*.patch): (a) message is a stack item, so a valid signature over an attacker-chosen message passes: no transaction binding, any output can be redirected. Must bind to the tapscript sighash before any claim of authorisation. (b) No validation-weight charge: unbounded verification per witness byte. (c) Chunk concatenation caps (k<=6, j<=4) are ad hoc; sizes are checked exactly against ML-DSA-44 lengths before liboqs is called. (d) CScriptNum parse of j,k uses minimal encoding, errors surface as script failure; no fuzzing done. (e) liboqs is a main-branch snapshot, not a release, and is not constant-time audited here.
2. Stateful schemes: one-time-key reuse after backup restore is the core wallet hazard; the Lamport simulation shows a single reuse leaks ~75% of preimages and grinding cost falls from 2^106 (2 sigs) to 2^49 (3 sigs) attempts. This is a stand-in, not a result about SHRINCS/LMS/XMSS. SHRINCS spec forbids restoring counters and mandates the stateless path.
3. Operational: all keys synthetic; no network node was run; build used unpinned third-party apt packages (libssl-dev 3.0.2-0ubuntu1.31, libboost1.74-dev) extracted without root; SHA256 of downloads not recorded.
4. Not reviewed: side channels, hybrid signature composition, HD derivation, DoS via mempool relay.
