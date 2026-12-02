# 同一个玩家进校园，再回街边

从正常首班场景的第 24 格街面起步，上三级踏步，在铺花前坪左转。敞开的两扇门连着左右两段墙。从门外能直接看到教学楼和球场。角色穿过门，走过球场到教学楼底层回廊，再沿来路退回街上。[八张原生帧连续对照](player-sequence.jpg)

| 先后 | 玩家相机原帧 |
|---:|---|
| 1 | [街边出生](01-street.png) |
| 2 | [前坪左转](02-left-facing-open-gates.png) |
| 3 | [进入球场](03-just-inside.png) |
| 4 | [篮架近看](04-court-and-hoop.png) |
| 5 | [教学楼下回望](05-arcade-look-back.png) |
| 6 | [从院内看同一扇门](06-return-to-street-gate.png) |
| 7 | [回到前坪](07-back-at-left-turn.png) |
| 8 | [回街转身](08-street-look-back.png) |

Godot 4.6.3、OpenGL Compatibility、Mesa llvmpipe。在与云端试玩相同的关闭日照阴影模式下，去程 **36.85 米**，回程 **36.96 米**，回街脚点距起点 **0.100 米**。28 个步行目标全部到达，最大连续离地 0 个物理帧。玩家角色和相机的实例编号全程相同。门口进入、离开原创游戏空间各执行一次坐标原点切换，脚点、转身及返回均由控制器连续行走。打开日照阴影的首轮也走完了相同路线。[去回逐段、门槛穿越与脚下采样](walk.json)

原校前街的悬薄墙按同一矩阵 30 条射线复查。旧面曾有 9 条可见首撞和 9 条物理首撞，这一版两项均为 0。[沿墙同机位现帧](fixed-along-wall.png) · [旧版原帧与修墙前后](../../school_sidewalk/evidence/README.md) · [逐像素首碰](wall-rays.json)

[原封闭门廊](before-left-return-from-apron.png) · [原街面出生帧](before-normal-front-entry.png) · [本版同站正面](fixed-front-walk.png)

Blender 4.3.2 独立重开街面和校院两份制作源。校院包含六个独立编辑的网格、35 张已打包图像，Godot 运行抽查 19 种材质的颜色图与 UV。首次材质检查将门洞的实时视图也当作普通颜色图，误报一项。用同一正常场景复查，19 种美术材质均有颜色图和 UV，门洞单独核实绑定了实时渲染纹理。[修正检查后的实测](live-materials.json)学校沿革按政府公开记录，球场和教学楼的布局为原创玩法场景。[校院重开](reopen-court.json) · [前坪重开](reopen-front.json) · [892 项分格资源合成校验](baked-cells.json) · [引擎输出及首次导入诊断](native-records.zip) · [返图指纹](verification.json)

本次原生图由云端软件渲染。第一次导入遇到编辑器用户缓存目录不可写，切换到工作区可写缓存后已重新导入。兼容后端的旧街面和首次校园巡检退出时均报告两笔 349524 字节的 GL 纹理释放诊断。详情保存在原始记录中。

正常云桌面实际开在校前街口。该窗口使用原有 play.sh 软件渲染入口，游戏运行时按 F12 留存原帧。20 个制作提交中的 LFS 文件已逐件回读。[正常窗口原帧](normal-play.png) · [窗口、命令与画面尺寸](normal-window.json) · [远端逐文件指纹](public-lfs-readback.json)

[同一制作提交的 R24 全路、首班、存读、修车、市场和软件计时](r24/40e8d058/README.md)
