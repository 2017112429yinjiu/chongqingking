# 第 10 格旁国浩低街

从西端沿公共街面走到东端，经过解放西路 25 号十一阶时，沿阶脚、车缘栏内侧和东门翼外的灰石铺面通过。向西折返可回到出发处。Windows 可双击[试玩国浩低街](../../../../试玩第10格国浩低街.cmd)。Linux 从仓库根运行以下命令。

```bash
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=guoco-low
```

东端反向入口为 `--refresh-plot=guoco-low-return`。要从近侧街边登上十一阶到玻璃门前，可用 `--north-edge=25`。[原生同机位与实走记录](evidence/README.md)

## 街门和可通行的地面

解放西路为 OSM way 49182416，国浩用地为 way 1374780311。这一门面的街向由现场照片约束。2023 年 5 月 15 日，解放西路三处登记街眼共同约束两石柱的朝向和约 10.49 米开间。近眼 40° 可见十一阶、石额和内凹玻璃。70° 和 80° 可见门翼、外部铺带、独立黑栏。旧路线中的 E164 / N−95.6 位于玻璃背后 0.77 米左右。在父版实走中，普通玩家从西边撞在玻璃背板，从东边撞在西柱后角。两次原生碰撞均可在实际 GLB 中定位到对应三角面。门内用途待证。[本次三眼观察](evidence/field-review.json) · [三站记录](../../street_groups/jiefang_public_24_25_26/field.json) · [25 号街门和依据](../../street_groups/jiefang_gate25_finish/README.md) · [国浩地块与地图登记](../../street_groups/guoco/README.md)

八个原路线站中保留七个，包括两端。新折点 E167.558 / N−105.151 位于公共铺面。铺面标高采用正常场景中 EastRoadSeam 实际替换后的地表、路肩、原阶与路缘。早期外围地形仅提供平面分割范围。1.86 米常规设计宽度和石材排版属于游戏尺度。本次铺带、石边和叶砾合计 25.23 平方米，绕开既有阶石与铺面覆盖的 21.75 平方米。可编辑源包含收边侧壁、十二幅打包纹理和四套材质。主石板使用项目自制的灰铺纹理，树根周围留出 1.12 × 0.90 米开口，原位保留行道树与树根处的原地表。缘石、侧壁和树池复用项目石材、混凝土、叶砾的色图、法线和粗糙度。[石板纹理制作](../corner10/make_textures.py) · [模型与材质绑定](../../../../project/chongqing_godot_v05/assets/district_500/guoco-low-street.json)

## 复现

从仓库根执行，Python 需 NumPy 和 Shapely 2.1 或更新版本。Godot 4.6.3，Blender 4.3.2。取回本目录的源及运行工程所需的 Git LFS 原件后，可直接打开打包的 `guoco-low-street.blend`。

```bash
src=work/scene_r24/district_refresh/player_return22/guoco_lower
game=work/project/chongqing_godot_v05
out="$(mktemp -d)"
python "$src/prepare.py" "$out/geometry.json"
blender -b --factory-startup --python-exit-code 1 -P "$src/build_frontage.py" -- "$out/geometry.json" "$out"
blender -b "$out/guoco-low-street.blend" --python-exit-code 1 -P "$src/reopen.py" -- "$out/blender.json"
godot --headless --editor --path "$game" --import
mkdir "$out/walk"
CQ_QA_DIR="$out/walk" godot --headless --fixed-fps 60 --path "$game" --script "$PWD/$src/survey.gd" -- --explore-500 --day-one-test --qa-still-frames --refresh-plot=guoco-low --guoco-use-spawn --guoco-public-sections
```

`work/scene_r24/district_500/compose.py` 链接此源层。发布的场景分页增量对应 Godot 原生烘焙，可用 [cell_hashes.py](../matijie_r066/cell_hashes.py) 对照同版全量产物逐件校验。[四台固定机位](views.json)在普通昼间、同一光照、分辨率 900 × 560 下采集。玩家往返图来自运行中的角色相机。
