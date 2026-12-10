# Results summary (cycle 2, regenerated; see results/*.json)
Host: AMD EPYC 9655, 1 vCPU shared VM. liboqs e4d6d6cc (main snapshot), OpenSSL ON, XMSS+LMS ON, KEY_SIG_GEN ON. Medians. Cycle-1 data in results_cycle1/ (superseded for stateful rows).

| alg | pk B | sk B | sig B | keygen us | sign us | verify us |
|---|---|---|---|---|---|---|
| ML-DSA-44 | 1312 | 2560 | 2420 | 12 | 34 | 13.3 |
| ML-DSA-65 | 1952 | 4032 | 3309 | 22 | 57 | 22.1 |
| ML-DSA-87 | 2592 | 4896 | 4627 | 31 | 65 | 31.3 |
| Falcon-512 | 897 | 1281 | 752 | 4370 | 160 | 31.3 |
| Falcon-1024 | 1793 | 2305 | 1462 | 13699 | 325 | 60.1 |
| Falcon-padded-512 | 897 | 1281 | 666 | 4568 | 160 | 30.3 |
| Falcon-padded-1024 | 1793 | 2305 | 1280 | 12200 | 310 | 59.6 |
| SLH_DSA_PURE_SHA2_128S | 32 | 64 | 7856 | 39482 | 303977 | 307.8 |
| SLH_DSA_PURE_SHA2_128F | 32 | 64 | 17088 | 629 | 14678 | 893.9 |
| SLH_DSA_PURE_SHA2_192S | 48 | 96 | 16224 | 59754 | 553334 | 470.3 |
| SLH_DSA_PURE_SHA2_192F | 48 | 96 | 35664 | 914 | 24289 | 1308.5 |
| SLH_DSA_PURE_SHA2_256S | 64 | 128 | 29792 | 39148 | 503548 | 705.5 |
| SLH_DSA_PURE_SHA2_256F | 64 | 128 | 49856 | 2487 | 49992 | 1341.7 |
| SLH_DSA_PURE_SHAKE_128S | 32 | 64 | 7856 | 73096 | 563000 | 504.7 |
| SLH_DSA_PURE_SHAKE_128F | 32 | 64 | 17088 | 1109 | 26016 | 1535.2 |
| SLH_DSA_PURE_SHAKE_256S | 64 | 128 | 29792 | 73519 | 856694 | 1202.8 |
| SLH_DSA_PURE_SHAKE_256F | 64 | 128 | 49856 | 4214 | 88993 | 2282.9 |
| MAYO-1 | 1456 | 24 | 464 | 26 | 72 | 31.8 |
| MAYO-2 | 2928 | 24 | 239 | 21 | 37 | 14.7 |
| MAYO-3 | 2986 | 32 | 681 | 69 | 175 | 72.3 |
| MAYO-5 | 5554 | 40 | 964 | 156 | 328 | 156.1 |
| XMSS-SHA2_10_256 | 68 | 1377 | 2500 | 509792 | 1700 | 268.8 |
| XMSS-SHAKE_10_256 | 68 | 1377 | 2500 | 808192 | 2658 | 436.8 |
| LMS_SHA256_H5_W4 | 60 | 64 | 2352 | 4232 | 3849 | 47.6 |
| LMS_SHA256_H5_W8 | 60 | 64 | 1296 | 27399 | 31268 | 384.3 |
| LMS_SHA256_H10_W4 | 60 | 64 | 2512 | 105357 | 120392 | 50.6 |
| LMS_SHA256_H10_W8 | 60 | 64 | 1456 | 807705 | 860127 | 390.5 |
| LMS_SHA256_H15_W4 | 60 | 64 | 2672 | 3215864 | 3775279 | 53.5 |
| ECDSA-secp256k1 (OpenSSL via python-cryp | 33 | 32 | 64 (compact) / 70-72 (DER) | - | 246 | 230.1 |

libsecp256k1 baseline: ECDSA verify 31.6 us, Schnorr verify 32.7 us (results/secp_baseline.json).
Tx-size model unchanged from cycle 1 (results/txsize_model.json). DoS model: docs/DOS_WEIGHT.md.
Skipped: XMSS-SHA2_16_256; XMSS-SHA2_20_256; LMS_SHA256_H20_W8; LMS_SHA256_H25_W8
