# Windows 25 格原帧与最终游戏同眼复拍

桌面采自 `e9738a78232d906a2290787561714b347c9d2267`，50 张原始 PNG 均为 1280 × 720、68° 垂直视场，25 格各含两个相反方向。61,339,888 字节 ZIP 的 SHA-256 为 `6092c6141564a794e07c58e3c72e215b7bb0fc623fa443e450245825a27780ed`，内部清单 66 项逐一校验。云端用原 ENU 眼点、目标和 1.65 米眼高在 `07aaf97b804fc32e76026c3283db31e403ed059e` 的正常首班重新生成 50 帧，五格细节就绪 50/50。渲染后端为 Mesa llvmpipe OpenGL Compatibility。旧版云端也按完全相同的 01a 至 25b 顺序运行。50 组父子相机的视图、投影、裁面、视层及日照逐一相同。Windows 来图使用 RTX 4070 Laptop、Vulkan Forward+。[原包](windows-grid-e9738a78.zip) · [66 项校验](manifest.json) · [Windows 眼点](captures.json) · [脚点](grid-support.json) · [同眼统计](comparison.json)

| 眼位 | Windows 原帧 | 同版本云端 | 最终版云端 | 云端父子差异超过 12 级的像素 |
|---|---|---|---|---:|
| 07a | [原图](windows-original/07a.png) | [父版](linux-parent/07a.png) | [结果](current-native/07a.png) | 25,964 |
| 11a | [原图](windows-original/11a.png) | [父版](linux-parent/11a.png) | [结果](current-native/11a.png) | 0 |
| 11b | [原图](windows-original/11b.png) | [父版](linux-parent/11b.png) | [结果](current-native/11b.png) | 0 |
| 05a | [原图](windows-original/05a.png) | [父版](linux-parent/05a.png) | [结果](current-native/05a.png) | 0 |
| 05b | [原图](windows-original/05b.png) | [父版](linux-parent/05b.png) | [结果](current-native/05b.png) | 0 |

[07 和 11 三列缩图](07-11-side-by-side.jpg) · [05 两向缩图](05-side-by-side.jpg) · [实际云端帧矩阵](current-native/matrices.json) · [实机逐帧与频率](hardware.md)

07a 的原标记 (0.432, 0.262) 在 Windows 首碰旧悬板，距眼 59.956 米。相同父版云端首碰相距 0.00 毫米。最终该线的查询结果为「350 米内无交点」，原来落在悬板上的另两线也已放通。较早的云端加密采样另取 (0.435, 0.267)，旧版距离 59.72 米。该组 54 条射线与这次桌面 19 条逐一留存。直接读取两份 GLB 三角形也复现这三处旧首碰，候选合并网格在相同四条天空线上均无交点。[桌面和父子首碰](ray-comparison.json) · [导出三角形相交值](roof-triangles.json) · [独立复算脚本](roof-triangles.py) · [前一组 54 条](../comparison.json)

右前 (0.80, 0.72) 落在原 200 米铺面，Windows 距眼 6.568 米。最终可见面 COL_Terrain_200m_pavement，物理首碰 COL_Terrain_200m_pavement/CQ_StaticCollision。该点的散石混合权重 0.000，外围过渡带的范围和样本分开登记。[采样位置及原始 RGB](ray-comparison.json) · [散石边断面与面积](../pavement-section.json)

11 的请求眼高 21.279526 米，正北和正南各下俯 2.0045°。桌面采样脚下承托 COL_Outer500_Surface_00_05。由较低沥青脚点直接设置角色与从街口连续走入的落脚高度不同。05 同时保留裙房内的旧取样和从室外步入的真实停点。[两向坡顶和裙房外的玩家实走](../README.md) · [Windows 支承及朝向](verified-windows.json)

8 眼共 19 条视线，云端父版有 19/19 条的首个可见网格名与桌面一致（含两边均无交点）。候选保留 16/19 条原首撞记录。每眼另在相同方向采 13 个分层地面柱，共 104 柱。父版有 104 柱、候选有 104 柱与桌面的逐层名称顺序相同且最大层高差在 2 毫米内。射线使用完整场景，原生画面使用正常分块。Linux 采图采用手动提交完整渲染帧，源包在 Windows 等待多次帧后事件。游戏角色在请求位置经过 12 个物理步后采脚点，最终云端当时着地 50/50。[Windows 全部原始射线](surface-owners.json) · [云端逐线比对](ray-comparison.json) · [两次相机与运行日志](comparison.json)

## 全部 25 格

[Windows 正向](windows-25-a.jpg) · [Windows 反向](windows-25-b.jpg) · [最终版正向](current-25-a.jpg) · [最终版反向](current-25-b.jpg)

| 格 | Windows 正向 | 云端父版正向 | 最终版正向 | Windows 反向 | 云端父版反向 | 最终版反向 |
|---:|---|---|---|---|---|---|
| 01 | [01a](windows-original/01a.png) | [01a](linux-parent/01a.png) | [01a](current-native/01a.png) | [01b](windows-original/01b.png) | [01b](linux-parent/01b.png) | [01b](current-native/01b.png) |
| 02 | [02a](windows-original/02a.png) | [02a](linux-parent/02a.png) | [02a](current-native/02a.png) | [02b](windows-original/02b.png) | [02b](linux-parent/02b.png) | [02b](current-native/02b.png) |
| 03 | [03a](windows-original/03a.png) | [03a](linux-parent/03a.png) | [03a](current-native/03a.png) | [03b](windows-original/03b.png) | [03b](linux-parent/03b.png) | [03b](current-native/03b.png) |
| 04 | [04a](windows-original/04a.png) | [04a](linux-parent/04a.png) | [04a](current-native/04a.png) | [04b](windows-original/04b.png) | [04b](linux-parent/04b.png) | [04b](current-native/04b.png) |
| 05 | [05a](windows-original/05a.png) | [05a](linux-parent/05a.png) | [05a](current-native/05a.png) | [05b](windows-original/05b.png) | [05b](linux-parent/05b.png) | [05b](current-native/05b.png) |
| 06 | [06a](windows-original/06a.png) | [06a](linux-parent/06a.png) | [06a](current-native/06a.png) | [06b](windows-original/06b.png) | [06b](linux-parent/06b.png) | [06b](current-native/06b.png) |
| 07 | [07a](windows-original/07a.png) | [07a](linux-parent/07a.png) | [07a](current-native/07a.png) | [07b](windows-original/07b.png) | [07b](linux-parent/07b.png) | [07b](current-native/07b.png) |
| 08 | [08a](windows-original/08a.png) | [08a](linux-parent/08a.png) | [08a](current-native/08a.png) | [08b](windows-original/08b.png) | [08b](linux-parent/08b.png) | [08b](current-native/08b.png) |
| 09 | [09a](windows-original/09a.png) | [09a](linux-parent/09a.png) | [09a](current-native/09a.png) | [09b](windows-original/09b.png) | [09b](linux-parent/09b.png) | [09b](current-native/09b.png) |
| 10 | [10a](windows-original/10a.png) | [10a](linux-parent/10a.png) | [10a](current-native/10a.png) | [10b](windows-original/10b.png) | [10b](linux-parent/10b.png) | [10b](current-native/10b.png) |
| 11 | [11a](windows-original/11a.png) | [11a](linux-parent/11a.png) | [11a](current-native/11a.png) | [11b](windows-original/11b.png) | [11b](linux-parent/11b.png) | [11b](current-native/11b.png) |
| 12 | [12a](windows-original/12a.png) | [12a](linux-parent/12a.png) | [12a](current-native/12a.png) | [12b](windows-original/12b.png) | [12b](linux-parent/12b.png) | [12b](current-native/12b.png) |
| 13 | [13a](windows-original/13a.png) | [13a](linux-parent/13a.png) | [13a](current-native/13a.png) | [13b](windows-original/13b.png) | [13b](linux-parent/13b.png) | [13b](current-native/13b.png) |
| 14 | [14a](windows-original/14a.png) | [14a](linux-parent/14a.png) | [14a](current-native/14a.png) | [14b](windows-original/14b.png) | [14b](linux-parent/14b.png) | [14b](current-native/14b.png) |
| 15 | [15a](windows-original/15a.png) | [15a](linux-parent/15a.png) | [15a](current-native/15a.png) | [15b](windows-original/15b.png) | [15b](linux-parent/15b.png) | [15b](current-native/15b.png) |
| 16 | [16a](windows-original/16a.png) | [16a](linux-parent/16a.png) | [16a](current-native/16a.png) | [16b](windows-original/16b.png) | [16b](linux-parent/16b.png) | [16b](current-native/16b.png) |
| 17 | [17a](windows-original/17a.png) | [17a](linux-parent/17a.png) | [17a](current-native/17a.png) | [17b](windows-original/17b.png) | [17b](linux-parent/17b.png) | [17b](current-native/17b.png) |
| 18 | [18a](windows-original/18a.png) | [18a](linux-parent/18a.png) | [18a](current-native/18a.png) | [18b](windows-original/18b.png) | [18b](linux-parent/18b.png) | [18b](current-native/18b.png) |
| 19 | [19a](windows-original/19a.png) | [19a](linux-parent/19a.png) | [19a](current-native/19a.png) | [19b](windows-original/19b.png) | [19b](linux-parent/19b.png) | [19b](current-native/19b.png) |
| 20 | [20a](windows-original/20a.png) | [20a](linux-parent/20a.png) | [20a](current-native/20a.png) | [20b](windows-original/20b.png) | [20b](linux-parent/20b.png) | [20b](current-native/20b.png) |
| 21 | [21a](windows-original/21a.png) | [21a](linux-parent/21a.png) | [21a](current-native/21a.png) | [21b](windows-original/21b.png) | [21b](linux-parent/21b.png) | [21b](current-native/21b.png) |
| 22 | [22a](windows-original/22a.png) | [22a](linux-parent/22a.png) | [22a](current-native/22a.png) | [22b](windows-original/22b.png) | [22b](linux-parent/22b.png) | [22b](current-native/22b.png) |
| 23 | [23a](windows-original/23a.png) | [23a](linux-parent/23a.png) | [23a](current-native/23a.png) | [23b](windows-original/23b.png) | [23b](linux-parent/23b.png) | [23b](current-native/23b.png) |
| 24 | [24a](windows-original/24a.png) | [24a](linux-parent/24a.png) | [24a](current-native/24a.png) | [24b](windows-original/24b.png) | [24b](linux-parent/24b.png) | [24b](current-native/24b.png) |
| 25 | [25a](windows-original/25a.png) | [25a](linux-parent/25a.png) | [25a](current-native/25a.png) | [25b](windows-original/25b.png) | [25b](linux-parent/25b.png) | [25b](current-native/25b.png) |

相同 Linux 后端的 50 组中有 14 组解码后的 RGB 完全相同。两次 Linux 运行都保留活动角色和分块加载，两个制作版本间亦含深度网格等提交。07a 屋面以独立射线和导出网格定位。各眼另列 Windows 和 Linux 的逐像素统计，跨后端对照包含渲染和时序差异。[逐眼结果](comparison.json) · [版本间提交及运行文件清单](revisions.json) · [从游戏正常入口查看](../../../PLAY.md)

父版在 2026-11-29T22:13:03.330594+08:00 按用户要求暂停。2026-11-30T00:30:10.089885+08:00 原进程从 08b 继续，暂停前截至 08a 的 15 张 PNG 均已复核 SHA-256。R24 计时在暂停前已经结束。[逐帧校验与暂停时刻](comparison.json)

## 采图退出记录

| 运行 | 已解码 PNG | 严格退出码 | Godot 进程退出码 | GLES3 析构报告的未释放纹理 |
|---|---:|---:|---|---|
| [父版原始输出](linux-parent/engine.log) | 50 | 2 | 首次脚本未单独记录 | 2 张，699,048 字节 |
| [候选原始输出](current-native/engine.log) | 50 | 2 | 0 | 2 张，699,048 字节 |

两次运行的 50 张图均已完整解码，并逐眼核对成功写盘的记录、视图与投影矩阵和分块加载状态。表中严格退出码保留原值。[父版逐项](linux-parent/capture-exit-review.json) · [候选逐项](current-native/capture-exit-review.json) · [帧与退出记录复核脚本](capture-exit.py)

## 原图复看

逐眼复看最终版两张 25 格总览，并对看 07、11、05 的 Windows 原图、云端父版、云端候选。07a 候选的白墩、桥梁和住区仍在原位，原先横在天空前的矩形屋板已消失，右侧散石与灰铺的收边连续。11a 与 11b 的登记眼仍被种植坡面遮挡，05 的登记眼仍由裙房内部向外看。四个固定视角各自的两套 Linux 解码 RGB 全同。其余眼位覆盖上下行车道、街巷、阶梯、楼墙与岸侧园路。12b 的近处有行人，18a 正面仍为大面积背阴墙，20b 朝一跑上行阶梯。可达视角与按网格固定设置的眼点分别保留。 [坡顶、裙房外与铺面实走](../README.md)

50 眼的角色在 12 个物理步后均已着地。48 眼的云端落脚支承名称与 Windows 起步清单一致。02a 和 02b 的 Windows 起步清单选中 COL_Outer500_Surface_03_01，云端两版脚下射线都落在相邻的 COL_Outer500_Surface_03_00。两眼的最终角色脚点与 Windows 原包逐坐标相同，北坐标为 −200.000381 米。 [逐眼脚点与支承](comparison.json)
