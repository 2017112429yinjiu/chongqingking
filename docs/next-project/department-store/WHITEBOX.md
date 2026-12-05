# 山城百货 · 两层白模 02

本页保留白模 02 的图像和读数。随后复走又修合挑廊两端扶手，现行漫游已经铺设材质并布光。[两处新接缝、贴图版实机图与漫游入口](FINISHES.md)

从一楼低街卷闸门内开始，WASD 移动，鼠标环顾，Shift 快走，Esc 释放鼠标，单击画面继续环顾。[启动本机漫游](../../../work/department_store/漫游山城百货.cmd) · [Blender 可编辑源](../../../work/department_store/source/store.blend) · [独立 Godot 工程](../../../work/department_store/game/project.godot)

沿一楼日杂柜走到主梯，上二楼能在玻璃门内看到高街。在挑廊越过栏杆找一楼的筐，穿过茶座，从开水间旁的后勤梯下到收货长廊，再绕回值班窗。整圈都在室内。装卸门、卷闸门、沿街玻璃门和外窗都有实体阻挡。外观审看机位供核对建筑和坡街的关系。

## 值班窗靠外墙的接缝

原机位左侧的窗墙少了一段。在旧版实际导入的网格上，离地 0.50 米处，窗下墙裙到外墙内表面相隔 0.630 米；在 1.63 米眼高处，观察窗到外窗玻璃相隔 0.704 米。白模 02 将窗下墙体、窗框端柱和上方过梁接到外墙，并将后隔墙接到西侧外墙和楼板底。中间保留 0.90 米的值班室入口。[玩家标注](../../../work/department_store/qa/duty_joint_reference/player.png)

![值班窗原机位、门厅侧及室内侧的修前修后画面](duty-window-joint.jpg)

同一份检查分别在旧版和本版上运行。修后，上述两处测得的净空均为 0 毫米。复查同时修正了一楼收货间隔墙端头、二楼开水间隔墙与屋面板之间的 0.26 米空隙，以及八根柱顶到屋面板的 0.12 米空隙。检查覆盖局部接缝、可通行的门洞和两层四面外墙的窗台、窗侧、窗头及楼板交界，分别对导入网格与玩家碰撞从两侧采样。玩家用同一控制器正反两次经过值班室入口并走完两层环线，三处外门仍将玩家挡在室内。[旧版接缝测量](../../../work/department_store/qa/duty_joint_reference/recheck/wall_joints.json) · [修后接缝测量](../../../work/department_store/qa/duty_joint_final/walk/wall_joints.json) · [修后行走与街侧边界](../../../work/department_store/qa/duty_joint_final/walk/walk.json)

## 实机画面

下表的十张图均由白模 02 重新截取。两层室内的图位顺序对应概念稿，外观另有低街和高街各一张。[两层概念图](SCENES.md) · [白模 01 四视角存档](whitebox-01.jpg)

| 一楼 | 二楼 |
| --- | --- |
| [低街门内和值班窗](../../../work/department_store/qa/duty_joint_final/views/01_duty.jpg) | [高街门内与主梯平台](../../../work/department_store/qa/duty_joint_final/views/05_high_door.jpg) |
| [日杂厅与挑空](../../../work/department_store/qa/duty_joint_final/views/02_goods.jpg) | [茶座与临窗桌凳](../../../work/department_store/qa/duty_joint_final/views/06_tea.jpg) |
| [验货秤台与箱堆](../../../work/department_store/qa/duty_joint_final/views/03_receiving.jpg) | [开水间、洗槽与茶桶](../../../work/department_store/qa/duty_joint_final/views/07_water.jpg) |
| [收货侧的后勤梯](../../../work/department_store/qa/duty_joint_final/views/04_service.jpg) | [挑廊俯看日杂柜](../../../work/department_store/qa/duty_joint_final/views/08_gallery.jpg) |
| [低街立面、招牌与雨棚](../../../work/department_store/qa/duty_joint_final/views/09_low_exterior.jpg) | [高街立面与挡土边](../../../work/department_store/qa/duty_joint_final/views/10_high_exterior.jpg) |

## 尺度和已执行的检查

- 主体按 64 × 24 米搭建，两层楼面标高分别为 0 和 4.2 米，屋面板底为 8.4 米。两座折返梯各有 24 级，玩家眼高 1.63 米。真筐、柜台、茶桌、凳子和秤台用简化体块查尺度。当前只有一套静态摆法，随机陈设留到场景阶段第 4 步。
- Blender 4.3.2 已重新打开保存的源文件。110 个网格对象按结构、屋面、外墙、房间、设施和街侧背景分组。用 Godot 4.6.3 的正常启动场景和同一玩家控制器，连续走完 35 个路线点，再原路反向走完。两座楼梯都经过上行与下行。
- 持续向三扇外门、三处外窗和挑廊栏杆行走，角色都停在内侧。沿四面外墙选六个高度、每隔 0.5 米测一个位置，2,088 条射线全有阻挡。另测到挑廊看向日杂柜的视线，以及一楼两个相距 56 米的室内落脚点。职业瞬移、多人碰撞和对战平衡属于后续玩法验证。[物理走查逐项结果](../../../work/department_store/qa/walk02/walk.json)
- 首轮画面里，挑廊近处的柱子遮住柜台，茶座与挑廊也缺少清晰分界。第二轮调整了机位，补上茶座玻璃隔断、外墙上的钟面背景、后勤梯扶手阻挡和街侧挡土边，再运行相同路线。[首轮挑廊](../../../work/department_store/qa/views01/08_gallery.jpg) · [调整后挑廊](../../../work/department_store/qa/views02/08_gallery.jpg)

## 工程入口

几何、陈设和碰撞尺寸共同定义在建模脚本中。用仓库内的 Blender 4.3.2 运行脚本，可重新生成可编辑场景、运行模型和碰撞清单。图中文字取自已有的 Noto Sans CJK SC Bold，随场景保存为网格。字体源文件 SHA-256 为 `b5f0d1a190a7f9b43c310a8850630af12553df32c4c050543f9059732d9b4c0a`。[建模脚本](../../../work/department_store/source/build_store.py) · [字体来源版本](../../../work/assets_incoming/r20_noto/source_commit.txt) · [字体署名与 OFL 许可](../../../work/assets_incoming/r20_noto/LICENSE.txt)

从仓库根目录可独立重跑室内行走、接缝检查和固定机位截图。每次给 `-Run` 传一个新的目录名，结果保存在场景工程的 `qa` 下。[验证脚本](../../../work/department_store/qa/verify.ps1)

```powershell
& ./work/department_store/qa/verify.ps1 -Run review_01
```
