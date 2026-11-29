# 500 米城区的 25 个加载格

正常 first_shift.tscn 进入 500 米探索时从 district-cells.zip 加载静态几何。西南角为 E −250、N −250；每格 100×100 米。本次由最终装配的场景烘焙，共 1,332 个静态实例、797 份不同近景网格。跨格的长路桥、动态人物、玩法节点和世界碰撞常驻。远景保留原材质的低细节网格，在近景全部就绪的一帧切换。

摄像机移动 4 米或转向约 12 度后更新附近五格。后台最多同时读取两格，最多缓存八格，近景几何估算上限为 240 MiB。每帧最多挂回八个实例，争取控制在 1.8 毫秒。启动时原场景仍须完成材质与碰撞装配；整进程的常驻内存、显存和初始峰值需分别量测。[运行端](../../../../project/chongqing_godot_v05/scripts/district_cells.gd) · [烘焙范围与近远网格](bake.gd)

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

从原样装配的场景烘焙，25 格共引用 900 次近景网格。Godot 逐格重新打开确认，这些引用指向 797 份独立网格，包内共有 848 项。首版在每格重复嵌入几何，归档 271,193,833 字节。经过共享引用后，已发布的归档为 117,129,753 字节，SHA-256 为 `4e9f484ff7cf02928f018b25349465c8c4c66fbad04668de5554361fec0e089b`。

35 站均完成装入，35 站的实际碰撞支承与切换前相同。共 18 次命中、68 次未命中、59 次淘汰，峰值 8 格驻留，每帧最多挂回 8 个实例。近景缓存的保守几何估算峰值为 247,277,016 字节。Linux 无头进程在同一组镜头的实测最高水位为 6,055,680 KiB，全细节对照为 5,898,388 KiB，相差约 154 MiB。当前引擎仍在启动时装入原场景的材质与碰撞。GPU 显存、Windows 帧时和硬件首帧时间需在工作站量测。

[三次真实对照](../evidence/cells/comparison.json) · [逐站支承、读入时间与内存](../evidence/cells/35-stations/grid-cache.json) · [逐格资源依赖](../evidence/cells/shipped-bake/mesh-dependencies.json) · [首版输出](../evidence/cells/trials)

重新烘焙并检查后，用下列命令安装到正常工程。进入游戏后，原有地表和可交互人物随正常首班场景运行。

```sh
cp "$out/district-cells.zip" "$project/assets/district_500/district-cells.zip"
CQ_QA_DIR="$qa" godot --headless --path "$project" --script "$cells/check_dependencies.gd"
```
