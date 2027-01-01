#!/bin/sh
# All parts of tests/abilities_check.gd side by side. Exit code 1 if one fails.
cd "$(dirname "$0")/.." || exit 1
out=$(mktemp -d)
for p in humans beasts plants economy powers targets edges every; do
	(timeout 300 "${GODOT:-godot}" --headless --path . -s tests/abilities_check.gd -- part=$p > "$out/$p" 2>&1; echo $? > "$out/$p.code") &
done
wait
bad=0
for p in humans beasts plants economy powers targets edges every; do
	echo "$p: $(tail -1 "$out/$p")"
	grep '^FAIL' "$out/$p"
	[ "$(cat "$out/$p.code")" = 0 ] || bad=1
done
rm -r "$out"
exit $bad
