# 马蹄街 R066 · 格 22

OSM way 59146654 经过马蹄街下坡弯道。2023-05-15 三个连续摄影站沿街道从北往南排列。每一眼的 ENU、方向 192°、水平目标、68° 垂直视场、设备高度 2.32 米和现场链接见 [stations.json](stations.json)。游戏沿用原工程控制点与高度基准。摄影车与地图中心线在弯内的横距分别约 0.13、3.14、5.04 米。地图中心线提供道路走向，接头和墙脚另以街眼及原有通路约束。

在工程根目录设置 `CQ_QA_DIR` 为新目录，以 Godot 4.6.3 运行以下命令。三站每站横量 36 米，间隔 0.25 米。输出收录逐点碰撞层、侧向四档首碰和 2 至 30 米视距标尺。格号以玩家 1 至 25 编号。

```sh
godot --headless --fixed-fps 60 --path work/project/chongqing_godot_v05 \
  --script work/scene_r24/district_refresh/player_return22/matijie_r066/survey.gd -- --explore-500
```

## 现场与制作

北站朝 192° 可见弯道内侧逐渐收窄的铺带、浅灰长条石墙和薄压顶。中站的管栏下方有连续墙脚，后方能读到旧楼凹窗、窗台和空调。西侧的石挡、砖墙和细铁栏高于车面。南站右边打开为 34 号原支巷，向下可见树带和另一组转折阳台。三个反向视图用于核对墙的两面、路口开敞和相邻街段。游戏中给这一段做了贴合实际地形三角形的弯道沥青、东侧石铺与路缘、西侧墙趾、排水篦子和外露楼基。原有 34／35 号步行接头用于现场复测。[原站、反向、独立控制和来源链接](evidence/field-observations.json)

两根电杆的轴线和 34 号栏角来自多视角交会。路侧宽度和楼面退距按街眼估计，公开户外立面的背向边界、住宅内部和产权仍待证。楼窗构造、树种和排水件间距为游戏近似。按原项目许可复用材质和树木；每种新表面使用颜色、法线与粗糙度三通道。[材质来源](../../../../project/chongqing_godot_v05/docs/MATERIAL_PROVENANCE.json)

## 往返与挡墙

首版沿同一条线下坡时，玩家在 N173 附近抬起后落下，单个物理帧位移 0.430 米。上坡撞到 `COL_Outer500_Retaining_and_boundaries`，首碰 ENU 为 −63.055、173.208、46.666。该段旧砌体顶面高出地形约 0.550 米。沿现状车道和东步带仅开 8.944 米，两端分别收入西挡脚和东侧石墙。Blender 复核原来 3,437 个面，3,431 个面的顶点、绕序、材质槽和 UV 保持一致，另外留有两个裁短的端段。[撞点、原面和开口端点](evidence/retaining-cut.json)

Godot 4.6.3 正常首班探索入口、固定 60 个物理帧每秒的首次修后复测，四条去回分组如下。进出沿同一线路，街口和支巷各自原点折返。主街跨玩家格 22 与 17，东侧步带的北端还经过格 23。

| 线路 | 去程米 | 回程米 |
| --- | ---: | ---: |
| 上坡街口经三站至下坡端 | 47.10 | 47.27 |
| 街口经东侧石铺步带 | 53.62 | 53.70 |
| 街口经原 34 号接头至支巷内 | 49.08 | 49.22 |
| 街口接原 35 号步道 | 28.66 | 28.39 |

四条合计 90 个路径点到达，同一玩家全程操控。数值为原项目行走巡检器在有前进输入的物理帧逐帧累加的水平路程，包含弯道。公开运行记录还保留玩家三维轨迹、每段最大单帧位移及中途失败。

终版继续走到下坡端的地图原路节点 E−55.95、N135.83，再回到原折返点。三站同矩阵图、五条线路的真实往返、跨格五个连续物理帧和云桌面试玩见[本批验收](evidence/README.md)。弯中收去旧照明网格内的一套灯杆，34 号楼梯的街侧按原侧壁加砌石面层。下坡对街转折面与相邻两个窗列按三站复核，留一位置变化写入[测量表](evidence/lower-front-controls.json)。

## 编辑、重建与试玩

`matijie-r066.blend` 可用 Blender 4.3.2 独立重开。`parent-ground.json` 保存了从正常场景原地形与马蹄街道路碰撞提取的 4,960 个三角面，其中包含首批父版断面所用的全部 4,588 个面。`roadbed.py` 将各段铺面裁在这些三角面上。`retaining.py` 从[正常场景上一次安装的挡墙源](../../street_groups/zhongxing_arcade10/zhongxing-arcade10.blend)读取共享网格，保留其余已发布的开口。街具读取正常场景最后一次修改该网格的[住宅配套源](../house-rooms.blend)，从中收去路心的一根旧灯，复开时与这份源逐面核对。`build.py` 在指定输出目录生成同名 Blender 源、GLB 和游戏材质及玩家入口清单。复现时从仓库根目录运行以下命令。

```sh
s=work/scene_r24/district_refresh/player_return22/matijie_r066
blender -b --python-exit-code 2 -P "$s/build.py" -- /tmp/cq-r066-art
godot --headless --editor --path work/project/chongqing_godot_v05 --import
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=matijie-r066-bend
```

玩家眼高 1.65 米。固定照片核验采用摄影车的 2.32 米。上坡街口入口为 `matijie-r066`，下坡端为 `matijie-r066-return`，三站独立入口为 `matijie-r066-north`、`matijie-r066-bend`、`matijie-r066-south`。在与上文相同的工程路径下运行 `walk.gd -- --explore-500 --refresh-plot=matijie-r066` 可复测主街跨格、下坡端与原地图节点之间的接头、东步带及原 34／35 两个接头。每次设置新的 `CQ_QA_DIR`。

要重烘分格，先将生成的 GLB 和 JSON 装到 `work/project/chongqing_godot_v05/assets/district_500/` 并重新导入。使用空的输出目录，给原始全区包与中兴路增量逐成员计 SHA-256。Godot 仍从正常装配的全区生成每个资源。烘焙结束后将隐藏的中间文件移出工程，再逐成员核对实际组合。

```sh
j=work/project/chongqing_godot_v05
a=$j/assets/district_500
out=$(mktemp -d)
python "$s/cell_hashes.py" "$out/prior.json" "$a/district-cells.zip" "$a/zhongxing-r002-cells.zip"
CQ_QA_DIR="$out" godot --headless --fixed-fps 60 --path "$j" \
  --script "$s/../cells/bake.gd" -- --explore-500 --day-one-test --qa-still-frames \
  --qa-bake-cells "--qa-delta-hashes=$out/prior.json"
mv "$j/.cq_district_cells" "$out/loose"
python "$s/cell_hashes.py" "$out/verified.json" "$a/district-cells.zip" \
  "$a/zhongxing-r002-cells.zip" "$out/district-cells-delta.zip" --loose "$out/loose"
cp "$out/district-cells-delta.zip" "$a/matijie-r066-cells.zip"
```
