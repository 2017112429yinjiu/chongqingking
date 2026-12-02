# 第 09 格南区路汇口裙房

从正常首班探索的街肩进入，沿既有 72 号步带走向赭红裙房，经过门前石铺，再在弧窗西端回望。裙房旁有两栋不同的高层，29 层的地图轮廓为 704006726，西侧 40 层轮廓为 1128648941。[现场控制与地图边距](../zhongxing_r002/evidence/neighbor-streets/observations.json)

```sh
GODOT_BIN=godot bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=podium09
```

2023 年 5 月 14 日南区路三眼给出西端檐角 E120.925／N−127.620 和上层弧窗带端 E128.861／N−130.299。父版把上下弧窗一直延到塔楼轮廓附近。实景能看清窗带在大片赭红贴面处收住，外侧有明暗分层的挑檐，下层商业开口有进深。新版沿这两个控制点调整裙房西段，在西侧回墙、窗台、实体过梁与收口铺石之间做连续接头。塔楼上部、南侧车库和原有 70–73 号通路沿用同一套源。材料使用项目石材与金属 PBR，并为赭红石板和玻璃自制色图、法线和粗糙度图。[同址三眼之一](https://mapsv0.bdimg.com/?qt=pr3d&panoid=0902920012230514155814246AU&heading=185&pitch=0&fovy=68&width=900&height=560)

两个控制点的留一交点变化分别最大 3.13 米、3.38 米。Blender 顶点误差表示模型与选定交点之间的距离。窗洞间距、石材分格、接头坡度以及西端逐步抬高的 2.65 米属于游戏拟合。地图与实景支持的是可见公共面。产权界、商铺平面、门后用途尚缺测绘。

## 重建

在仓库根目录使用 Blender 4.3.2。源依赖 `work/scene_r24/district_refresh/riverside/binjiang/binjiang-70-73.blend`、原 `outer_district.blend` 及项目已有许可纹理。游戏使用 Godot 4.6.3。

```sh
s=work/scene_r24/district_refresh/player_return22/podium09
g=work/project/chongqing_godot_v05
a="$g/assets/district_500"
python "$s/make_textures.py" "$a/jiefang_textures"
blender -b -t 3 --python-exit-code 1 -P "$s/build_podium.py" -- /tmp/cq-podium09-build
```

将输出的 `podium09.blend` 放入本目录，`podium09.glb` 和同名 JSON 放入 `assets/district_500`。运行 `godot --headless --editor --path "$g" --import` 后，使用项目 `cells/bake.gd` 的 `--qa-bake-cells --qa-delta-hashes` 入口重建分块增量。父版整套分块成员的 SHA 用 `matijie_r066/cell_hashes.py` 从 district、R002、R066、生活超市、校前五包顺序计算。发布包可直接启动。[玩家往返、原生图与完整命令](evidence/README.md)

在该批 Git 版本上，以下命令可从完整装配后的场景重新生成同一层分块。每次选一个新的输出目录。

```sh
out="$(mktemp -d)"
python "$s/../matijie_r066/cell_hashes.py" "$out/parent.json" "$a"/{district-cells,zhongxing-r002-cells,matijie-r066-cells,liangting-shop-cells,school-sidewalk-cells}.zip
CQ_QA_DIR="$out" godot --headless --fixed-fps 60 --path "$g" --script "$s/../cells/bake.gd" -- --explore-500 --day-one-test --qa-bake-cells --qa-delta-hashes="$out/parent.json"
mv "$g/.cq_district_cells" "$out/loose-stage"
cp "$out/district-cells-delta.zip" "$a/podium09-cells.zip"
CQ_QA_DIR="$out/walk" godot --headless --fixed-fps 60 --path "$g" --script "$s/walk.gd" -- --explore-500 --day-one-test --qa-still-frames --refresh-plot=podium09
```
