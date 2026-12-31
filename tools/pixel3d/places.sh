#!/bin/bash
# places.sh <folder> [maps]: a picture of every sight and region of each map, and places-<map>.jpg with all of them. About 25 s a map.
cd "$(dirname "$0")/../.." || exit 1
D=$1; shift; [ $# = 0 ] && set -- foundry moor mesa
mkdir -p "$D"
for m in "$@"; do for half in 0 1; do echo "$m $half"; done; done | xargs -P 4 -L1 sh -c 'timeout 170 xvfb-run -a -s "-screen 0 1280x720x24" godot --audio-driver Dummy --path . --resolution 1280x720 -s tools/pixel3d/shot.gd -- map=$1 scene=none $(python3 tools/pixel3d/places.py args $1 "$0" $2) > /dev/null 2>&1' "$D"
for m in "$@"; do python3 tools/pixel3d/places.py sheet "$m" "$D"; done
