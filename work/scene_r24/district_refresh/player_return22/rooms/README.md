# 01 卧室与 08 洗漱间

正常场景从 12、34、41、42、43 号的原卧室共享网格中逐件取出原枕被、书块、挡窗立柜与柜体碰撞。床架与住宅原地坪继续承托。窗下木柜顶高 0.623 米，窗台高 0.770 米。靠实墙的搁板从窗框面后退 0.464 米，每间的九本书复用金马图书馆自绘印刷图集、弧形书脊、纸芯和单独 UV。枕被使用库内 CC0 棉针织和 fabric_pattern_07 的颜色、法线、粗糙度，床上物与藏书属于玩法陈设。

08 的柜体、洗衣机和中间窗扇属于 45 号。Review46_PublicShadeTree_2 的根点在旧宅局部坐标 (−3.919, −4.539) 米，已连同独立叶团撤下。保留登记的外部树根与另外两株树，按墙面外扩 0.14 米裁掉越界枝叶。可在 Godot 用户参数里加 `--qa-parent-player-rooms` 重放修前状态。

从仓库根目录运行下列命令。将临时输出的 `acceptance-player-rooms.blend` 放到本目录上一级，命名为 `house-rooms.blend`。将输出的 GLB、JSON 放入游戏的 `assets/district_500` 并改名为 `return22-rooms.glb`、`return22-rooms.json`。Blender 源对游戏目录保留相对贴图引用。

```sh
r=work/scene_r24/district_refresh/player_return22
python3 "$r/rooms/book_textures.py"
blender -b --factory-startup --python-exit-code 1 -P "$r/rooms/build_rooms.py" -- "$PWD/rooms-build"
godot --headless --path work/project/chongqing_godot_v05 --editor --import
```

[原图和登记](../registration) · [量测和正常场景记录](../evidence/rooms)

试玩从真实步行控制器进入房间。卧室使用 `work/scene_r24/district_500/play.sh --software -- --explore-500 --player-return=01`，洗漱间将末尾换为 `08`。两个入口都从当前楼板取脚下高度。原机位帧单独保存相机矩阵，方便与 Windows 原图对齐。
