#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
work="$(cd "$here/../../../.." && pwd)"
game="$work/project/chongqing_godot_v05"
assets="$game/assets/district_500"
out="${1:?Supply a fresh output directory}"
mkdir "$out"; out="$(cd "$out" && pwd)"
engine="${GODOT_BIN:-godot}"
packs=("$assets"/{district-cells,zhongxing-r002-cells,matijie-r066-cells,liangting-shop-cells,school-sidewalk-cells,podium09-cells,corner10-cells,school-court-cells,guoco-low-street-cells,dec03-street-cells}.zip)
if [[ -d "$game/.cq_district_cells" ]]; then mv "$game/.cq_district_cells" "$out/previous-loose"; fi
python "$here/../matijie_r066/cell_hashes.py" "$out/parent.json" "${packs[@]}"
CQ_QA_DIR="$out" "$engine" --headless --fixed-fps 60 --path "$game" --log-file "$out/engine.log" --script "$here/../cells/bake.gd" -- --explore-500 --day-one-test --qa-still-frames --qa-bake-cells --qa-delta-hashes="$out/parent.json"
mv "$game/.cq_district_cells" "$out/loose"
python "$here/../matijie_r066/cell_hashes.py" "$out/verified.json" "${packs[@]}" "$out/district-cells-delta.zip" --loose "$out/loose"
cp "$out/district-cells-delta.zip" "$assets/.one-campus-cells.zip.new"
mv "$assets/.one-campus-cells.zip.new" "$assets/one-campus-cells.zip"
