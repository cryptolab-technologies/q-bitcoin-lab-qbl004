#!/bin/sh
# Reproduce the lab on a clean Linux host (1 vCPU / 2 GB is enough). Nothing is pushed or published.
set -e
git clone --depth 1 https://github.com/open-quantum-safe/liboqs ~/build/liboqs   # pinned in results/bench_pq.json: e4d6d6ccb7b79a4e33343a7e0f6ba2cc4e343c0a
cd ~/build/liboqs && git checkout e4d6d6ccb7b79a4e33343a7e0f6ba2cc4e343c0a && mkdir -p build && cd build
cmake .. -DOQS_MINIMAL_BUILD="SIG_ml_dsa;SIG_falcon;SIG_slh_dsa;SIG_mayo;SIG_STFL_XMSS;SIG_STFL_LMS" \
  -DOQS_ENABLE_SIG_STFL_XMSS=ON -DOQS_ENABLE_SIG_STFL_LMS=ON -DOQS_HAZARDOUS_EXPERIMENTAL_ENABLE_SIG_STFL_KEY_SIG_GEN=ON \
  -DOQS_USE_OPENSSL=OFF -DOQS_BUILD_ONLY_LIB=ON -DOQS_DIST_BUILD=OFF -DBUILD_SHARED_LIBS=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=$HOME/oqs-install
make -j2 && make install
# Bitcoin Core 32.1 (sha256 checked against bitcoincore.org SHA256SUMS; GPG signature NOT verified in this lab run)
cd ~ && curl -sO https://bitcoincore.org/bin/bitcoin-core-32.1/bitcoin-32.1-x86_64-linux-gnu.tar.gz
echo "61545c17c3120fb7412f896d248b11993af04ec8817aad3649c55b2afb044963  bitcoin-32.1-x86_64-linux-gnu.tar.gz" | sha256sum -c && tar xzf bitcoin-32.1-x86_64-linux-gnu.tar.gz
cd - && gcc -O2 -I$HOME/oqs-install/include src/oqs_bench.c -L$HOME/oqs-install/lib -loqs -lpthread -o oqs_bench
python3 scripts/run_bench.py && python3 scripts/txmodel.py && python3 scripts/regtest_lab.py && python3 -m pytest -q tests
