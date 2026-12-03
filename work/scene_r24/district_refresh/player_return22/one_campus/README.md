# 从街边走进同一个校园

在 Windows 双击 `work/试玩校前街边操场.cmd` 可从固定街景附近以正常身高起步。沿街走到石门墩，登三级石阶，在前坪向左转，穿过灰石门柱间打开的双扇门。沿院内下坡铺地踏上球场，在场上向西转进教学楼的首层连廊。从连廊回头可以沿同一路线回街。Linux 使用以下入口。

[同一街角的山墙、球场上的长廊与连续往返](evidence/street-corner/README.md)

[父版街边原帧](evidence/02-street-side.png) · [前坪左转](evidence/left-through-original-gate.png) · [球场朝教学楼](evidence/court-to-teaching-wing.png) · [场内回望街边](evidence/inside-look-back.png) · [五组马蹄街往返与校园走测](evidence/first-walk.json)

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --player-return=school-street-side
```

菜家石堡 28 号在 2025 年区政府资料和 2026 年 8 月区教委名录里均登记为精一民族小学校。2024 年杏林与复旦中学外国语学校合并，精一校点迁到蔡家石堡。2019 年街眼记录了杏林中学的石门墩、三级踏步与铺花前坪。游戏沿用这些街面特征，石牌上自绘现行校名“重庆精一民族小学校”，现行牌面的具体样式仍待同址近照。卫星资料提供屋顶、道路和开敞空间的观察尺度，当前游戏院界、坡道、篮球场及教学楼由项目原创。[2025 年学校资料](https://www.cqyz.gov.cn/zjyz/spjy/xxxy/202503/t20250325_14438499.html) · [2026 年名录](https://www.cqyz.gov.cn/bm_229/qjw/zwgk_97157/jczwgk/ywjy/ywjy/jw_gbywgyxx/202608/t20260804_15892250.html) · [逐项来源与影像采集日期](../school_sidewalk/site-history.json)

`f5648f5d` 是玩家退回的对照版。它把第二块场地放在公共路的另一侧，用步桥连接，街上近处的篮架属于这块额外场地。对照帧和当时的通行记录保留在原提交里。[退回版固定机位原帧](https://media.githubusercontent.com/media/2017112429yinjiu/chongqingking/f5648f5d77a8191b6b46098b06725733fc147913/work/scene_r24/district_refresh/player_return22/school_street_side/evidence/fixed/paged-02-street-side.png)

## 制作和复核

`site_plan.py` 是原创场地在游戏坐标内的尺寸、地形和路面接合。 `build.py` 生成一块主球场、两端的篮架、一栋教学楼、一条门内通路和连续的实体院界。 `earth.py` 处理两块旧地表、旧街缘以及抬高步道的西端。41、42 号的完整住宅和门阶仍在原街面。地形网格沿原房基与石墙脚切分。原街眼和场内回望另留 18 个先前土坡穿墙的像素，同时复核渲染网格和碰撞首碰。[两台实测相机和逐点位置](edge-pixels.json)

使用本仓库固定的 Blender 4.3.2 和 Godot 4.6.3。 `rebuild.sh <独立输出目录>` 重建增量并导入。使用另一个新目录运行 `bake_cells.sh <分格输出目录>`，可烘焙原生分格并逐成员核对新缓存与实烘结果。 `one-campus.blend`、`one-campus-grade.blend` 可以分别重开。在 `../dec03_feedback/district-review.blend` 可同时查看街面、相邻住宅以及院内建筑。制作材质沿用项目授权的石材、砂浆、漆铁、玻璃与球场铺装，第三方参考照片仅供观察。[增量重建所需的 7 份源、9 张纹理和 10 个原分格包，含 Git LFS 路径、大小及 SHA-256](source-inputs.json)

`walk.gd` 用正常首班场景里的玩家从原街边走到主球场和教学楼，再原路返回。记录包括门槛的两次穿越、球场和连廊的脚下碰撞对象、全程采样及住宅入口往返。 `views.gd` 使用固定原矩阵和两台真实街面加 1.65 米的相机，先保存正常原帧，再用深度测试测量同一主球场和教学楼的可见部分。
