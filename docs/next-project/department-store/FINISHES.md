# 山城百货 · 第一版材质与光影

本页保留第一版材质、固定陈设和测量记录。当前漫游可以切换两套陈设，收货区隔墙闪烁也已修复。[柜内近照、墙端对照与两套走查](STOCK.md)

从低街门内出发，沿日杂柜台上主梯，到二楼挑廊回望营业厅。穿过茶座和开水间，从后勤梯回到收货区。WASD 移动，鼠标环顾，Shift 快走。两条街都只供室内观景。[启动本机漫游](../../../work/department_store/漫游山城百货.cmd) · [两层概念图](SCENES.md)

![营业厅、茶座、主梯和开水间的 Godot 实机画面](finish-01.jpg)

## 白模复走与修缝

上材质前，用正常玩家控制器在两层各走一圈并反向返回。补查了挑廊扶手端头、上下梯口、折返平台、挑空周围的楼板和屋面。西端扶手接到墙，东端新增一根从窗台到过梁的钢立梃，让扶手有固定落点。值班窗下墙和观察窗仍与外墙闭合，中间 0.90 米门洞可走通。[原始测量](../../../work/department_store/qa/finish_walk_before/extended/wall_joints.json) · [修后白模测量](../../../work/department_store/qa/finish_walk_sealed/walk/wall_joints.json) · [贴图版复测](../../../work/department_store/qa/finishes_final/walk/wall_joints.json)

| 测点 | 修前净缝 | 修后净缝 | 同机位近看 |
| --- | ---: | ---: | --- |
| 挑廊西端扶手与墙柱 | 15 毫米 | 0 毫米 | [修前](../../../work/department_store/qa/finish_walk_before/views/13_west_gallery_end.jpg) · [修后](../../../work/department_store/qa/finishes_final/views/13_west_gallery_end.jpg) |
| 挑廊东端扶手与窗面 | 149 毫米 | 0 毫米 | [修前](../../../work/department_store/qa/finish_walk_before/views/14_east_gallery_end.jpg) · [修后](../../../work/department_store/qa/finishes_final/views/14_east_gallery_end.jpg) |
| 值班窗接外墙，离地 0.50 米和 1.63 米 | 均为 0 毫米 | 均为 0 毫米 | [门厅侧](../../../work/department_store/qa/finishes_final/views/11_duty_joint_hall.jpg) · [值班室内侧](../../../work/department_store/qa/finishes_final/views/12_duty_joint_inside.jpg) |

贴图版走完正向、反向各 35 个路线点。两座楼梯都能上下，三扇街侧外门、三处抽查外窗、挑廊栏杆均能挡住玩家，四面外墙六个高度的 2,088 条碰撞射线全部命中。另从可见模型的三角面和玩家碰撞分别检查窗台、窗头、楼板边和梯口。本轮保留了八个概念图位、两张外观、四张接缝近景，以及从玩家眼睛直接拍下的七个停步点。[实走记录](../../../work/department_store/qa/finishes_final/walk_views/walk.json) · [沿途照片](../../../work/department_store/qa/finishes_final/walk_views) · [十四个固定机位](../../../work/department_store/qa/finishes_final/views)

## 按概念图做的第一遍

一楼以灰米色水磨石、绿色釉面方砖和深木玻璃柜为主。搪瓷盆的蓝边、饼干铁盒的印字和玻璃后面的蓝筐，可以从窗侧斜看，也可以从挑廊俯看。二楼茶桌用同一套木料，桌面摆暖水瓶、竹篮和茶杯。开水间用浅色方砖、水嘴、洗槽和金属沥水架；后勤区的混凝土和冷色灯管与茶座分开。墙砖按每块约 15 厘米铺设。[白模日杂厅](../../../work/department_store/qa/finish_walk_sealed/views/02_goods.jpg) · [同机位贴图版](../../../work/department_store/qa/finishes_final/views/02_goods.jpg) · [挑廊俯看](../../../work/department_store/qa/finishes_final/views/08_gallery.jpg)

室内用窗侧斜光、漫射补光和吊装灯管组织明暗，窗框、扶手和柜脚实时投影。首轮试用反射探针时，营业厅部分柜台、柱身和挑廊在探针边缘发黑，后来移除探针，用屏幕空间反射表现玻璃和抛光地面。另一次外观试摆中，有 8 个外侧土坡三角面穿进建筑占地；裁去脚下的坡面后，室内测得 0 个。外观保留坡街高差和山坡远景。[柜列发黑的试照](../../../work/department_store/qa/finishes_trial/views/02_goods.jpg) · [土坡试验](../../../work/department_store/qa/finishes_review/wall_joints.json) · [低街外观](../../../work/department_store/qa/finishes_final/views/09_low_exterior.jpg) · [高街外观](../../../work/department_store/qa/finishes_final/views/10_high_exterior.jpg)

## 移物和帧时

在测试场景里把茶座一张矮凳沿两个水平轴分别移动 0.90 米、1.40 米，保持机位和灯光相同。分别截取原位、移位、仅投影以及空地参考画面。按横纵每两像素采一点，旧影区有 1,858 个采样点在凳子移走后恢复到空地亮度，新影区有 6,437 个采样点随凳子移入而变暗。正常漫游仍用固定陈设，按种子逐局摆货属于下一阶段。[原位](../../../work/department_store/qa/finishes_final/art/stool_A.png) · [移位](../../../work/department_store/qa/finishes_final/art/stool_B.png) · [阴影和帧时原始记录](../../../work/department_store/qa/finishes_final/art/review.json)

本机 RTX 4070 Laptop，Godot 4.6.3 Forward+，1280 × 720，关闭垂直同步。每个固定机位预热 50 帧，再采样 120 帧。数值是单机静态视角的 GPU 绘制耗时。[采样脚本](../../../work/department_store/qa/finish_review.gd)

| 机位 | GPU 中位 | GPU 第 95 百分位 |
| --- | ---: | ---: |
| 一楼日杂厅 | 2.53 毫秒 | 2.91 毫秒 |
| 二楼茶座 | 1.92 毫秒 | 2.41 毫秒 |
| 二楼挑廊 | 2.01 毫秒 | 2.60 毫秒 |

## 可编辑源与素材

Blender 4.3.2 已重开本次源文件，111 个网格、23 种材质、27 张已打包图片。导出的 GLB 内嵌 27 张图片，11 种材质带底色贴图，9 种带法线贴图。以米为单位的贴图坐标、柜沿倒角和铁盒环绕标签可在源文件查看。灯具位置由建模脚本导出，Godot 按同一份清单布光。[Blender 源](../../../work/department_store/source/store.blend) · [建模脚本](../../../work/department_store/source/build_store.py) · [正式 Godot 工程](../../../work/department_store/game/project.godot)

六套 Poly Haven 扫描素材取自旧工程已登记的本地原件，逐文件保留原作者、CC0 许可、路径和 SHA-256。木料、水磨石、抹灰、混凝土、街面和土坡调整了底色、粗糙度和铺贴尺度。釉面方砖、竹编和两款虚构货签由脚本制作，货签及招牌用 Noto Sans CJK SC Bold。[原件与作者清单](../../../work/department_store/source/finishes/sources.json) · [贴图制作脚本](../../../work/department_store/source/make_finishes.py) · [字体与 OFL 许可](../../../work/assets_incoming/r20_noto/LICENSE.txt)

窗外远景是本次用 OpenAI ImageGen 生成的虚构山坡全景。游戏用天空材质把它放在楼房与街道远处，街边近景仍由建筑模型承接。原图 SHA-256 为 `dfef61d9f2eebed0237fab9b7e73840613b50c2c9ff5fb3c9c79319d1bf2c947`。[远景原图](../../../work/department_store/game/sky/hillside.png) · [天空材质](../../../work/department_store/game/sky/hillside.gdshader)

<details>
<summary>窗外远景生成提示词</summary>

Use case: photorealistic environment plate. Create a wide 2:1 seamless equirectangular 360 degree panorama for a distant sky environment in a 3D game. Fictional 1990s Chongqing residential hillside, as seen from across a small valley. Overcast pale grey sky, distant rolling green ridges in humid afternoon haze. The rooflines of tightly spaced five to eight storey cream, subdued ochre and grey apartment blocks, scattered bamboo foliage and trees climbing the opposite hills. At the image's horizontal centre line put the mid-rise residential hillside, a few small towers above it. Lower half is layered treetops and distant buildings on a descending slope, upper half mostly softly clouded bright sky. Atmospheric, reserved contrast, credible archival architectural photography, natural green grey palette. Buildings are all small distant silhouettes and never close to the camera. Left and right edges should join in foliage. No foreground objects, no interior or shop, window frames, lettering, billboards, watermark, people or graphic labels.

</details>

从仓库根目录执行下列命令可在新目录重跑接缝、双向实走、机位截图、移凳和 GPU 采样。

```powershell
& ./work/department_store/qa/verify.ps1 -Run review_finishes_02 -Art
```
