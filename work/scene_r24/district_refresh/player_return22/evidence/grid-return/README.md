# 05、07、11 格的真实角色与报告机位

物理与美术提交 `07aaf97b804fc32e76026c3283db31e403ed059e`，桌面父版 `e9738a78232d906a2290787561714b347c9d2267`。云端从固定版 Godot 的正常首班场景生成 1280 × 720 原生画面。报告眼保留原登记矩阵；玩家眼另由连续实走记录。先期表使用三位小数重建相机。现已取得 Windows 原始 50 帧、25 格支承和每眼目标，北、南旧眼俯角均为 2.0045°。[逐眼原大图与精确注册复拍](windows-e9738a78/README.md)。[地图和脚本](../../grid_review/README.md) · [全部数值与玩家脚点](comparison.json)

最终结果列在完整冷导入的精确 Git 工作树复拍；较早制作检出的四张同眼另作比较，两次的逐帧差异保存在 comparison.json。[工作树、制作检出及编辑器标识](visual-staging-identity.json)

| 位置 | 桌面父版的云端同眼 | 结果同眼 | 可到达的玩家眼 |
|---|---|---|---|
| 07 路肩与车库上空 | [原生图](parent/07-board-and-road.png) | [原生图](current/07-board-and-road.png) | [实走眼高](public/outside-07-pavement-across-right-foreground.png) |
| 11 向北，历史低眼 | [原生图](parent/11-west-north.png) | [原生图](current/11-west-north.png) | [实走眼高](public/outside-11-inferred-west-from-north.png) |
| 11 向南，历史低眼 | [原生图](parent/11-west-south.png) | [原生图](current/11-west-south.png) | [实走眼高](public/outside-11-inferred-west-from-south.png) |
| 05 原共巷种子 | [原生图](parent/05-lane78.png) | [原生图](current/05-lane78.png) | [实走眼高](public/outside-05-jiefang-to-podium-and-lane.png) |

07 标记像素的父版首个可见交点距相机 59.723 米，旧屋顶覆盖射线 40/54，改后 0/54。保留的中间帧只修了屋面，能单独识别原碎石的齿状边。[中间帧](roof-only-full-detail/07-board-and-road.png) · [Blender 重开](blender-reopen.log) · [退下的六个组件](blender-geometry.json)

前景原始地面在 310,080 个点上按材质取样，改为连续碎石的旧铺面约 21.39 平方米、最大断面宽 1.375 米。右前景限定矩形内有 18,155 个像素的最大通道变化超过 12。两种材质来自本区真实运行的相邻表面，三张散石图为 Dimitrios Savva 的 Poly Haven CC0 扫描。同一批物理射线命中原核心铺面，碰撞位置最大差 0.000000 米。[地表与 UV 复算](pavement-section.json) · [纹理来源](gravel-source.json) · [父版相机矩阵](parent/matrices.json) · [结果相机矩阵](current/matrices.json)

05 旧眼位于星辰花园裙房轮廓内。真实角色从解放西路及东侧接近，两次实际碰到原裙房；公开步行脚点位于临街一侧。11 的旧沥青被后建的种植坡覆盖。两向实际走到同一平面点，能站在坡面上观察。种植坡上的行走是游戏可达性，登记人行路是 OSM 734116598。院墙、坡面和原有修车玩法都保留。[原固定眼物理和可见网格](parent/grid-owner-and-contact.json) · [当前实测](current/grid-owner-and-contact.json)

| 实际往返 | 到达目标 | 去程 m | 回程 m | 返回起点误差 m |
|---|---:|---:|---:|---:|
| 07-core-street-to-eye | 3/3 | 7.86 | 7.97 | 0.08 |
| 07-low-pavement-from-west | 4/4 | 18.08 | 18.11 | 0.05 |
| 11-inferred-west-from-north | 6/6 | 22.88 | 22.80 | 0.02 |
| 11-inferred-west-from-south | 5/5 | 12.07 | 11.67 | 0.05 |
| 11-from-repair-frontage | 2/8 | 17.73 | 17.51 | 0.07 |
| 05-jiefang-to-podium-and-lane | 6/8 | 46.43 | 45.77 | 0.08 |
| 05-east-public-side-to-lane | 3/4 | 21.41 | 19.54 | 0.07 |
| 07-from-54-common-lane-to-former-roof-projection | 6/6 | 22.00 | 21.91 | 0.15 |
| 07-pavement-across-right-foreground | 6/6 | 16.59 | 16.63 | 0.09 |

每条线路在起点生成同一名角色，到阻挡前或目标处转身，逐站走回。去程未达到目标的格子保留首撞、已达站和完整返程。按 OSM 人行路中心和两侧一米另测了三条进路。[父版真实输入](parent/exterior-walks.json) · [结果真实输入](current/exterior-walks.json) · [人行路四条结果](registered-footway/exterior-walks.json) · [真实玩家镜头与脚点](player/player-camera-frames.json)

正常游戏可直接进入修车铺街肩 `--explore-500 --repair-court`；观察裙房设置 `--refresh-plot=grid05-frontage`，原铺面设置 `--refresh-plot=grid07-paving`；坡顶的游戏观察脚点为 `grid11-bank-north` 和 `grid11-bank-south`。各项均从正常首班场景启动。[试玩入口](../../PLAY.md) · [构建与新对象](revision-scope.json)

四条玩家走线均在最终 Git 检出实跑，分别从真实角色相机记录出发、折返及回到起点，共 12 张 1280 × 720 原生帧。先前制作检出一次退出 137，三个已完成旅程及第四条的第一帧保留在原始包中。两检出的重合画面另列逐张哈希和像素比较。[最终 12 个脚点与镜头](player/player-camera-frames.json) · [先前检出逐帧比较](player/staging-to-signed-player-frames.json)

## 从解放西路看裙房

附图取自在用街肩去程已经走过的第 2、3 站，脚下碰撞与真实眼高逐项保留。原外墙前近照保留以显示折返原因。[解放西路街肩](05-street/05-roadside-to-podium.png) · [转角斜望](05-street/05-corner-along-frontage.png) · [实走脚点、眼高与方向](05-street/guide.json)

## 西侧地图人行路 OSM 734116598

| 验证线 | 去程到站 | 去程 m | 原路回街 m |
|---|---:|---:|---:|
| 11-boardwalk-734116598-center | 14/14 | 34.78 | 34.01 |
| 11-boardwalk-734116598-river-side | 14/14 | 33.80 | 32.93 |
| 11-boardwalk-734116598-land-side | 0/14 | 3.19 | 2.85 |
| 11-through-the-bank-on-foot | 10/10 | 34.85 | 35.14 |

[街边起步](registered-footway/11-boardwalk-734116598-center-street.png) · [原地转身](registered-footway/11-boardwalk-734116598-center-at-turn.png) · [走回街边](registered-footway/11-boardwalk-734116598-center-returned.png) · [玩家轨迹](registered-footway/player-exterior-walk.json)


街肩第一张的中央视线在 6.51 米碰到保留的 26 号窗框；转角图中央视线在 18.98 米碰到星辰裙房分格店面。上部中央和右侧仍有 26 号原模型或原楼壳的前景。现场证据支持的裙房边界与游戏里的遮挡分别记录。[两处各五个像素的可见及物理首撞](05-street/visible-and-physical-owners.json)

## 玩家从哪个街肩进入 05 格

正常游戏使用已有的街肩入口 `--explore-500 --refresh-plot=26`，实测站在东 177.01、北 -123.16 米处。沿解放西路向东顺下坡，至路肩折向南面裙房；转身沿原路回街。靠墙的折返点画面保留，玩家可在抵墙前回身。[街肩正常开局](05-street/26-roadside-normal-entry.json) · [真正玩家从街出发](player/05-jiefang-to-podium-and-lane-street.png) · [抵墙停下](player/05-jiefang-to-podium-and-lane-at-turn.png) · [原路返回](player/05-jiefang-to-podium-and-lane-returned.png)
