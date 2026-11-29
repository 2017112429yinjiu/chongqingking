# 16 雷家坡西匝道接隧道

OSM 西匝道 1256839997 和隧道 1256840006 共用节点 11684497743，东侧接回已有道路。父版可骑西桥板在该接头处露出裸端。按完整平面复建 284.82 米通道，在东侧保留现有洞门和最后 12.7 米车面。衬砌、排水、坡度和路肩按相邻游戏路面拟合，现场断面测绘仍缺。原双向停点和每次改后的实际轮迹分别归档。

西口只裁穿过通道的旧挡墙和地表。东口旧中分带保留，核心地坪在车道穿出处沿洞顶起坡，与外围承托连续。游戏采用原地坪的材质、属性、索引及 LOD。原矩阵和玩家轮迹由官版 Godot 4.6.3 写出，52 个目标逐个驾驶。[地图控制](connected-ways.json) · [旧障碍](../evidence/bore/attempts) · [双向骑行](../evidence/bore/bore-ride.json)

在仓库根目录运行 Blender 4.3.2 的 `--background --factory-startup --python work/scene_r24/district_refresh/player_return22/ramp_portal/bore.py -- 输出目录`。重建需要原外区源和南区路 04／06／51 源，增量在游戏中登记为 return22-bore。
