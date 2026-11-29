# 重庆外卖王 · 500 米城区云端验收

最新制作提交 `07aaf97b804fc32e76026c3283db31e403ed059e` 的 R24 原生复跑、正常修车和四个旧南线对照已另行归档。[最终候选实测](build-07aaf97b/README.md)

本次实测游戏提交为 `0e0855d7de294ae7398bf2f75eb646839672596d`。正常首班场景运行在 Godot 4.6.3、OpenGL Compatibility 和 Mesa llvmpipe 上。正常试玩从街边修车铺的可达斜近景打开，窗口为 800×450。玩家可在首班、500 米探索和 22 个登记机位之间选入口。[试玩入口、操作和机位](../../PLAY.md) · [现场窗口原生帧](normal-game-window.png) · [窗口与渲染器](window.json)

## 修车铺、凉亭子和西片

修前木桌穿入绿脚柱 0.425 米。修后台面净距 0.720 米，四腿净距分别为 1.597、1.861、0.793、1.241 米。台钳、开口扳手、带铰轴钳子和有握把的螺丝刀使用独立几何及 UV，柱与原承重体保留。实走打气回到 2.4 bar，进院后返回原街边。修车铺专项通过 13/13 项。[修前原同眼](../../../acceptance/south/refinement/after/00-tools-service-close.png) · [同眼修后](workshop/00-tools-service-close.png) · [可达斜近景](workshop/00-tools-reachable-diagonal.png) · [桌腿、工具与柱净距](workshop/clearances.json) · [手柄输入及原路返程](workshop/normal-tyres-and-court.json)

玩家图 22 对应地块 43。三张 2019 年同址照片用横匾和街墙校核。原眼、右侧和后梯转角固定复拍。两跑后梯保留全部 22 个踏面或平台，90 个上缘顶点坐标相同。两版及修后的 112 个脚下位置分别出现 4、0、0 处低净空。第一次调整把转角支点放到横匾前，实景 329° 处 15 条匾面射线只命中 12 条。最终支点退到同一落台的另一侧，15/15 命中。两跑实走 17.72 / 17.54 米，去回各 6/6 目标，保留原北门与第二条南街三阶入口。[首次返修固定图](store-and-stairs/2bee/22-south-shop.png) · [中间支柱遮字](store-and-stairs/f541/43-field-329.png) · [修正后的原街眼](store-and-stairs/after/43-field-329.png) · [正常登记眼](store-and-stairs/after/22-south-shop.png) · [右侧](store-and-stairs/after/43-from-right.png) · [后梯转角](store-and-stairs/after/43-from-turn.png) · [射线及走测](store-and-stairs/comparison.json)

玩家图 07 对应地块 46。前梯 5 级，门槛至原梯脚的平面长度 3.00 米，实走室内起点与外脚高差 0.53 米。后梯 33 级，平面长度 11.96 米，实走高差 5.78 米。每条路均从自己门内穿槛到外侧，再回到门内。2019 年街眼可证公共下巷、石级和白牌墩，试作的私人双梯规模、门牌与屋后动线保留为游戏设计。[从已走到的前梯脚看门](store-and-stairs/07-doors/07-front-threshold.png) · [从后梯脚看门](store-and-stairs/07-doors/07-rear-threshold.png) · [两处门内外脚点与每级承托](store-and-stairs/07-two-entrances.json) · [同址证据与来源边界](../../public_edges/STRUCTURE.md)

30 号依据石墙、窄窗与门口的相对关系补了有荫的公共墙脚，34 号以三眼交会的栏角定位。从街肩进巷的接线与原西片八条路线分别去回。42 号住宅楼梯在父版从原路进入时停在 1.397 米，正式版跨坡衔接并保留校门支线。原停点、两向路程与旧图分别存档。[30 与 34 原街眼、游戏机位及逐线实测](west-streets/README.md) · [42 原失败和同眼修后](school-crossing/README.md) · [逐地块清单](../../../evidence/plots.tsv)

## 收件、旧南线与登记入口

历史 500 米五组走骑矩阵为 16/20。此次用相同的 CQ_ROUTE=south、固定 60 Hz、原 GDScript 和四个方向/出行方式重跑其四个失败。另测南区路江侧铺面的三个登记接头和原区 26 条双向道路。

| 旧南线 | 到达目标 | 真实路程 | 对上个公开对照停点的差距 |
|---|---:|---:|---:|
| 步行 去程 | 5/6 | 106.004 米 | 2.3 毫米 |
| 骑行 去程 | 5/6 | 106.824 米 | 0.0 毫米 |
| 步行 返程 | 0/6 | 7.819 米 | 15.5 毫米 |
| 骑行 返程 | 0/6 | 11.003 米 | 0.0 毫米 |

三个接头共 6 个方向，9/9 项。试玩用 `--explore-500 --nanqu-riverwalk`。原区两条因隧道坡面停骑的路线和被花池碰住的住宅回头弯都在本版复跑，原故障与修后资料留存。[旧停点与命令](south-exact-comparison.json) · [原住宅弯道](west-residential) · [其他原车线失败](prior-road-stops) · [可用南区路接头](../../../street_groups/nanqu_rail_grade/README.md)

## 真实视锥与 100 米分块

25 格从原生场景取得各自实际几何包围盒。按六个相机平面区分完整可见、相交和画外，再在相近距离档中排序。急转、跨格、仰俯、横竖画幅、远裁剪等 12 个姿态比较普通和全细节，另在 35 个站位比较加载及碰撞。后台最多 2 格，近景同时显示 5 格，驻留上限 8 格。全细节和普通近远景会有不同 LOD，实测内存见逐站表。[近距同档取画面内地块](../../evidence/cells/storefront-final/visible-ties.json) · [十二姿态与旧点积法](../../evidence/cells/storefront-final/frustum-comparison.json) · [25 格包与 35 站](../../evidence/cells/storefront-final/comparison.json) · [2500 点地表](../../evidence/cells/storefront-final/full-and-paged-2500.json)

## 原 200 米 R24 build 25b 与联合回归

Linux 使用固定版 Godot 执行 Windows 验收入口对应的同一 GDScript、参数、路径批次及原计时。控制台、退出码、图像、首班存读档和历史失败均可复查。

| 检查 | 本次结果 |
|---|---|
| 首班教学、存读、重进柜台、自由订单 | 85/85，退出 0 / 4/4，退出 0 / 7/7，退出 0 / 8/8，退出 0 |
| 市场到 201、修车与院门 | 5/5，退出 0 / 10/10，退出 0 |
| 原区实骑，去 / 回 | 26/26 / 26/26，每向 3 批 |
| 原地面道路断面 / 网格记录 | 16,004 / 10,000 |
| 组合地块实走 | 36/36 个方向，95/95 项 |
| 北入口原规约 | 45/305，退出 2。同历史比较新增失败 0，消失 0，失败内容有变化 0 |
| 连续计时 | 0e0855d7 已实跑 25 项；450 帧和补充软件计时安排在最终 07aaf97b 候选。 |

严格报告退出 1。图形后端为 OpenGL API 4.5 (Core Profile) Mesa 25.0.7-2+deb13u1 - Compatibility - Using Device: Mesa - llvmpipe (LLVM 19.1.7, 256 bits)。文中的性能数据均来自云端软件渲染。Windows Forward+ 和 RTX 计时由工作站在同一候选上登记。[逐次引擎警告和错误行](engine-diagnostics.json) · [原生逐项返回](actual-results.json) · [北入口历史失败的坐标和高度](north-comparison.json) · [原区地面数值比较](original-ground-comparison.json) · [22 张原生画面](registered/README.md) · [窗口证据](window.json)

工作盘验收后可用 4.91 GiB；原生输出归档 84,158,421 字节，SHA-256 `bbbac2a88920b106b51de091eacc24421c7e44e73300cdd542d12f0bc0b7d0c8`。受限的历史远景与实景照片按原授权作观察。[运行原始包](cloud-run.tar.gz) · [逐文件 SHA](raw-manifest.json) · [磁盘变化](storage.json)

实际导出外圈地表含 84 块网格、638,955 个导出顶点记录，东西南北的水平范围均为 −250 至 +250 米。本次候选核对地表 GLB 与 Blender 复开的对照对象具有相同运行 GLB 指纹。2500 个每十米一处的射线中 2484 处有承托，16 处没有命中。普通分块与全细节在同址各层高度上的差异为 0。[500 米实物足迹](original-outer-footprint.json) · [地块入口与四边](original-entry-and-edge-checks.json) · [2500 个位置的各层地面](../../evidence/cells/storefront-final/full-and-paged-2500.json)

## 连续软件计时与原始巡检图

中间美术版本保留 25 项已经完成的正式检查。原连续帧和补充软件采样统一在最终制作提交 07aaf97b 运行。

原分区巡逻 14 条，实际完成 28/28 个方向，共 3453.99 米。七组原生图版、原图和各项命令收在运行包；中央梯坎和院坝另有两对与原玩家图的对照。[院坝、中央梯坎](formal-street-comparison.jpg) · [原始运行包](cloud-run.tar.gz) · [首班及各次退出](actual-results.json)

同一分支已从 GitHub 单独取回模型、源和玩家返图，逐件核对 SHA-256 和长度。[游戏文件指纹](game-lfs-readback.json) · [临时支柱版本](first-shop-source-lfs-readback.json) · [同位画面与碰撞实证](shop-and-frustum-lfs-readback.json) · [原生街眼公开下载校验](shop-public-images.json)
