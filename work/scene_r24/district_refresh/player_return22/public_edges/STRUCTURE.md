# 凉亭子店廊与上下两条入口

玩家返图 22 对应地块 43。2019 年 6 月 29 日正眼可辨砖砌街墙、左右门洞、阶上内凹的店口、深绿横匾和浅青色马赛克回折阳台。两侧原站可辨窗间实墙、阳台和临街边的转折。横匾端点在游戏坐标 E105.56/N164.43 与 E108.85/N166.05，约 3.67 米，三眼留一误差约 1.2 米。自绘招牌采用“生活超市”。照片供观察，发布的几何与贴图均独立制作或取自已有授权材料。[正眼](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291519265961L&heading=329&pitch=0&fovy=70&width=800&height=500) · [右侧](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291519229851L&heading=287&pitch=0&fovy=70&width=800&height=500) · [左侧](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291519293591L&heading=22&pitch=0&fovy=70&width=800&height=500)

以横匾左端为零点，沿街端点定横轴。父版住宅外墙斜穿此基准，后梯上平台比店前地面高 4.910 米。原两排 0.12 米的楼板在店脸后方结束，第二层与后门平台在平面和高度上交叠。修订把街面柱间、楼板、窗洞两侧和檐口收至在用住宅的实墙，转折阳台让出上平台与后门。游戏后梯继续使用父版 22 个朝上多边形和 90 个顶圈坐标，分别为两平台及 6、14 级踏步。宽 1.72 米，总高差 2.862 米。原踏面下重做连续梯板、梯腹、侧缘及落地承托，保留北门、两梯跑与南侧街前铺带。游戏内楼板、承托和门后室内按现有动线拟合。

玩家返图 07 对应地块 46。2019 年相邻街眼能确认公共下巷、石级、店边、白牌墩和树下铺面。住户前后台阶和踏级数沿用试作楼的门洞标高。这两眼没有拍全私人双梯。[下巷](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291518255991L&heading=137&pitch=0&fovy=70&width=800&height=500) · [回看街边](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291518255991L&heading=169&pitch=0&fovy=70&width=800&height=500)

从仓库根目录用固定版 Blender 重建到一个独立的现有目录。生成的 acceptance-public-fronts.blend 在库内对应 public-fronts.blend，GLB 和安装表分别对应游戏 assets/district_500/return22-fronts.glb 及同名 JSON。更新后从正常 first_shift 重新烘焙分块。

```sh
blender --background --factory-startup --python-exit-code 1 --python work/scene_r24/district_refresh/player_return22/public_edges/walkable_fronts.py -- "$CQ_QA_DIR"
```
