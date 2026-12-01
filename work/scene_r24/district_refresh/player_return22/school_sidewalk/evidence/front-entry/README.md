# 从人行道正面打开校门

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --player-return=school-front
```

这是普通首班场景的步行入口。打开时面向校牌、三级踏步和左转后的门廊，玩家可以直接移动。原来的坡下入口仍是 `--refresh-plot=school-sidewalk`。[打开时的原帧](normal-front-entry.png) · [走上前坪后的左望](left-return-from-apron.png)

Godot 4.6.3-stable (official) 在真实承托面上放置玩家。从站稳的正常玩家相机量得，眼点距登记街眼 0.32 毫米，方向差 0.000036°，垂直视场 70°。这个误差描述游戏内相机复位。首帧保留游戏 HUD。截图使用 Xvfb、Mesa llvmpipe 和 OpenGL Compatibility。[矩阵来源](../../views.json) · [实际相机与环境](verification.json)

同一个玩家从街面上台阶进前坪，再转身返回。去程 6/6 点、6.157 米，回程 6/6 点、5.934 米。起终点相距 0.206 米，段间传送为零。[逐项走测](street-walk.json) · [原始引擎输出](engine-output.txt)

本批在原入口表加入一个有名称的机位。原22个编号的值逐项相同。校前源模型、运行网格、贴图和碰撞沿用 `11923fef` 的实测版本。[三组原路和相邻步道的往返](../README.md)
