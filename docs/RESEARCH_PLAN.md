# QBL-004 research plan (post-quantum Bitcoin security engineering)
Cycle 1 (done, this repo): liboqs benchmark harness; tx-size/block-space model; Bitcoin Core 32.1 regtest lab with PQ-sized witness spends and policy/consensus probes; BIP-360/361 status check; initial security evaluation; gap register; verification plan.
Cycle 2 candidates (need no approval unless noted): SHRINCS/libshrincs benchmark; libsecp256k1 baseline; ARM benchmarks; throughput/DoS model for PQ verification in a block; a private regtest-only Core fork adding a PQ verification path (approval: forking Core code; nothing published); wallet recovery/migration workflow on regtest with synthetic seeds; BIP-32 derivation options for PQ keys; exposed-key statistics from a read-only chain source.
Dependencies: A (QBL-002) and B (QBL-003) supply the timeline/scenario model; none was available to this division in cycle 1, so no urgency claims are made here.
Rules: synthetic keys only, test coins only, no mainnet, no external testing, nothing pushed or published, no spending.
Required founder decisions: publication (GitHub/paper), any fork of Core, any paid compute.
