# Literature / prior-art database (Division C, first cycle)
Every URL below was fetched or returned HTTP 200 during this run unless marked. "Read" = we read the content; "listed" = only confirmed it exists.

| Topic | Source | Status in this lab |
|---|---|---|
| BIP-340 Schnorr, BIP-341 Taproot, BIP-342 Tapscript, BIP-32 | https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki ; .../bip-0341.mediawiki ; .../bip-0342.mediawiki ; .../bip-0032.mediawiki | listed (HTTP 200); consensus behaviour checked empirically on regtest instead |
| BIP-360 P2MR | https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki | read (see BIP_STATUS.md) |
| BIP-361 migration/sunset | https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki | read |
| SHRINCS draft BIP | https://github.com/SHRINCS/shrincs-bip | listed; search excerpt + author blog read; NOT implemented or benchmarked here |
| SHRINCS announcement (J. Nick, 2026-08-26) | https://nickler.ninja/blog/2026/08/26/bip-shrincs/ | read. Quotes: stateful sigs 548-4,619 B, stateless 5,777 B (may change); SHRIMPS ~2.5 KB for multi-device |
| SHRINCS parameter search (Blockstream) | https://blog.blockstream.com/searching-for-shrincs-parameters | read. Stateful from 324 B (+~16 B/sig), stateless fallback ~5.7 KB, vs SLH-DSA-128s 7,856 B; "25,935 candidates" |
| bitcoin-dev announcement | https://groups.google.com/g/bitcoindev/c/HbVboXIFiG8/m/aWeHyM3CCgAJ | listed; excerpt says "Do NOT use in production" |
| FIPS 204 (ML-DSA) | https://csrc.nist.gov/pubs/fips/204/final | HTTP 200 at first check, 503 on a re-check (transient); sizes cross-checked against liboqs output (tests) |
| FIPS 205 (SLH-DSA) | https://csrc.nist.gov/pubs/fips/205/final | same as above |
| NIST SP 800-208 (stateful hash-based sigs) | https://csrc.nist.gov/pubs/sp/800/208/final | same as above; not read in detail |
| XMSS RFC 8391 / LMS RFC 8554 | https://www.rfc-editor.org/rfc/rfc8391.html ; https://www.rfc-editor.org/rfc/rfc8554.html | listed (HTTP 200); implementation used is liboqs's |
| FN-DSA / FIPS 206 status | https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/7z-y5qp-W2Y/m/McsSfzEgAAAJ (NIST pqc-forum, 2026-09-28 "New plan for FN-DSA"); secondary: https://hadamard.com/post-quantum-tracker/nist-fn-dsa/ | search excerpts read: FIPS 206 not published; no public draft as of Dec 2026 per the secondary sources; NIST proposes a fixed-point FN-DSA. Not independently confirmed from nist.gov. |
| liboqs | https://github.com/open-quantum-safe/liboqs | built from commit e4d6d6cc (main snapshot, "0.18.0-dev"; no release tag) |
| Bitcoin Core v32.1.0 | https://bitcoincore.org/bin/bitcoin-core-32.1/ | binary sha256 matches SHA256SUMS; GPG signature not verified |
| Core Taproot/tapscript limits | https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/policy/policy.h ; .../src/script/script.h | read: MAX_SCRIPT_ELEMENT_SIZE 520; MAX_STANDARD_TX_WEIGHT 400,000; policy constant naming P2WSH item limit 80. Tapscript item policy limit determined empirically (E3) |
| Core PRs 35106-35109, 33163, 37107, 37129 | https://github.com/bitcoin/bitcoin/pull/37129 etc. | metadata read, closed/unmerged, code not reviewed |

Not yet covered (gap): SHRIMPS, libshrincs, SQIsign/other on-ramp schemes, lattice aggregation research, Lightning/other-chain implications, exchange/custodian migration literature, OP_CAT/CSFS-based hash-signature script proposals.
