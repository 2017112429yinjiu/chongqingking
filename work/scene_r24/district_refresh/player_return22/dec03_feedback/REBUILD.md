# 从 Blender 源重建

从仓库根目录操作。使用 Blender 4.3.2、Godot 4.6.3、Python、Pillow、NumPy 和项目既有 LFS 材料。请用独立制作检出和新输出目录。安装的游戏资源均按相同的 `res://` 路径导入。

```bash
s="$PWD/work/scene_r24/district_refresh/player_return22"
g="$PWD/work/project/chongqing_godot_v05"
a="$g/assets/district_500"
d="$s/dec03_feedback"
out=$(mktemp -d)
python "$s/school_court/textures.py" "$out/textures"
blender -b --factory-startup --python-exit-code 1 -P "$s/school_court/build.py" -- "$out"
cp "$out/school-court.glb" "$g/assets/school_court/"
cp "$out/school-court.blend" "$s/school_court/"
for group in campus streets; do
  blender -b --factory-startup --python-exit-code 1 -P "$d/build.py" -- "$group" "$out"
  cp "$out/dec03-$group.blend" "$d/"
  cp "$out/dec03-$group.glb" "$out/dec03-$group.json" "$a/"
done
blender -b --factory-startup --python-exit-code 1 -P "$d/assemble.py" -- "$d/district-review.blend"
godot --headless --editor --path "$g" --import
```

`support.json` 保存父版在正常场景内量得的三角面、楼底和墙缘，制作脚本据此求交。脚点和地表单位为米，坐标顺序为东、北、上。可在父版 `2467cc845f8d2658ef56fc56b7e85aa1339588cd` 的正常游戏工程重新测量。测量脚本和提取脚本取自本目录，提取脚本需要 NumPy 和 Shapely。

```bash
mkdir "$out/measure"
CQ_QA_DIR="$out/measure" godot --headless --fixed-fps 60 --path "$parent_game" --script "$d/measure_parent.gd" -- --explore-500 --day-one-test --qa-still-frames --qa-full-detail --player-return=school-front
python "$d/extract_support.py" "$out/measure" "$parent_game" "$out/support.json"
cmp "$out/support.json" "$d/support.json"
```

分格烘焙使用前九个发布包的叠加顺序。引擎输出包括完整的临时分格目录和相对父版的增量 ZIP。归档的正式增量已经内置于本分支。以下步骤在新制作检出中执行，临时目录可留作核对。

```bash
packs=("$a"/{district-cells,zhongxing-r002-cells,matijie-r066-cells,liangting-shop-cells,school-sidewalk-cells,podium09-cells,corner10-cells,school-court-cells,guoco-low-street-cells}.zip)
python "$s/matijie_r066/cell_hashes.py" "$out/parent-hashes.json" "${packs[@]}"
mkdir "$out/bake"
CQ_QA_DIR="$out/bake" godot --headless --fixed-fps 60 --path "$g" --script "$s/cells/bake.gd" -- --explore-500 --day-one-test --qa-bake-cells --qa-delta-hashes="$out/parent-hashes.json"
mv "$g/.cq_district_cells" "$out/bake/loose"
cp "$out/bake/district-cells-delta.zip" "$a/dec03-street-cells.zip"
python "$s/matijie_r066/cell_hashes.py" "$out/bake/verified.json" "${packs[@]}" "$a/dec03-street-cells.zip" --loose "$out/bake/loose"
```

`verify.ps1` 在安装后的工程上重跑校门与马蹄街行走、材质和碰撞抽查、分页往返及两套原生机位。取景时让分格系统跟随当前相机。角色实走另行记录，沿同一角色的普通物理输入完成去回。

东侧赭灰色楼体的南尖伸入原 200 米边界。提取脚本同时读取该尖端的原铺面三角形。石基沿父版实测楼底轮廓分段闭合，外侧内收，基层埋入坡面。全细与分页的楼脚首碰、正常玩家眼高图和地面往返由 [East 楼脚巡检](evidence/east-foot/probe.gd) 复测。导出拓扑和埋脚可用 [GLB 实测脚本](evidence/east-foot/measure.py) 对照父版 GLB。
