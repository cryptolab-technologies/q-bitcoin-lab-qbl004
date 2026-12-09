# Results summary (generated; see results/*.json)

Host: AMD EPYC 9655 96-Core Processor, 1 vCPU. liboqs 0.18.0-dev, git e4d6d6ccb7b79a4e33343a7e0f6ba2cc4e343c0a (main branch snapshot, no release tag; built Release, OpenSSL off, AVX2 impls where present)

| alg | pk B | sk B | sig B | keygen us | sign us | verify us |
|---|---|---|---|---|---|---|
| ML-DSA-44 | 1312 | 2560 | 2420 | 15 | 37 | 16 |
| ML-DSA-65 | 1952 | 4032 | 3309 | 26 | 57 | 26 |
| ML-DSA-87 | 2592 | 4896 | 4627 | 38 | 70 | 38 |
| Falcon-512 | 897 | 1281 | 752 | 4438 | 152 | 30 |
| Falcon-1024 | 1793 | 2305 | 1462 | 12565 | 300 | 60 |
| Falcon-padded-512 | 897 | 1281 | 666 | 4650 | 155 | 31 |
| Falcon-padded-1024 | 1793 | 2305 | 1280 | 12493 | 298 | 59 |
| SLH_DSA_PURE_SHA2_128S | 32 | 64 | 7856 | 47958 | 366798 | 382 |
| SLH_DSA_PURE_SHA2_128F | 32 | 64 | 17088 | 756 | 17739 | 1077 |
| SLH_DSA_PURE_SHA2_192S | 48 | 96 | 16224 | 69413 | 654999 | 541 |
| SLH_DSA_PURE_SHA2_192F | 48 | 96 | 35664 | 1083 | 28498 | 1506 |
| SLH_DSA_PURE_SHA2_256S | 64 | 128 | 29792 | 45825 | 567296 | 775 |
| SLH_DSA_PURE_SHA2_256F | 64 | 128 | 49856 | 2920 | 60279 | 1601 |
| SLH_DSA_PURE_SHAKE_128S | 32 | 64 | 7856 | 94997 | 723519 | 725 |
| SLH_DSA_PURE_SHAKE_128F | 32 | 64 | 17088 | 1450 | 33910 | 2028 |
| SLH_DSA_PURE_SHAKE_256S | 64 | 128 | 29792 | 87953 | 1078296 | 1492 |
| SLH_DSA_PURE_SHAKE_256F | 64 | 128 | 49856 | 5439 | 110882 | 2946 |
| MAYO-1 | 1456 | 24 | 464 | 23 | 58 | 28 |
| MAYO-2 | 2928 | 24 | 239 | 19 | 32 | 15 |
| MAYO-3 | 2986 | 32 | 681 | 56 | 124 | 61 |
| MAYO-5 | 5554 | 40 | 964 | 142 | 277 | 146 |
| XMSS-SHA2_10_256 | 68 | 1377 | 2500 | 1705099 | 5600 | 888 |
| XMSS-SHAKE_10_256 | 68 | 1377 | 2500 | 1214464 | 4303 | 673 |
| LMS_SHA256_H5_W4 | 60 | 64 | 2352 | 9762 | 11883 | 146 |
| LMS_SHA256_H5_W8 | 60 | 64 | 1296 | 74510 | 90875 | 1237 |
| LMS_SHA256_H10_W4 | 60 | 64 | 2512 | 310646 | 360846 | 151 |
| ECDSA-secp256k1 (OpenSSL via python-cryptography | 33 | 32 | 64 (compact) / 70-72 (DER) | - | 246 | 231 |

## Tx size model (1-in 2xP2TR-out, MODEL)

| scheme | weight WU | vbytes | x P2TR key-path | max such txs / 4M WU |
|---|---|---|---|---|
| P2WPKH (ECDSA) now | 657 | 164.2 | 1.07 | 6088 |
| P2TR key-path (Schnorr) now | 616 | 154.0 | 1.0 | 6493 |
| ML-DSA-44 (hypothetical PQ leaf) | 4295 | 1073.8 | 6.97 | 931 |
| ML-DSA-65 (hypothetical PQ leaf) | 5824 | 1456.0 | 9.45 | 686 |
| ML-DSA-87 (hypothetical PQ leaf) | 7782 | 1945.5 | 12.63 | 514 |
| Falcon-512 (hypothetical PQ leaf) | 2212 | 553.0 | 3.59 | 1808 |
| Falcon-1024 (hypothetical PQ leaf) | 3818 | 954.5 | 6.2 | 1047 |
| Falcon-padded-512 (hypothetical PQ leaf) | 2126 | 531.5 | 3.45 | 1881 |
| Falcon-padded-1024 (hypothetical PQ leaf) | 3636 | 909.0 | 5.9 | 1100 |
| SLH_DSA_PURE_SHA2_128S (hypothetical PQ leaf) | 8447 | 2111.8 | 13.71 | 473 |
| SLH_DSA_PURE_SHA2_128F (hypothetical PQ leaf) | 17679 | 4419.8 | 28.7 | 226 |
| SLH_DSA_PURE_SHA2_192S (hypothetical PQ leaf) | 16831 | 4207.8 | 27.32 | 237 |
| SLH_DSA_PURE_SHA2_192F (hypothetical PQ leaf) | 36271 | 9067.8 | 58.88 | 110 |
| SLH_DSA_PURE_SHA2_256S (hypothetical PQ leaf) | 30415 | 7603.8 | 49.38 | 131 |
| SLH_DSA_PURE_SHA2_256F (hypothetical PQ leaf) | 50479 | 12619.8 | 81.95 | 79 |
| SLH_DSA_PURE_SHAKE_128S (hypothetical PQ leaf) | 8447 | 2111.8 | 13.71 | 473 |
| SLH_DSA_PURE_SHAKE_128F (hypothetical PQ leaf) | 17679 | 4419.8 | 28.7 | 226 |
| SLH_DSA_PURE_SHAKE_256S (hypothetical PQ leaf) | 30415 | 7603.8 | 49.38 | 131 |
| SLH_DSA_PURE_SHAKE_256F (hypothetical PQ leaf) | 50479 | 12619.8 | 81.95 | 79 |
| MAYO-1 (hypothetical PQ leaf) | 2483 | 620.8 | 4.03 | 1610 |
| MAYO-2 (hypothetical PQ leaf) | 3728 | 932.0 | 6.05 | 1072 |
| MAYO-3 (hypothetical PQ leaf) | 4230 | 1057.5 | 6.87 | 945 |
| MAYO-5 (hypothetical PQ leaf) | 7081 | 1770.2 | 11.5 | 564 |
| XMSS-SHA2_10_256 (hypothetical PQ leaf) | 3127 | 781.8 | 5.08 | 1279 |
| XMSS-SHAKE_10_256 (hypothetical PQ leaf) | 3127 | 781.8 | 5.08 | 1279 |
| LMS_SHA256_H5_W4 (hypothetical PQ leaf) | 2971 | 742.8 | 4.82 | 1346 |
| LMS_SHA256_H5_W8 (hypothetical PQ leaf) | 1915 | 478.8 | 3.11 | 2088 |
| LMS_SHA256_H10_W4 (hypothetical PQ leaf) | 3131 | 782.8 | 5.08 | 1277 |
| Schnorr+ML-DSA-44 hybrid (hypothetical) | 4395 | 1098.8 | 7.13 | 910 |
| Schnorr+Falcon-512 hybrid (hypothetical) | 2312 | 578.0 | 3.75 | 1730 |
