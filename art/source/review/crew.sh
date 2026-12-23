#!/bin/sh
# Import what changed, then render with crew.gd: art/source/review/crew.sh <out.png> <WxH> who=... clip=... n=...
cd "$(dirname "$0")/../../.." || exit 1
out=$1; size=$2; shift 2
flock /tmp/crew_godot.lock sh -c 'godot --headless --import >/tmp/crew_import.log 2>&1; python3 art/source/build/import_crew.py; godot --headless --import >>/tmp/crew_import.log 2>&1'
xvfb-run -a -s "-screen 0 2400x1600x24" godot --path . --rendering-method mobile --resolution "$size" --script art/source/review/crew.gd -- out="$out" "$@" 2>&1 | grep -E "ERROR|NO CLIP" | grep -v "status < 0" | head
