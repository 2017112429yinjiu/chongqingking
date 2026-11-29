# 凉亭子店廊与住宅双梯

实测游戏提交为 `0e0855d7de294ae7398bf2f75eb646839672596d`。玩家图 22 对应地块 43，玩家图 07 对应地块 46。所有对照帧均由正常 first_shift 场景在 Godot 4.6.3、OpenGL Compatibility、Mesa llvmpipe 下导出。照片仅作观察，三个 43 号原站实景的文件指纹已与原登记表核对。[两处场地与引用来源](../../../public_edges/STRUCTURE.md) · [同眼矩阵、净空、测量与去回](comparison.json)

| 原机位 | 第一次返修后 | 这次实跑 |
|---|---|---|
| 玩家看生活超市 | [2bee9c80](2bee/22-south-shop.png) | [新楼板、上墙和门廊](after/22-south-shop.png) |
| 从右侧看两跑楼梯 | [2bee9c80](2bee/43-from-right.png) | [平台让出的转角](after/43-from-right.png) |
| 从楼梯回望 | [2bee9c80](2bee/43-from-turn.png) | [后门及相邻阳台](after/43-from-turn.png) |
| 2019 实景 329° 正眼 | [第一次移柱仍遮字](f541/43-field-329.png) | [完整横匾和右侧支柱](after/43-field-329.png) |

43 号原梯的 6 级短跑、14 级长跑和两个平台保留全部 90 个上缘顶点。父版在 112 个脚下位置中有 4 处头顶受阻，最终为 0。中间版支柱遮了匾面 15 个采样点中的 3 个；调整座点后 15 个采样均首先命中横匾。原后梯双向各到 6/6 目标，17.72 / 17.54 米。南边三阶店前和邻近 42 校门分别往返通过。[正常玩家脚点和沿途表面](public-fronts.json) · [329° 原像素的碰撞首中](43-same-pixel.json) · [最终可见面的逐线检查](after/rendered-surfaces-and-112-rays.json)

46 号前门 5 级，高差 0.528 米，内外两向各到 10/10 点。后门 33 级，高差 5.778 米，内外两向各到 38/38 点。两张照片的眼位均取已实走的梯脚加 1.60 米。公开街眼可确认邻巷的石级和街墙；试作的住宅梯跑尺寸与前后门沿用游戏原设计。[前门和门槛](07-doors/07-front-threshold.png) · [后门和整跑楼梯](07-doors/07-rear-threshold.png) · [四段真实走测](07-two-entrances.json)
