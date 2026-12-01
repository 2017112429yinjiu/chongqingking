# 长江滨江路 R061 实测

[制作 11acadf8](https://github.com/2017112429yinjiu/chongqingking/commit/11acadf87785e8ec6261f02702b37e8b8f8ec030) 在 Godot 4.6.3 中从正常 `first_shift.tscn` 启动。输入使用原 60 Hz 车辆控制器，同一趟行驶中途放置次数均为零。Blender 4.3.2 重开 9 组网格，10 种材质均有颜色、法线和粗糙度图。运行中对 5 个碰撞网格的 7 个材质槽逐项取得三种纹理和 UV。[原始实骑](rides.json) · [Blender 重开和素材哈希](blender-reopen.json) · [完整采样、命令、日志](raw-qa.zip)

| 行程 | 到达目标 | 实际米数 | 车身离地帧 | 前／后轮向下射线未命中帧 |
|---|---:|---:|---:|---:|
| 江侧上层 · 去 | 82/82 | 295.104 | 0 | 0 / 0 |
| 江侧上层 · 回 | 82/82 | 295.140 | 0 | 0 / 0 |
| 装卸下层 · 去 | 61/61 | 168.315 | 0 | 0 / 0 |
| 装卸下层 · 回 | 61/61 | 168.492 | 0 | 0 / 0 |

下层西端旧车道前缘露高 0.23853 米，去程第 137 帧在 E58.000 实撞装卸街自身。修后前缘位于原有效地面下 0.012 米。最外的去回起点 E52、E219 均接在原有地面，西侧接近段仍可看见植被地表。上下层全程沿原平面站位行驶。西端往返步行均跨过原碰撞点。三处现场眼的服务商高度同为 1.8，游戏依西端和两层净空确定高程。附近绿墩桥沿另一条路线两向各过 27 个目标。[修前首次碰撞与修后逐轮测量](grade-and-drive.json) · [原绿墩桥回归](original-green-pier-rides.json) · [分格包 855 个成员比对](rebaked-archive.json)

| 正常步行路径 | 去程米数 | 回程米数 | 去／回目标 |
|---|---:|---:|---:|
| [下层装卸街](lower-loading-walk.json) | 83.165 | 83.237 | 28/28 · 28/28 |
| [下层西接头 E58](lower-west-join-walk.json) | 21.872 | 21.931 | 7/7 · 7/7 |
| [上层正常入口](upper-street-walk.json) | 53.813 | 53.844 | 15/15 · 15/15 |

| 低位接坡和正反街景 | 失败检查点 | 修后 |
|---|---|---|
| 从外侧地面看向接坡 | [v1](join-v1/west-from-parent-road.png) | [制作版](join-final/west-from-parent-road.png) |
| 从坡上低位回头 | [v1](join-v1/west-facing-back.png) | [制作版](join-final/west-facing-back.png) |
| 桥下装卸街回望 | [v1](join-v1/lower-loading-return.png) | [制作版](join-final/lower-loading-return.png) |
| 上层车道回望 | [v1](join-v1/upper-riverside-return.png) | [制作版](join-final/upper-riverside-return.png) |

| 登记机位 | 原先登记的下层眼点 | 同平面位置的上层眼点 |
|---|---|---|
| s3-05 | [父版](../parent-b7a11076/s3-05.png) · [制作版](registered-final/s3-05.png) | [父版](upper-b7/s3-05.png) · [制作版](upper-final/s3-05.png) |
| s3-06 | [父版](../parent-b7a11076/s3-06.png) · [制作版](registered-final/s3-06.png) | [父版](upper-b7/s3-06.png) · [制作版](upper-final/s3-06.png) |
| s3-07 | [父版](../parent-b7a11076/s3-07.png) · [制作版](registered-final/s3-07.png) | [父版](upper-b7/s3-07.png) · [制作版](upper-final/s3-07.png) |

每对图的眼点、视图矩阵、投影矩阵、视口和日照相同。渲染使用 X11 和 Mesa llvmpipe 的 OpenGL Compatibility，900 × 560。每眼实际加载五个高精度分格。原生图形进程退出时报告过两项纹理释放消息，原文在运行包内。全细节诊断写出了全部六项结果，进程退出码未采到。正常分格实骑及三条步行的退出码均为零。[同位图差异、逐帧射线与退出状态](result.json)

正常试玩可用 `--explore-500 --refresh-plot=binjiang-r061` 从上层进入，或用 `--explore-500 --refresh-plot=binjiang-r061-lower` 在桥下步行。[启动命令与可编辑源](../../README.md) · [原失败检查点](../v1-failed)

## 南区路分隔墙与相邻线路复验

在同一制作提交复拍 Windows 登记的 ENU 眼点和目标、1280 × 720 原尺寸及 68° 垂直视场。道路实碰和可见三角面的五条首碰逐项吻合。按报告顺序为沥青、石墙、沥青、沥青、沥青。原露土投影 0.16757 平方米，收面后为零。4,845 个同层点、外围 345 个保护点及 17 个高架柱位与前次墙脚验收一致。三机位的视图和投影矩阵逐项相同。[原始修前帧](../../../evidence/grid-return/nanqu-wall-foot/windows-nanqu-wall-before.png) · [本版同眼](nanqu-confirmation/windows-nanqu-wall.png) · [原大局部](nanqu-confirmation/wall-foot-at-native-scale.png) · [沿墙低眼](nanqu-confirmation/low-along-the-wall.png) · [反向低眼](nanqu-confirmation/low-back-to-the-core.png) · [首碰与高度](nanqu-confirmation/first-contacts.json) · [各机位像素差](nanqu-confirmation/same-matrices.json)

探索模式在南区路、中兴路南北口和住宅路四条原轨迹上去回 8/8，车体离地与任一车轮失去道路支承均为零。另测解放西路东口及原高架两向。42 号学校公共入口、43 号面街店口和后梯两跑各实走往返。马蹄街 34、35 号去回分别为 12.034／12.106、10.645／10.561 米。34 号近眼的栏角投影与人工点选相差横向 2.78、纵向 0.73 像素。另两眼的竖向残差为 −105.4、+118.0 像素，侧眼的街面高度仍待第二个同址固定点约束。[八向轮迹和轮胎高度](neighbor-checks/eight-directions.json) · [北侧六段实走](neighbor-checks/school-shop-rear-stairs.json) · [马蹄街现场登记](neighbor-checks/matijie/source-register.json) · [原路和返回点](neighbor-checks/matijie/round-trip.json) · [侧眼高差](neighbor-checks/matijie/vertical-cross-check.json) · [原始运行记录](neighbor-checks/raw-neighbor-checks.zip)

云桌面从正常首班场景的滨江探索入口打开，窗口管理器实测 1180 × 812、启动参数 800 × 450、Mesa llvmpipe、OpenGL Compatibility。私有 X11 出图的首次启动失败保留在墙脚原始记录，重开后已保存三张完整原生帧和相机矩阵。[正常试玩窗口](play/normal-game.png) · [窗口与引擎记录](play/window.json) · [逐眼输出和启动记录](nanqu-confirmation/raw-checks.zip)
