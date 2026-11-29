# 500 米城区的 25 个加载格

当前制作提交 `07aaf97b804fc32e76026c3283db31e403ed059e` 的分块／全细节，用同版原生引擎和相同矩阵重新采集；硬件与 Mesa 软件实测各自保留。[三机位逐帧和绘制计数](../evidence/cells/render-cost/README.md) · [全区当前实测](../evidence/final/build-07aaf97b/README.md)

正常 first_shift.tscn 进入 500 米探索时从 district-cells.zip 加载静态几何。西南角为 E −250、N −250；每格 100×100 米。打包时从装配后的正常场景读取静态实例和材质，并在验证记录中保存逐格清单。跨格的长路桥、动态人物、玩法节点和世界碰撞常驻。远景保留原材质的低细节网格。正常开局时，附近五格先沿用已装配的原近景网格。等共享近景读取完成后再切换，因此第一次看到工作台时已经能看见台钳和桌腿。

正常摄像机跨格、移动超过 4 米、转动约 5 度或改变投影时，重新选择附近五格。每格以实际装配网格的世界包围盒测试相机六个视锥面。玩家所在格及接壤边首先保留，其他格子按离格沿的距离每 12 米分一档，同档先选全部可见、再选与画面相交的格子。俯仰、视野角、宽高比和远裁剪面都会改变选择。后台最多同时读取两格，最多缓存八格，近景几何估算上限为 240 MiB。每帧最多挂回八个实例，争取控制在 1.8 毫秒。启动时原场景仍须完成材质与碰撞装配；整进程的常驻内存、显存和初始峰值需分别量测。[运行端](../../../../project/chongqing_godot_v05/scripts/district_cells.gd) · [烘焙范围与近远网格](bake.gd)

## 重建与复核

在仓库根目录运行下列命令，Godot 使用 4.6.3。运行结束后，输出目录同时保存逐格清单及压缩包。项目下的 .cq_district_cells 是该次烘焙产生的松散文件，可移到该次输出目录，独立检验游戏从压缩包重新读取。

```sh
project="$PWD/work/project/chongqing_godot_v05"
cells="$PWD/work/scene_r24/district_refresh/player_return22/cells"
out=$(mktemp -d)
CQ_QA_DIR="$out" godot --headless --fixed-fps 60 --path "$project" --script "$cells/bake.gd" -- --day-one-test --qa-still-frames --qa-bake-cells
unzip -tq "$out/district-cells.zip"
mv "$project/.cq_district_cells" "$out/loose-stage"
qa=$(mktemp -d)
CQ_QA_DIR="$qa" godot --headless --fixed-fps 60 --path "$project" --script "$cells/survey_cache.gd" -- --day-one-test --qa-still-frames "--qa-cell-archive=$out/district-cells.zip"
```

survey_cache.gd 依次访问 25 个格心并做十次转向回访，逐站保存从屋顶至地表的真实碰撞。以 --qa-full-detail 运行相同入口可取得整场景对照。player_entries.gd 逐一调用正常游戏的 22 个定位入口。[加载与回访实测](../evidence/cells) · [定位入口](../evidence/entry_state)

## 实际占用

实测游戏提交为 0e0855d7。25 格含 1,334 个静态实例，引用 799 份共享近景网格。归档共 850 项，117,206,309 字节，SHA-256 为 `798d76c9f8ce830a32fae5df51cefc6885ac0382d336e0c66c6c4c71309d6a58`。[当前逐格清单](../evidence/cells/storefront-final/mesh-dependencies.json) · [前版包及历史对照](../evidence/cells/road-safe/comparison.json)

普通模式与全细节各到 35 站，实际承托相同 35/35 与 35/35。普通模式命中 18 次、未命中 65 次、淘汰 56 次，峰值驻留 8 格，每帧最多挂回 8 个实例。近景几何估算峰值 249,219,060 字节。Linux 无头进程最高水位分别为 6,043,316 / 5,899,040 KiB，普通模式高 140.9 MiB。显卡显存与 Windows Forward+ 帧时由工作站另测。[35 站原始数据](../evidence/cells/storefront-final/comparison.json) · [急转与跨格对照](../evidence/cells/storefront-final/README.md) · [正常开局](../evidence/final/normal-game-window.png)

重新烘焙并检查后，用下列命令安装到正常工程。进入游戏后，原有地表和可交互人物随正常首班场景运行。

```sh
cp "$out/district-cells.zip" "$project/assets/district_500/district-cells.zip"
CQ_QA_DIR="$qa" godot --headless --path "$project" --script "$cells/check_dependencies.gd"
```
