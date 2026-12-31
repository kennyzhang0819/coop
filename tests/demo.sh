#!/bin/sh
# All parts of tests/demo_check.gd side by side. Exit code 1 if one fails.
cd "$(dirname "$0")/.." || exit 1
out=$(mktemp -d)
for p in styles scenes tools maps measure; do
	(timeout 300 "${GODOT:-godot}" --headless --path . -s tests/demo_check.gd -- part=$p > "$out/$p" 2>&1; echo $? > "$out/$p.code") &
done
wait
bad=0
for p in styles scenes tools maps measure; do
	echo "$p: $(grep '^all good\|failed$' "$out/$p" || echo 'did not finish')"
	grep '^FAIL\|^SCRIPT ERROR' "$out/$p" && bad=1 # a script error alone does not fail a check
	[ "$(cat "$out/$p.code")" = 0 ] || bad=1
done
rm -r "$out"
exit $bad
