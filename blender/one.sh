#!/bin/bash
# builds one piece; log goes to $LOG
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/build.py -- "$1" > "$LOG/$1.log" 2>&1
grep -E 'EXPORT|t geom|gate top|Error|line [0-9]+' "$LOG/$1.log" | tail -6 | sed "s/^/$1: /"
