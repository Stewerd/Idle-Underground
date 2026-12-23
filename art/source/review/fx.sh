#!/bin/bash
# usage: r.sh key=val ...   renders in the current checkout
export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
exec xvfb-run -a -s "-screen 0 640x480x24" godot --path . --resolution 320x240 --fixed-fps 30 --rendering-method mobile --script art/source/review/fx.gd -- "$@"
