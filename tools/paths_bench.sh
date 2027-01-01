#!/bin/sh
# All scenes of walking side by side, one process each: tools/paths_bench.sh [short|maps|all] [out=/tmp/paths.txt] [at a time=4]
cd "$(dirname "$0")/.." || exit 1
godot --version > /dev/null || exit 1
what=${1:-all}; out=${2:-/tmp/paths.txt}
dir=$(mktemp -d)
names=$(godot --headless --path . -s tools/paths_bench.gd -- "$what" list 2>/dev/null | grep '^[a-z]*[0-9_]*$')
echo "$names" | xargs -P "${3:-4}" -I{} sh -c "timeout 600 godot --headless --path . -s tools/paths_bench.gd -- {} json=$dir/{}.json 2>&1 | grep -v '^Godot\|^\$' > $dir/{}.txt"
first=1
for n in $names; do
	if [ $first = 1 ]; then head -1 "$dir/$n.txt"; first=0; fi
	tail -n +2 "$dir/$n.txt"
done | tee "$out"
rm -r "$dir"
