# 500 米城区的 25 个加载格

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

25 格共引用 900 次近景网格。Godot 逐格重新打开，确认这些引用指向 797 份独立网格，包内共有 848 项。最初每格重复嵌入几何，归档 271,193,833 字节。首次共用近景的 a5423470 包为 117,129,753 字节。重建原车道与下层隧道之后，当前 cb8f8eaa 包为 117,130,186 字节，SHA-256 为 `b8bc162e749d43fe821c4518cb2d021000a73a336697480082b89ab46fb8f9f6`。[当前包逐格依赖](../evidence/cells/road-safe/mesh-dependencies.json) · [前版包与对照](../evidence/cells/comparison.json)

当前包的 35 站全部完成装入，35 站的实际碰撞支承与切换前相同。共 18 次命中、68 次未命中、59 次淘汰，最多 8 格驻留，每帧最多挂回 8 个实例。近景缓存的几何估算峰值为 247,277,016 字节。Linux 无头进程在同一组镜头的实测最高水位为 6,049,304 KiB，全细节对照为 5,898,340 KiB，分页运行高 147.4 MiB。游戏启动时仍须加载原场景的材质和碰撞。显存、Windows 帧时和硬件首帧时间待工作站量测。[当前两次运行对照](../evidence/cells/road-safe/comparison.json) · [逐站碰撞与内存](../evidence/cells/road-safe/shared/grid-cache.json) · [正常开局画面](../evidence/final/workshop/normal-window-preview.png)

重新烘焙并检查后，用下列命令安装到正常工程。进入游戏后，原有地表和可交互人物随正常首班场景运行。

```sh
cp "$out/district-cells.zip" "$project/assets/district_500/district-cells.zip"
CQ_QA_DIR="$qa" godot --headless --path "$project" --script "$cells/check_dependencies.gd"
```
