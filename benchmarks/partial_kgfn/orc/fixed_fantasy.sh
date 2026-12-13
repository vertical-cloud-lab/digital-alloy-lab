#!/bin/bash
# Issue 343, ready to run on ORC: EIFN fantasy models with the fixed conditioning
# (mcmc_network.condition_noiseless) and local starts, q = 2, 4 and 8, 48 seeds. It pairs
# with the MC-pending runs with local starts already in results/step3/eifn/q*/pending_local_*
# (same initial designs and NUTS fits, same code path; the helper reproduces those runs' raw
# samples). The hosted run on PR 381 did seeds 0-14 at q = 2 and 4 on a GitHub runner
# (../results/mcmc_batch/fixed_fantasy/), where the exact method ended level with MC pending
# points at q = 2 and ahead at q = 4; this extends that to 48 seeds and q = 8.
#
# From a claude-orc session, with a fresh session folder and a pushed commit SHA of PR 381:
#   git archive -o /tmp/code.tar SHA benchmarks
#   ssh orc 'bash -lc "mkdir -p ~/dal_hpc/runs/<folder>"'; scp /tmp/code.tar orc:dal_hpc/runs/<folder>/
#   ssh orc 'bash -lc "cd ~/dal_hpc/runs/<folder> && mkdir -p x && tar -xf code.tar -C x && \
#       RUN=\$PWD bash x/benchmarks/partial_kgfn/orc/fixed_fantasy.sh SHA < code.tar"'
# Then `RUN=... bash orc.sh status`, and fetch.sh / analyze.py as in RESULTS.md.
#
# Each array task runs the three q of one seed on three cores; ORC's earlier fantasy runs with
# local starts took 524-660 s of compute each, so 2 h is ample.
set -eo pipefail
: "${RUN:?set RUN to the session folder}"
SHA="${1:?usage: RUN=... fixed_fantasy.sh SHA < code.tar}"
here="$(cd "$(dirname "$0")" && pwd)"
bash "$here/orc.sh" setup < /dev/null
bash "$here/orc.sh" code "$SHA"                 # reads the tarball from stdin
d="$RUN/code/${SHA:0:12}"
bash "$here/orc.sh" seed-inputs "$SHA" < /dev/null  # seeds 0-11 (the hosted run's fits) and optimum.json
# seeds 12-47: the initial fits ORC made on 2026-12-12, committed with their draws, so no refit
cp -n "$d/benchmarks/partial_kgfn/orc/results/step3/init/"seed*.json "$RUN/out/step3/init/"
ls "$RUN/out/step3/init"/seed*.json | wc -l    # expect 48
RUNS="fantasy:2:saas fantasy:4:saas fantasy:8:saas" RUNTAG=_local TAG=_fixed_fantasy \
EXTRA="--local-starts --no-wilson" TIME=02:00:00 CPUS=3 MEM=24G \
    bash "$here/orc.sh" submit step3 "$SHA" eifn 0-47 < /dev/null
