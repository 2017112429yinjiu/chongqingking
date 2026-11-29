# 22 张玩家退回图
本轮重现玩家在 Windows 运行 6c81955e 的 22 张原帧。按编号继续，一批交付一批源、运行增量、原生同眼与真实输入记录。当前以本目录、[逐图台账](feedback.tsv)和[原始 PNG](evidence/windows)为准。游戏区仍为 500×500 米。

01 的桌面解由橱门两面板八角约束，镜头的 ENU、目标点和 68° 垂直视场已入库。左上角任务距离只比较角色到面馆的水平距离。02 为 42 号中学公共门口。22 为 43 号南侧廊店。18、19 对应解放西路制作源 waterfront_underpass 的 02 号绿色墩和既有局部桥板。08 需用水槽与洗衣机、窗和树在房间内的三角形共同确定。三维库存项目是定位线索，实际露出的面由同眼核验。[01 镜头](registration/bedroom-01.json) · [实际场景盘点](evidence/registration/intake.json)

首张清单在新恢复的检出重验 22 个原文件。25 格共 2,500 个采样点的原始数据随公开提交保留。前次未提交的 grid-cache-test-v1、临时 Blender 源和运行输出没有出现在重启后的磁盘，后续以重新生成并复跑的数据验收。01／08 优先，其他 20 项及 100 米分块独立登记。


## 01 卧室与 08 洗漱间

在 Godot 4.6.3、Xvfb、Mesa llvmpipe 的正常首班场景重拍了 42 号卧室和 45 号洗漱间。每组前后图均为 960×540，视图矩阵与投影矩阵逐项相同。01 与 08 分别有 35,214 与 42,899 个像素的最大通道差超过 12。重开 Blender 4.3.2 确认五床、45 本书及贴图引用。沿实际门洞走到两处窗前并原路返回，运行记录保留每段输入、脚点和材质绑定。第一轮过道中线正撞两根原承重柱，原输出随复测入库。

[卧室改前](evidence/rooms/01-bedroom-before.png) · [卧室改后](evidence/rooms/01-bedroom-after.png) · [洗漱间改前](evidence/rooms/08-washroom-before.png) · [洗漱间改后](evidence/rooms/08-washroom-after.png) · [步行和材质](evidence/rooms/walk-and-materials.json) · [重建与试玩入口](rooms/README.md)

## 12 信报箱隔墙

以八个信箱框角恢复原图的 68° 镜头。在原墙厚内补了 0.401 米宽的石灰抹面墙垛和下部墙裙。首班场景分三个横向位置、四个标高量得 12/12 条射线先撞新墙。角色走完两跑上梯 6.917 米，再走回 6.975 米，去回各过四个点。固定图有 46,452 个像素的最大通道差超过 12。首测的其他树层加载报错及独立复测均保留。

[原机位改前](evidence/mail/12-mailboxes-before.png) · [原机位改后](evidence/mail/12-mailboxes-after.png) · [截线与实走](evidence/mail/walk-and-sections.json) · [相机控制点](registration/mail-12.json)
