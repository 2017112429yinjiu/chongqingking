# 南区路分隔墙脚的原图和实测

制作提交 `b2f9e25430899c5d02275af8e755719586c15808`，父版 `e19b0c345888857339586f45f94608280a6dc319`。Godot 4.6.3 的正常首班场景使用同一相机、相同垂直视场和日照重新绘图。云端为 Mesa llvmpipe、OpenGL Compatibility。玩家可从 `--explore-500 --refresh-plot=nanqu-wall` 走到墙边。[正常入口原生图](normal-entry-preview.png) · [试玩方式](../../../PLAY.md) · [可编辑源与两份增量网格](../../../nanqu_wall_foot/README.md)

## 原机位和低机位

| 位置 | 父版 1280 × 720 | 修后 1280 × 720 | 最大通道差超过 12 的像素 |
|---|---|---|---:|
| Windows 报告的原眼 | [原图](windows-nanqu-wall-before.png) | [原图](windows-nanqu-wall-after.png) | 4,166 |
| 低处沿墙看 | [原图](low-along-the-wall-before.png) | [原图](low-along-the-wall-after.png) | 21,745 |
| 低处回望核心 | [原图](low-back-to-the-core-before.png) | [原图](low-back-to-the-core-after.png) | 20,678 |

三对图的相机、投影矩阵和光照逐项相同。原眼在固定近墙矩形区内有 3,798 个像素变化超过 12 级，区外有 368 个。全部超过 12 级的差异都在墙脚矩形 x=162–326、y=408–507 里，其他位置超阈值像素为零。报点处的父版和修后 RGB 另存供对照。[墙脚原始像素裁切](reported-pixels-1to1.png) · [机位与色值](frame-comparison.json) · [修前矩阵](before-matrices.json) · [修后矩阵](after-matrices.json)

## 报告像素的第一层

前四点在父版最先看到的土面也有实体碰撞。第五点最先看到河岸的竖直侧面，物理射线已经落在沥青。表中高度为修后首个可见交点的游戏 U 值。

| 像素中心 | 修前可见物 | 修后可见物 | 修后物理首碰 | 修后高（米） |
|---|---|---|---|---:|
| 274.5, 433.5 | `COL_Outer500_Surface_07_03` | `COL_EastSeam_Nanqu` | `COL_EastSeam_Nanqu` | 9.1886 |
| 252.5, 426.5 | `COL_Outer500_Surface_07_03` | `COL_EastSeam_SplitterWall` | `COL_EastSeam_SplitterWall` | 9.2834 |
| 286.5, 447.5 | `COL_Outer500_Surface_07_03` | `COL_Road_1189963547_0_asphalt` | `COL_Road_1189963547_0_asphalt` | 9.1833 |
| 299.5, 453.5 | `COL_Outer500_Surface_07_03` | `COL_Road_1189963547_0_asphalt` | `COL_Road_1189963547_0_asphalt` | 9.1815 |
| 265.5, 454.5 | `R22_Bank_Outer` | `COL_EastSeam_Nanqu` | `COL_EastSeam_Nanqu` | 9.1894 |

同层高度窗共测 4,845 点。原先有 279 点先碰到穿进路面的土，修后首先命中沥青。345 个外围对照点、17 列高架分层测线、9 个原路面和构筑网格各自逐项一致。[正常分格首碰](normal-first-hits.json) · [全细节首碰](full-detail-first-hits.json) · [全部逐点原始记录](roadbed-survey.zip)

按两层实有沥青的上包络，露出土面由 0.167570 降至 0.000000 平方米。五个土面三角形全部落在实有沥青投影内，五个不同顶点的六个索引收至 U9.125 米。视觉河岸的五个原面作局部裁切，其余 40,723 个三角形保有原索引。两层沿用原着色器，外区土面仍有一个静态碰撞体，河岸层的实体数为零。[实有道路上包络](visible-soil-area.json) · [原始通道和索引核对](protected-source-arrays.json) · [复开 Blender 4.3.2](blender-reopen.json) · [从可编辑源重新导出](blender-reexport.json)

## 正常车与步行

在首班和探索入口分别测试南区路、中兴路南口、中兴路北口和住宅路 734116595。每条路线均独立使用原车输入通过原核心边界。路程按每物理帧相加。

| 路线 | 首班去／回（米） | 探索去／回（米） |
|---|---:|---:|
| 南区路 | 56.40／56.43 | 56.40／56.43 |
| 中兴路南口 | 53.99／54.01 | 53.99／54.01 |
| 中兴路北口 | 67.95／68.16 | 67.95／68.16 |
| 住宅路 | 44.07／44.01 | 44.07／44.01 |

两种入口各 8/8 到达，车体离地和车轮偏离指定车面均为零。另测 10 个边线方向、476 个接头首碰和 35 次分格切换。1256840008 下坡、上坡各骑 70.76、71.72 米。街侧步带至 24 号去／回 37.88／37.91 米。历史南侧四个未通方向另保留停点和原输入。[逐向运动与历史停点](targeted-results.json) · [道路各截面](road-joints.json)

工作站报告父版 Windows 八向 8/8、核心 52/52。云端在接到墙脚新坐标时保留了父版已完成的 25 个正式功能／道路用例，正在进行的父版连续软件计时退出 143。这份原始运行包也保留了首轮分格测试在 Godot 无窗口虚拟渲染器上装配网格时报告的错误和两次复跑。三次各测 35 个位置。[分格逐次记录](cell-renderer-repeats.json)。同时保留新候选导入时首次类型检查失败和修复后成功的输出。两版原生截图进程都退出 0。关闭渲染器时各报相同的两条 349,524 字节纹理释放错误，严格日志检查均为 2。[Windows 观察记录](windows-observations.json) · [父版计时中止记录](parent-run-interruption.json) · [运行包与各文件散列](raw-manifest.json) · [游戏资产公开回读](game-lfs.json)

[本版首班、市场、修车、全路巡检与正常游戏原图](final-play.md)
