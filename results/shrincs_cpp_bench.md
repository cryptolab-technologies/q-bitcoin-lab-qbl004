# SHRINCS benchmark (MEASURED, single run, indicative only)
Implementation: BlockstreamResearch/shrincs-cpp commit 7643d9530c568f8671b21b9502e51bd9722b2e8d (2026-05-01), built -O3 with OpenSSL 3.0.2, tests/bench.cpp unmodified, 1 vCPU AMD EPYC 9655 VM.
Stateful sign 54.06 ms, stateful verify 0.128 ms, stateless sign 489.6 ms, stateless verify 0.536 ms.
Caveats: one run, no repetitions; the repo says it is unaudited WIP; it predates the spec change that altered the stateful grinding hash (per AppliedPQC/shrincs-rs README, upstream issue #62), so it may not match current shrincs-bip; no test vectors cross-checked here; signature sizes not yet measured. Compare shrincs-rs's own claim (0.18 ms / 1.1 ms verify), not reproduced here (no Rust toolchain installed).
