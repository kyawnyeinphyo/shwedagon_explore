#!/bin/bash
# usage: blender/all.sh [name ...]   builds every piece, four at a time
cd "$(dirname "$0")/.."; export LOG=${LOG:-$(mktemp -d)} THR=3
$(ls /Applications/Blender.app/Contents/Resources/*/python/bin/python3.* | head -1) blender/layout.py || exit 1
for n in ${*:-site stupa bay13 bay15 bay24 bay32 mwalk mwalk2 wwalk wwalk2 mpray wpray msit wsit monk gate gateE gateN gateW chinthe hall tazL tazM tazS shrine bimage bimagem bimagelo zedi zediw topporch topporchr spire lamp palm palm_hi treea treea_hi treea_far treeb treeb_hi treeb_far treec treec_hi treec_far post rack bell bellframe tazB well inscr foot bodhi aung potplant donate waterpots}; do echo $n; done | xargs -P 4 -n 1 bash blender/one.sh
