# BIP-360 / BIP-361 status check (checked 2026-12-09 WAT, primary sources)

Rule applied: drafts are proposals, never active protocol.

| Item | Primary source | What it says (verified by reading it) |
|---|---|---|
| BIP-360 "Pay-to-Merkle-Root (P2MR)" | https://raw.githubusercontent.com/bitcoin/bips/master/bip-0360.mediawiki | Header: Status **Draft**, Layer Consensus (soft fork), Version 0.13.0, Assigned 2024-12-18. A P2TR-like output (witness v2, bc1z) with the key path removed. It contains **no PQ signature algorithm**: text says ML-DSA/SLH-DSA "should be scrutinized" and PQ signatures are future work. Control block is 1+32m bytes. |
| BIP-361 "Post Quantum Migration and Legacy Signature Sunset" | https://raw.githubusercontent.com/bitcoin/bips/master/bip-0361.mediawiki | Header: Status **Draft**, Type Informational (header also says Layer: Consensus), Assigned 2026-02-11. "Requires: TBD Post Quantum Signature BIP". Phase A: forbid sends to quantum-vulnerable outputs (~160,000 blocks after activation). Phase B: flag-day restriction of ECDSA/Schnorr spends 2 years after Phase A. Its factual claims (e.g. "over 34% of all bitcoin have revealed a public key", CRQC timelines) are the authors' claims; Crypto Lab has NOT verified them. |
| BIPs index | https://raw.githubusercontent.com/bitcoin/bips/master/README.mediawiki | Lists 360 and 361 as Draft. |
| Bitcoin Core implementation | https://raw.githubusercontent.com/bitcoin/bitcoin/master/src/script/interpreter.cpp | grep for P2MR / witness-v2 handling: 0 matches on master on 2026-12-09. |
| Core release notes 32.1 | https://bitcoincore.org/en/releases/32.1/ | No mention of P2MR, BIP-360 or quantum (grep count 0). Weak evidence (page text only). |
| Third-party Core PRs (all CLOSED, none merged) | https://github.com/bitcoin/bitcoin/pull/35106 (and 35107/35108/35109), /pull/33163, /pull/37107, /pull/37129 | Individual contributors' prototypes. #37129 (2026-12-06) "ML-DSA-65 witness v2 (P2PQ) prototype for discussion, not a merge request". #37107 (2026-12-04) regtest-only ML-DSA-65 authorization. We read titles/descriptions only; we did NOT review their code. |
| SHRINCS | https://github.com/SHRINCS/shrincs-bip ; https://nickler.ninja/blog/2026/08/26/bip-shrincs/ | Draft BIP text (BIP number "?"), cryptography only; "Using SHRINCS in Bitcoin Script will require a separate BIP"; marked experimental, security proofs forthcoming. |

**Conclusion:** neither BIP is activated or implemented in a released Bitcoin Core. BIP-361 depends on a PQ-signature BIP that does not exist yet. Any claim that Bitcoin "has" a PQ output type is false as of this check.
