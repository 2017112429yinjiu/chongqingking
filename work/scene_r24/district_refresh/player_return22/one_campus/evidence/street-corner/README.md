# 从街角走到球场再回街

公开父版为 `c28c8a1b4d3936298a28abbef891c2ed88f88c85`。云端父版对照从 `2fdcdae3` 的完整检出实跑，两提交的游戏树相同，后一提交增加了一份 Windows 记录。[Git 树对照](parent-equivalence.json)

沿原街登三级石阶，进左边双扇门，顺院内铺带走到场上，向西转进连廊。回程仍过同一门槛。住宅 41 和 42、原街面的支承和原石门保留在同一世界。院内建筑、球场和散步路线由项目原创。当前街址的办学沿革见[校点记录](../../../school_sidewalk/site-history.json)。

| 800 × 500 的原生视角 | 外向山墙像素，父版 → 本版 | 长廊像素 | 场面与球线像素 | 篮架像素 | 本版朝向 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 固定街角 | 0 → 5,778 | 15,234 → 2,055 | 5,466 → 3,392 | 1,133 → 920 | -5.0° |
| 街面玩家 | 0 → 5,699 | 15,076 → 2,022 | 4,428 → 2,793 | 1,112 → 930 | -5.0° |
| 场内迎面 | 0 → 0 | 194,080 → 129,275 | 89,691 → 68,436 | 5,582 → 3,437 | -82.1° |

街角和场内的水平朝向相差 **77.1°**。街边玩家眼高实量 1.650 米。数字来自真实游戏第一遍原帧之后的两次深度绘制，其他遮挡物完整保留。山墙计朝外的端墙三角面，长廊计实际进深范围内的柱、梁、窗和走廊。两类之外的屋顶、背面在 JSON 独列。原始掩模可直接复算。[三组父版和本版机位](candidate-cameras.json) · [逐面可见量](candidate-visible-faces.json) · [原生掩模](native-masks.zip)

| 位置 | 玩家反馈时的原帧 | 本版同位或对应实际位置 |
| --- | --- | --- |
| 原固定街角 02 | [父版](parent-fixed-street.png) | [本版](candidate-fixed-street.png) |
| 正常街面玩家 | [父版](parent-street-player.png) | [本版](candidate-street-player.png) |
| 走到场上面向长廊 | [父版](parent-inside-facing.png) | [本版](candidate-inside-facing.png) |

正常首班 `first_shift.tscn` 的同一玩家从街肩出发，去程 109.778 米，回程 109.710 米，折返偏差 0.142 米。进出门槛各一次，全程越界 0 个物理帧，各段连续离地最长 0 帧。抽样经过白线内场地和东侧热身区，脚下依次实撞 CourtSurfaces 和 ClassroomWing。住宅两门与公共路也分别双向走过。[街道左转](original-gate.png) · [同一趟转角的九张原帧](turn/) · [廊下回望](gallery-return.png) · [回到街边](street-return.png) · [真实路线与接触](current-walk.json)

院界面积 771.71 平方米。游戏球场为 24.00 × 7.90 米，教学楼长 15.10 米、进深 5.35 米，三层走廊朝球场。中途把球场横放在最里端时，从固定街角只读到 443 个场面像素，站立眼高只见 361 个，随后把球场顺院内狭长部分向街口延伸。第一次在北篮架近旁折返时，支架占据画面中央。最终把实际通行路线接到东侧热身铺地，再横过场地到连廊。[先前的篮架近景](earlier-under-the-basket.png)[保留的横向方案实机原帧](rejected-crosswise-court.png) · [实际 GLB 足迹](footprint.json) · [Blender 源复开](reopen-wing.json) · [七组组合场景复开](reopen-assembly.json)

Godot 4.6.3，云端 X11、Mesa llvmpipe、Compatibility。Windows 使用本目录上两级的 `verify.ps1 -CornerOnly` 可在本机 Forward+ 重做三个视角及整次步行。Linux 正常入口见[试玩说明](../../README.md)。父版 Windows 结果随 `c28c8a1b` 保存。[Windows 父版记录](../windows-street-visibility.json)
