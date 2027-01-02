#!/bin/sh
# Every check, four side by side; about a minute on four cores, three the very first time on a machine, which packs the pictures of the land. sh tests/all.sh [word ...]: only those whose name has one of the words.
# A script error, or a file that cannot be loaded, fails a check, whatever the check itself says. speed_check measures time, so it runs alone at the end.
cd "$(dirname "$0")/.." || exit 1
out=$(mktemp -d)
GODOT="${GODOT:-godot}"
export GODOT out
list() {
	for f in tests/*_check.gd; do
		n=$(basename "$f" _check.gd)
		case $n in
			speed) ;;
			nodes) for p in marshal shepherd gardener hunger; do echo "$n me=$p"; done ;;
			abilities) for p in humans beasts plants economy pieces powers targets edges every camps leaders; do echo "$n part=$p"; done ;;
			controls) for p in marshal army beasts plants; do for s in 1280x720 2560x1440; do echo "$n part=$p size=$s"; done; done ;;
			demo) for p in scenes maps measure tools battle; do echo "$n part=$p"; done ;;
			effects) for p in tables clips; do echo "$n part=$p"; done ;; # shots has its other parts, and more
			shots) for p in battle kinds data; do echo "$n part=$p"; done ;;
			stand) for p in rules idle; do echo "$n part=$p"; done ;;
			mission) for p in rules idle won push; do echo "$n part=$p"; done ;;
			long_night|old_bell) for p in rules idle won push; do echo "$n part=$p"; done ;;
			hunt) for p in rules run keys; do echo "$n part=$p"; done ;;
			paths) for p in open narrow fight maps view; do echo "$n part=$p"; done ;;
			view3d) for m in trains nights bell; do echo "$n map=$m"; done ;;
			painted) for m in moor foundry mesa; do echo "$n map=$m"; done ;;
			targeting) for m in moor foundry mesa; do echo "$n map=$m"; done ;;
			*) echo "$n" ;;
		esac
	done
	echo speed
}
cat > "$out/one" <<'ONE'
#!/bin/sh
n=$1; shift
log="$out/$(echo "$n $*" | tr ' /=' '___')"
t=$(date +%s)
timeout 250 "$GODOT" --headless --path . -s "tests/${n}_check.gd" -- "$@" > "$log" 2>&1
code=$?
if [ $code = 0 ] && ! grep -q 'SCRIPT ERROR\|Parse Error\|Cannot load' "$log"; then
	echo "ok    $n $* ($(($(date +%s) - t)) s)"
else
	echo "FAIL  $n $* (code $code)"
	grep '^FAIL\|SCRIPT ERROR\|Parse Error\|Cannot load' "$log" | sort | uniq -c | head -12
	echo 1 > "$out/bad"
fi
ONE
chmod +x "$out/one"
words=$(echo "$*" | tr ' ' '|')
list | grep -E "${words:-.}" | awk '{print (/^(paths part=maps|painted|demo|shots|bigmap|effects)/ ? 0 : 1), $0}' | sort -s -n -k1,1 | cut -d' ' -f2- > "$out/list" # the long ones first
grep -v '^speed' "$out/list" | xargs -P "${JOBS:-4}" -L 1 "$out/one"
grep -q '^speed' "$out/list" && "$out/one" speed
if [ -f "$out/bad" ]; then echo "something failed"; rm -r "$out"; exit 1; fi
rm -r "$out"
echo "all good"
