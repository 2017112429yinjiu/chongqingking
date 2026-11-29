# 09b 东界道路接头

从仓库根目录运行下列命令，可以在正常首班场景里从南区路朝两路相接处起步。同一脚点朝西回望可把末项改成 `grid09-original-eye`。从中兴路外侧人行带徒步可用 `grid09-walkway`。

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=grid09-east-road
```

Windows 使用 `Godot 4.6.3 --path work/project/chongqing_godot_v05 -- --explore-500 --refresh-plot=grid09-east-road`。步行用 WASD，正常上车、交接与首班教学沿用游戏的交互方式。[试玩入口](../PLAY.md)

## 定位与制作依据

Windows 原报的 09b 朝西，眼点为 E99.594／N−90.448／U10.826 米。其右下角碰到中兴路较高人行带截断的基础。往东观察须另存反向机位。原核心两条中兴路断面一高一低，沿同一条弯道连通，南区路在旁另有低位断面。[Windows 原帧](../evidence/grid-return/windows-e9738a78/windows-original/09b.png) · [五个原生拍摄机位](eyes.json)

原始 OSM 文件以项目既有 way 734116601 控制配准。南区路 1189963547、中兴路 1189963552 和解放西路 49182416 共用节点 700867959，项目坐标 E118.0434／N−95.5934。北侧中兴路接到已建的坡道，实测接头中点 E133.108／N−25.600／U19.511 米。上层 59146775 有独立的 layer=1 和桥面承托。地图贡献者资料按 ODbL 使用。[坐标和完整源指纹](map.json) · [共节点](https://www.openstreetmap.org/node/700867959) · [OSM 许可](https://www.openstreetmap.org/copyright)

沿原有斜截面延续沥青和外侧石铺，把两股低路之间的人行带收窄到交会处。解放西路沿原中心线至 E250。路宽、坡度、路缘、收坡和标线按游戏地表及接头制作，现实街道的竖向实测和交通标线仍待现场复查。旧河岸、住宅、上层桥和教学均沿用各自的原场景来源。六块地形切出新路床。在现有中兴路坡道的入端，还按实有路面局部降低原来穿出沥青的地形，既有坡道的网格、标高与碰撞体保留。编辑范围外的三角面坐标、UV 和顶点法线继承自原始 GLB。核心铺地还单独核到一个从南区路穿出的顶点 E100／N−88，由 U9.81365 降至 U9.13 米。游戏在生成碰撞之前改这一坐标的三个渲染索引和一个投影索引，其余顶点和通道可用 `core_integrity.gd` 逐项比对。

24 号既有石铺、五段矮栏与花槽确定了解放西路北边。车道在这一段收成单行窄幅，南边另有 OSM 830761786。新步面和路肩按 24、25 号原石铺三角面裁开，保留原门阶的标高和去回通道。四株试作树沿同侧退到路外土坡。独立源标出树根坐标，近处扫描树、远景树冠和树干碰撞都用同一组平面坐标。树位、路幅和竖向渐接属于本次玩法设计。[24、25 号同址资料](../../street_groups/jiefang_public_24_25_26/README.md) · [25 号原有门阶](../../street_groups/jiefang_gate25_finish/README.md)

## 重建和复测

可在 Blender 4.3.2 直接打开本目录的独立源。文件保留米制网格、分层道路、地形与相对路径纹理。游戏读取增量 GLB 和相邻 JSON，复用对应旧路的沥青、铺石和基础材质。外侧碎石就地绑定颜色、法线与粗糙度纹理。生产来源分为 Godot 父版实测的地形三角形、原核心网格以及 OSM 走向。[项目材质来源](../../../../project/chongqing_blender_v05/materials/material_provenance.json) · [Blender 工程](east-road-seam-09b.blend) · [游戏增量 GLB](../../../../project/chongqing_godot_v05/assets/district_500/east-road-seam-09b.glb) · [游戏装配表](../../../../project/chongqing_godot_v05/assets/district_500/east-road-seam-09b.json)

以下命令在仓库根目录运行。先从本次原始验证包解压 `parent-measured/geometry.json` 和 `ground.json` 到 `$raw/parent-measured`。或者在父版 `278b8f068250127b830cf2929a21abb808affa4e` 中放入本目录的 QA 脚本与控制表，运行 `survey.gd -- --qa-full-detail --seam-mesh-input`。离线构网使用 Python、NumPy、SciPy 和 Shapely 2.1 以上。Blender 文件应与本目录脚本相邻，以便解析纹理。

```sh
s=work/scene_r24/district_refresh/player_return22/east_road_seam
j=work/project/chongqing_godot_v05
raw=$(mktemp -d)
unzip "$s/../evidence/grid-return/east-road-09b/09b-measurements-and-attempts.zip" \
  parent-measured/geometry.json parent-measured/ground.json -d "$raw"
out=$(mktemp -d)
python "$s/map_controls.py"
python "$s/courses.py" "$raw/parent-measured"
python "$s/prepare.py" "$raw/parent-measured" "$out"
blender -b -t 3 --python-exit-code 2 -P "$s/build.py" -- "$out"
cp "$out/east-road-seam-09b.blend" "$s/"
cp "$out/east-road-seam-09b.glb" "$out/east-road-seam-09b.json" "$j/assets/district_500/"
blender -b "$s/east-road-seam-09b.blend" --python-exit-code 2 -P "$s/check_source.py" -- "$out/source.json"
python "$s/check_kerb.py" "$j/assets/district_500/east-road-seam-09b.glb" "$raw/parent-measured" "$out/kerb-control.json"
godot --headless --editor --path "$j" --import
```

完成地形修改后按 25 格说明重烘 `district-cells.zip`。以下脚本均实例化正常 `first_shift.tscn`。每次以独立输出目录保留命令、版本、日志和 JSON。车辆每个方向只在起点放置一次，之后实际驾驶。反向轮测用于封闭的游戏验证，原地图保留单行标签。[分格烘焙与验证](../cells/README.md)

```sh
CQ_QA_DIR=$(mktemp -d) godot --path "$j" --headless --fixed-fps 60 --script "$PWD/$s/survey.gd" -- --qa-full-detail --seam-mesh-input
CQ_QA_DIR=$(mktemp -d) godot --path "$j" --headless --fixed-fps 60 --script "$PWD/$s/rides.gd"
CQ_KERB_CHECK="$out/kerb-control.json" CQ_QA_DIR=$(mktemp -d) godot --path "$j" --rendering-method gl_compatibility --disable-render-loop --fixed-fps 60 --script "$PWD/$s/street_margin.gd" -- --day-one-test --qa-still-frames --qa-full-detail
CQ_QA_DIR=$(mktemp -d) godot --path "$j" --headless --fixed-fps 60 --script "$PWD/$s/rides.gd" -- --seam-wheel-margins
CQ_QA_DIR=$(mktemp -d) godot --path "$j" --headless --fixed-fps 60 --script "$PWD/$s/footway.gd" -- --explore-500 --refresh-plot=grid09-walkway
CQ_QA_DIR=$(mktemp -d) godot --path "$j" --rendering-method gl_compatibility --resolution 1280x720 --fixed-fps 60 --disable-vsync --disable-render-loop --script "$PWD/$s/../grid_review/capture.gd" -- "--grid-guide=$PWD/$s/eyes.json"
```

第五个路口回望可用同一脚本把 `--grid-guide` 指向本目录 `junction-eye.json`。此时骑手停在首班原起点，固定相机保留登记矩阵。正常玩家的步行往返及回望另由 `footway.gd` 在有显示的 Godot 中采集。
