# 734116595 住宅路东界接头

从原 200 米区的住宅路向东南可以骑到中兴路。正常场景的地图入口为 `residential734`，从中兴路回望用 `residential734-return`。在两路之间的地图步道折返用 `residential734-footpath`。

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=residential734
```

## 来源和高程

地图采用项目原有 734116601 控制投影。734116595 在 E100／N−3.287 斜穿原城边界，在节点 6875055527 与步道 734116598 相交，至 E119.857／N−27.435 的节点 6875055485 接入单行的中兴路 176034707。地图证明道路走向、路类和共节点。游戏路宽、竖向曲线、石铺宽度和路口降缘由既有模型实量与通行需要决定。开放地图数据按 ODbL 1.0 署名。[源文件指纹、原始标签与逐节点坐标](controls.json) · [住宅路](https://www.openstreetmap.org/way/734116595) · [地图步道](https://www.openstreetmap.org/way/734116598) · [中兴路](https://www.openstreetmap.org/way/176034707) · [OpenStreetMap 贡献者与许可](https://www.openstreetmap.org/copyright)

原沥青斜截面的中点高 22.199 米，两侧各有宽 1.15 米、高出车面 0.10 米的旧石铺。接头延续原 5.20 米路宽，在末端接回中兴路原有的遮罩沥青。两侧公共步带在地图步道交叉处降缘。单独的可编辑源包括车面、收口、石铺、立缘、路肩、一块裁边后的原地形以及三个地图标记。原道路提供游戏内沥青、石铺、路缘的实际材质。路肩采用项目已有的碎石颜色、法线及粗糙度贴图。道路共用处继承中兴路的世界坐标材质。[可编辑 Blender 源](residential-734116595.blend) · [制作控制与路面生成](prepare_residential.py)

步道 734116598 在地图中只标出走向和通行类别。此处的实走横穿两侧降缘及住宅车面，降缘外接邻近原地表。步道其余路段的实际铺装材料仍待现场资料核实。

两根原混凝土缘石的收头有倒角，沿断面的最高点也有差别。制作程序从原模型读取全宽石条的内外缘，另从运行场景中端头以内 27 和 3 毫米处的六条测线拟合各自的石顶面。新增窄石跨过原端部倒角，至地图步道降缘，在中兴路车面处逐渐收平。首次实骑通过时留有旧石露端的低机位。[原石实量和接续几何](kerbstones.py) · [两侧原端 12 个物理控制点](kerb-controls.json)

## 重建与复核

父版本为 `de60bd1d7466dc49818e933c7a47e361bc415d8b`。从项目根目录运行。测量用 Godot 4.6.3，制作与复开用 Blender 4.3.2。外部 Python 使用 NumPy、SciPy、Shapely 2。下面的 `qa` 指向新建的绝对路径。同一份 `guide.json` 用于两版相机和实际车轮穿越的路线。将测量脚本保留在独立检出的同一相对位置，即可对该父版本重测。

```sh
t=work/scene_r24/district_refresh/player_return22/east_residential_seam
j=work/project/chongqing_godot_v05
qa="$(mktemp -d)"
mkdir "$qa/parent" "$qa/reopen" "$qa/first-shift" "$qa/explore" "$qa/walk"
python "$t/controls.py"
CQ_QA_DIR="$qa/parent" godot --headless --fixed-fps 60 --path "$j" --script "$PWD/$t/survey.gd" -- --qa-full-detail --mesh-input
python "$t/register.py" "$qa/parent"
python "$t/prepare_residential.py" "$qa/parent/geometry.json" "$qa/build"
blender -b --python-exit-code 2 -P "$t/build_residential.py" -- "$qa/build"
```

将导出的 `.blend` 放在本目录，`.glb` 和同名 `.json` 放在游戏的 `assets/district_500`。首班装配脚本使用同名路口、材质表与玩家定位点。正常分格缓存从该装配结果重新生成。[分格制作与验收](../cells/README.md)

```sh
blender -b "$t/residential-734116595.blend" --python-exit-code 2 -P "$t/reopen.py" -- "$qa/reopen/source.json"
godot --headless --editor --import --path "$j"
CQ_QA_DIR="$qa/first-shift" godot --headless --fixed-fps 60 --path "$j" --script "$PWD/$t/wheels.gd"
CQ_QA_DIR="$qa/explore" godot --headless --fixed-fps 60 --path "$j" --script "$PWD/$t/wheels.gd" -- --explore-500
CQ_QA_DIR="$qa/walk" godot --headless --fixed-fps 60 --path "$j" --script "$PWD/$t/footpath.gd" -- --explore-500 --refresh-plot=residential734-footpath
```

`wheels.gd` 在每个方向只放车一次，随后由正常首班角色驾驶。两轮按每个物理帧采样，记录车轴离车面的竖直距离、相邻帧变化、车身离地和原端面接触。固定图使用项目注册相机和父版机位矩阵。1256840008 的上层车面及下层旧路在同一射线中分别登记。[双向车轮记录脚本](wheels.gd) · [车面与相邻场景比对](check_surface.py) · [玩家入口](../PLAY.md)
