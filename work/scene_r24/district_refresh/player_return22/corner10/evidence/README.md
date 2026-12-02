# 解放西路火柴坊转角的原生返图与实走

父版 `469666b589225163b39e339584ec0d057c69371a`。同一台云端 Linux 的 Godot 4.6.3 进入正常 `first_shift.tscn`，按同一视图矩阵、投影矩阵和日照复拍。原玩家格网两眼保持 1280×720、垂直视场 68°。现场朝向与玩家近眼另有分辨率登记。渲染使用 OpenGL Compatibility 和 Mesa llvmpipe。

[查看同机位前后对照](comparison.jpg) · [矩阵、逐像素比较与渲染器](verification.json) · [原始引擎输出](native-run.zip) · [两条街与校前的联合实走及全路巡检](joint/README.md)

| 机位 | 父版原帧 | 候选原帧 | 最大 RGB 通道变化超过 12 的像素占比 |
|---|---|---|---:|
| 10a | [父版](before/10a.png) | [候选](after/10a.png) | 16.29% |
| 10b | [父版](before/10b.png) | [候选](after/10b.png) | 25.10% |
| 10-low-street | [父版](before/10-low-street.png) | [候选](after/10-low-street.png) | 18.67% |
| 10-west-turn | [父版](before/10-west-turn.png) | [候选](after/10-west-turn.png) | 28.35% |

## 正常玩家往返

去程／回程 24.088／24.094 米。两向共计 12 个检查点，原地转身，回到起点的三维误差 0.071 米。[足迹、沿线地面与运行中 PBR 贴图](normal-walk.json)

| 相邻原路线 | 去程 | 回程 |
|---|---:|---:|
| lower_frontage | 27.72 m | 27.72 m |
| uphill_wall | 22.77 m | 22.81 m |
| west_to_both_grades | 23.17 m | 23.20 m |
| frontage_lower | 26.92 m（停） | 57.15 m（停） |
| between_towers | 47.79 m | 47.82 m |
| frontage_upper | 43.51 m | 43.56 m |

[相邻通路实走及折返点](neighbour-walks.json) · [Blender 源复开](blender-reopen.json) · [分块成员校验](baked-cells.json) · [父版层高](parent-sections.json)

街角原树和现有解放西路双向骑行另有联合记录。步带内外侧的高度差、旧车轮位置原层与候选首撞见断面文件。[路缘和车面原始测量](contacts.json)

第一次在西端量到 16.21 厘米高差。补齐找坡后，9 处内外缘的最大横向高差为 2.74 厘米。另外核过 6 个原车轮位置。[修前实测剖面](first-pass/curb-before-blending.json) · [修前街眼](first-pass/corner-before-blending.png) · [修后实际首碰](contacts.json)

两处源分别从头运行制作脚本并重新绘制贴图。两项 GLB、两项运行 JSON 和两组六张纹理的重建结果逐字节相同。[独立重建校验](rebuild-exports.json) · [直接父版的装配脚本校验](parent-registration.json)

旧国浩低街 `frontage_lower_out` 到第 2/7 个目标停住，首个接触体为 `COL_Jiefang25_StoneWingsAndHead`。直接父版与候选停点相距 0.0000 米。
旧国浩低街 `frontage_lower_back` 到第 4/7 个目标停住，首个接触体为 `COL_Jiefang25_StoneWingsAndHead`。直接父版与候选停点相距 0.0000 米。

这条旧线分别从两端实际起步。未完成连续往返。另五条相邻街线均沿用同一实体折返。初次父版定位器只识别旧地形，在已铺设的新街面漏检后误从世界原点出发。改为用原剖面标高查询实际脚下铺面，再在两版用相同输入复走。[同线父版原始记录](parent-neighbour-walks.json) · [初次无效起测](first-pass/false-origin.json)
