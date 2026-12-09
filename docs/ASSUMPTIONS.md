# Assumptions and labels
- LABELS: MEASURED (liboqs or regtest on this host), MODEL (arithmetic from BIP-141 weights), THEORY (reasoning, not tested), PUBLISHED (from a cited source, not reproduced).
- Tx model: 1 input, 2 outputs of 31 B (P2WPKH) or 43 B (P2TR/P2WSH/hypothetical PQ 32-byte-commitment) as noted; table in results uses 2xP2TR outputs for every row. ECDSA DER sig 71 B assumed.
- Hypothetical PQ leaf: witness [sig, script=<pk> + 1 opcode, 1-byte control block (BIP-360-style)], single leaf; no PQ opcode exists. Items >520 B would not pass today's consensus.
- Hybrid: Schnorr + PQ in the same script, sizes added (MODEL).
- Message signed is 32 bytes (a sighash-sized digest). liboqs "pure" SLH-DSA variants used; context string empty.
- Stateful: liboqs state-store callback is a no-op counter; real wallets need durable, atomic state writes before releasing a signature (THEORY).
- Keys are fresh random synthetic keys generated per run; none persisted. Regtest only, isolated node (no listening, no peers).
