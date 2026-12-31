#!/bin/sh
# All scenes side by side, one process each, three at a time: tools/sim_bench.sh [ticks=400] [runs=2]
cd "$(dirname "$0")/.." || exit 1
godot --version > /dev/null || exit 1
for s in goal battle march waves idle economy; do echo $s; done | xargs -P 3 -I{} sh -c '
	godot --headless --path . -s tools/sim_bench.gd -- {} "$@" 2>&1 | grep -v "^Godot\|^$" > /tmp/sim_bench_{}.txt' _ "$@"
head -1 /tmp/sim_bench_goal.txt
for s in battle goal march economy idle waves; do grep -v "^ms " /tmp/sim_bench_$s.txt; done
