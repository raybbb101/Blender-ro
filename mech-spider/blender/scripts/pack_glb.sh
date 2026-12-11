#!/bin/sh
# compress the Blender GLB for the web viewer (needs: npm i @gltf-transform/cli in $GT)
set -e
GT=${GT:-/home/claude/gt}; IN=${1:-/home/claude/work/web/spider.glb}; OUT=/mnt/project-files/mech-spider/web
cd $GT
npx gltf-transform dedup $IN /tmp/s1.glb
npx gltf-transform quantize /tmp/s1.glb /tmp/s2.glb --quantize-position 16 --quantize-normal 10 --quantize-texcoord 12
npx gltf-transform prune /tmp/s2.glb $OUT/spider.glb --keep-leaves true --keep-attributes true
base64 -w0 $OUT/spider.glb > $OUT/spider.glb.txt
ls -la $OUT
