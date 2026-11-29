# 25 格首人称机位复查

桌面在 `e9738a78232d906a2290787561714b347c9d2267` 报告了网格 05、07、11。这三个编号沿用 25 格巡检；玩家原有的 22 张返图、旧地块编号和 OSM 标识各有独立登记。坐标顺序为游戏东、北、高，单位米。登记眼使用 1280 × 720 和 68° 垂直视场。[报告机位与采样像素](guide.json)

| 网格 | 从哪里复核 | 地图、构件与边界 |
|---|---|---|
| 07 | 原核心人行铺面，另从 54–56 共巷接近 | 画面归一化坐标 (0.435, 0.267) 命中旧 56 号六层试作的独立屋面。楼体截短后，屋面、四条女儿墙及屋顶小间仍在全区沿街面合并网格里。车库圆墩、顶板及低层房间都另有在用实体。 |
| 11 | 从旧西线的北端、南端及修车街面连续步入 | 旧西线是游戏推测走向。南区路陆侧种植坡是后期有现场依据的可见表面，坡顶数值按游戏地形插值。原眼脚下的旧沥青与上方坡面要分别测。 |
| 05 | 从解放西路人行路肩到星辰花园裙房，再从东侧公共地面复核 | OSM 704006725 与两条同址 POI 共同确定裙房位置；旧 78 号共巷种子的两个端点均在开放建筑轮廓内，距边界各 11.72、10.43 米。登记眼距界 11.56 米。裙房门牌、层数争议仍见原登记。 |

几何来源与功能记录分别保存在[旧 56 号与车库](../../acceptance/south/FRONTAGES.md)、[南区路种植坡的来源和断面](../../street_groups/nanqu_rail_grade/evidence/high_crowns04/landside-plan.json)、[星辰花园同址证据](../../street_groups/xingchen/field.md)及 [OSM 轮廓和投影](../../street_groups/xingchen/registration.json)。

## 复跑

从仓库根目录，使用 Godot 4.6.3。为每项运行设置新的输出目录。实走从指定的室外路面起步，途中沿用同一玩家角色，碰到阻挡时保留首撞和已经走到的站，再从该处原路返回。原机位的射线分别查询可见三角网格和 Godot 物理碰撞。

```sh
src="$PWD/work/scene_r24/district_refresh/player_return22/grid_review"
game="$PWD/work/project/chongqing_godot_v05"
out="$(mktemp -d)"
mkdir -p "$out/walk" "$out/rays"
CQ_QA_DIR="$out/walk" godot --headless --fixed-fps 60 --path "$game" \
    --script "$src/walk.gd" -- --explore-500 --day-one-test --qa-still-frames
CQ_QA_DIR="$out/rays" godot --headless --fixed-fps 60 --path "$game" \
    --script "$src/probe.gd" -- --day-one-test --qa-still-frames --qa-full-detail
```

Blender 4.3.2 的构建脚本从最后实际安装的沿街网格恢复母本。它按六个原始组件的局部坐标精确移除 36 个四边面，并检查另 51,250 个面逐角的绕序、顶点、UV 和材质槽。构建产物包括可单独重开的 `.blend`、Godot 增量 GLB 及材质继承表。

```sh
blender -b --threads 1 --python-exit-code 2 --python "$src/build_public.py" -- "$out/blender"
```


## 同一个角色从街上出发

在精确还原的桌面父版 `e9738a78`，05 格从解放西路路肩步行 46.43 米后被星辰花园裙房外墙挡住，沿已经走过的六站回街 45.77 米。自东侧另走 21.41 米、返回 19.54 米，两处转身都在 OSM 704006725 外约 0.31 米。供玩家查看的街边点在 E201.479、N−146.146。旧共巷 78 的强制相机保留作失败对照。

11 格从北侧进、返 22.88／22.80 米，从南侧进、返 12.07／11.67 米。正常角色站在植坡顶面，高 21.895 和 21.881 米；旧登记眼高 21.280 米，低于该处坡面。修车街面斜向进入的尝试在院界停下，仍可沿原路回街。先期两台历史相机按米制三位小数复现。收到的 Windows 原始眼点和目标确认俯角为 2.0045°。完整 50 眼沿用原包的数值精度。[桌面原帧、矩阵与云端对照](../evidence/grid-return/windows-e9738a78/README.md)

07 格原眼的标记像素在 59.72 米处遇到旧 56 号屋顶装饰。拆除后，同一组 54 条可见网格射线覆盖旧屋面的数量从 40 变为 0。原地砖与散石之间的锯齿另有成因。在 38 米长的原始地表上，以 2.5 厘米间距抽样 310,080 点，旧材质沿一米网格交替分面。铺面上约 21.39 平方米改为连续散石边，断面最大影响 1.375 米。其余面沿用原着色器。局部过渡继承相邻散石的颜色、法线、粗糙度和原始 UV，对应的原地表和碰撞由同一份 GLB 提供。[断面复算](measure_edge.py)

从普通游戏直接到达已实走的公开地面，使用 `play.sh --software -- --explore-500 --refresh-plot=grid05-frontage`。其余入口为 `grid07-paving`、`grid11-bank-north`、`grid11-bank-south`。按 `WASD` 行走、鼠标转身。机位标记的是巡视起点，真实住宅入口与植被坡下的旧沥青另见原记录。


## 用 Windows 原始眼点在任一同版本引擎复拍

在仓库根执行以下命令。原版工作树用 e9738a78，最终游戏用 07aaf97b；两者均可使用本次交付的相同 QA 脚本和相机清单。原图保留正常日照，云端使用 X11 与 Mesa llvmpipe，输出的是原生 PNG。

```sh
src="$PWD/work/scene_r24/district_refresh/player_return22/grid_review"
guide="$src/../evidence/grid-return/windows-e9738a78"
game="$PWD/work/project/chongqing_godot_v05"
out="$(mktemp -d)"
mkdir -p "$out/native" "$out/rays"
CQ_QA_DIR="$out/native" godot --path "$game" --rendering-method gl_compatibility \
    --resolution 1280x720 --disable-vsync --disable-render-loop --fixed-fps 60 \
    --script "$src/capture.gd" -- --explore-500 "--grid-guide=$guide/all-50-poses.json"
CQ_QA_DIR="$out/rays" godot --headless --fixed-fps 60 --path "$game" \
    --script "$src/probe.gd" -- --explore-500 --qa-full-detail "--grid-guide=$guide/owner-rays.json"
```

发布的父版和最终版均使用全部 50 眼，保持相同顺序。只复查五个重点视角可选 `five-parents-poses.json`。Windows Forward+ 可用同一组精确 ENU 指向和分辨率在工作站重复采样。[Windows 原包及逐眼索引](../evidence/grid-return/windows-e9738a78/README.md)
