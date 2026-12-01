# 中兴路市场 · 格 20 与 25

按项目 100 米网格，首站 E231.58／N146.83 位于格 20，后两站 E227.46／N169.26、E223.19／N190.67 位于格 25。格 10 对应解放西路。

在仓库根目录运行下列命令，从候车人行道进入正常游戏。

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=zhongxing-r002-stop
```

2023 年 5 月 15 日三处街眼在中兴路东侧行车道，朝 84° 看市场，沿约 349° 连成去程。用项目原控制点 way 734116601 复算，三眼距同向道路 way 176034697 中心线分别为 4.57、4.01、3.04 米。实景里行车道、偏红的公交停靠带、抬高的人行道和店廊依次向东。第三眼有公交车遮住路缘。开放地图站点和两处实景石柱另有记录。[逐站来源、分街距离和柱帽控制](registration.json) · [固定机位](eyes.json)

父版的主厅和共用裙房挡住第三眼的去回。原主厅、店铺陈设、门槛和两套楼梯按同一水平转动和平移接上原登记店廊北柱帽。定位误差以米计的招牌角仅作交叉检查。两栋已定位住宅、原登记站亭和店廊柱各自沿用原位置。内部陈设和门后去向沿用游戏设计。候车人行道用原游戏地表三角形接地，正门和侧阶各接入原有门槛。路面、缘石及步道沿用项目材质库的颜色、法线和粗糙度图。[原地表](parent-ground.json) · [可编辑 Blender 源](zhongxing-r002.blend)

## 复建与复测

在仓库根目录使用 Blender 4.3.2 和 Godot 4.6.3。为每个命令指定独立输出目录。三份已发布的市场、室内货架、站亭 Blender 源按原路径链接。

```sh
s=work/scene_r24/district_refresh/player_return22
a="$s/zhongxing_r002"
p=work/project/chongqing_godot_v05
out="$(mktemp -d)"
blender -b --factory-startup --python-exit-code 2 -P "$a/build.py" -- "$out"
cp "$out/zhongxing-r002.glb" "$out/zhongxing-r002.json" "$p/assets/district_500/"
blender -b "$out/zhongxing-r002.blend" --python-exit-code 2 -P "$a/assemble.py" -- "$a/zhongxing-r002.blend"
blender -b "$a/zhongxing-r002.blend" --python-exit-code 2 -P "$a/reopen.py" -- "$out/reopen.json"
godot --headless --path "$p" --import
mkdir "$out/cells"
CQ_QA_DIR="$out/cells" godot --headless --fixed-fps 60 --path "$p" --script "$PWD/$s/cells/bake.gd" -- --explore-500 --qa-bake-cells
mv "$p/.cq_district_cells" "$out/cells/loose"
python "$a/cell_delta.py" "$p/assets/district_500/district-cells.zip" "$out/cells/district-cells.zip" "$p/assets/district_500/zhongxing-r002-cells.zip" "$out/overlay.json"
mkdir "$out/street" "$out/sidewalk"
CQ_QA_DIR="$out/street" godot --headless --fixed-fps 60 --path "$p" --script "$PWD/$a/walk.gd" -- --explore-500
CQ_QA_DIR="$out/sidewalk" godot --headless --fixed-fps 60 --path "$p" --script "$PWD/$a/walk.gd" -- --explore-500 --r002-footway
```

室内复测入口为 `work/scene_r24/district_refresh/street_groups/zhongxing/collectibles/walk.gd`，参数为 `--explore-500 --zhongxing-collectibles --day-one-test --qa-still-frames`。另开一轮加 `--qa-market-side` 实走侧阶。两轮各自从街面出发、到达室内后原地回转。读取发布包时，正常游戏先载入原分格，再按原分格清单的 SHA-256 载入本街口的增量。完整复烘后的各成员可用上述 `cell_delta.py` 逐一核对。

[三站五组原生前后图、正常街面与主侧厅去回、启动窗口](evidence/README.md)
