#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
work="$(cd "$here/../../../.." && pwd)"
game="$work/project/chongqing_godot_v05"
out="${1:?Supply an empty build directory}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
blender="${BLENDER_BIN:-blender}"
godot="${GODOT_BIN:-godot}"
"$blender" -b -t 2 --factory-startup --python-exit-code 1 -P "$here/build.py" -- "$out" > "$out/build.log" 2>&1
for pair in 'one-campus:school_court' 'one-campus-grade:district_500'; do
  name="${pair%:*}"; folder="${pair#*:}"
  "$blender" -b -t 1 "$out/$name.blend" --python-exit-code 1 -P "$here/reopen.py" -- "$out/reopen-$name.json"
  cp "$out/$name.blend" "$here/.$name.blend.new"
  mv "$here/.$name.blend.new" "$here/$name.blend"
  for ext in glb json; do
    cp "$out/$name.$ext" "$game/assets/$folder/.$name.$ext.new"
    mv "$game/assets/$folder/.$name.$ext.new" "$game/assets/$folder/$name.$ext"
  done
done
"$godot" --headless --editor --path "$game" --import --log-file "$out/import.log"
