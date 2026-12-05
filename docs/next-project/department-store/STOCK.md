# 山城百货 · 柜内货品与随机陈设

本页记录首版 80 组随机陈设。现行试玩已增加货架、落地筐和茶水备品，并由房主统一布置 92 组可变物件。[联机试玩与扩充后的货品](LAN.md)

启动后会抽取本局陈设。按 **1** 查看种子 1205，按 **2** 查看种子 1210，站在柜台前可原地切换比较。若新货物占了脚下的位置，会回到低街门内。**N** 从入口开始一局新的随机摆法。左下角显示当前种子，同一个种子可以复现相同的物件、位置和朝向。[启动本机漫游](../../../work/department_store/漫游山城百货.cmd)

![同一机位的两组日杂柜和收货间，左列为 1205，右列为 1210](stock-layouts.jpg)

## 收货区的墙为什么会闪

玩家标出的部位是一楼收货区靠板车的隔墙端面。旧模型用一整块抹灰墙外包薄绿砖，两者的端面恰好重合。用同一相机在约 58 厘米范围内横移，在连续 21 个取样机位追踪墙上相同的 207 个点，修前全部出现过绿砖和抹灰互换。两层同类隔墙改成下段整块绿砖、上段抹灰。两套新摆法复测时，21 个机位的全部采样点都显示绿砖。旧值班窗、挑廊两端和楼板的接缝也重新通过检查。[玩家原图](../../../work/department_store/qa/stock_reference/player.png) · [修前记录](../../../work/department_store/qa/stock_reference/wall_motion.json) · [摆法一复测](../../../work/department_store/qa/stock_a_final/wall_motion/wall_motion.json) · [摆法二复测](../../../work/department_store/qa/stock_b_final/wall_motion/wall_motion.json)

![横移到左侧、正中和右侧时的墙端，修前与修后](stock-wall.jpg)

## 货品和使用痕迹

八张玻璃柜的下层分成 24 组，共摆 246 件货品。香皂、火柴和桃酥采用不同的中文纸盒，铁罐有饼干和沱茶两种，搪瓷杯带把，蓝边叠盘的盘心印了红花。柜面另有 24 组蓝筐、脸盆和铁盒。印字纸盒共用项目既有的 Noto Sans CJK SC 字体，包装图案由脚本绘制。近景审看时还修正了圆罐标签的镜像方向和盖住盘心的蓝边网格。[概念图](SCENES.md) · [第一次柜内近照](../../../work/department_store/qa/stock_a01/views/15_inside_counter.jpg) · [修后近照](../../../work/department_store/qa/stock_a_final/views/15_inside_counter.jpg) · [字体许可](../../../work/assets_incoming/r20_noto/LICENSE.txt)

绿釉砖在墙脚压暗，靠近推车高度留有横向擦印和零星磕釉。柜沿仍用上一版的木纹，手常搭的上口露出浅木色，短划痕沿木条分布。磨痕写入贴图，随柜沿、墙面使用同一层几何。可编辑源已用 Blender 4.3.2 重开，34 张用到的图片全部打包。[材质脚本](../../../work/department_store/source/make_finishes.py) · [木料及扫描素材来源](../../../work/department_store/source/finishes/sources.json) · [Blender 场景](../../../work/department_store/source/store.blend)

## 两套摆法走查

地图为柜内、柜面、纸箱、板车、茶凳、桌上用具及挑廊陈设各自保留兼容货位。每局按种子抽位置和朝向，同一货位只分给一组。物件外观和碰撞随同一节点一起移动，换局时两组以上货位必须有位置变化。两套展示种子共有 80 组陈设，其中 74 组的位置不同。[摆法一物件及坐标](../../../work/department_store/qa/stock_a_final/walk/layout.json) · [摆法二物件及坐标](../../../work/department_store/qa/stock_b_final/walk/layout.json)

| 区域 | 两局同机位能看到的变化 |
| --- | --- |
| 一楼日杂柜 | 24 组柜内货品全部换格，24 组柜面货品有 22 组换位。近处柜面从饼干铁盒换成搪瓷盆，柜内从叠盘换成铁盒。[一](../../../work/department_store/qa/stock_a_final/views/15_inside_counter.jpg) · [二](../../../work/department_store/qa/stock_b_final/views/15_inside_counter.jpg) |
| 收货区 | 五组纸箱都换位。第一局板车停在隔墙旁，第二局移到秤台侧的空位。[一](../../../work/department_store/qa/stock_a_final/views/16_delivery_bays.jpg) · [二](../../../work/department_store/qa/stock_b_final/views/16_delivery_bays.jpg) |
| 二楼茶座 | 16 张凳中有 14 张换位，8 组桌上用具有 6 组换桌。临窗桌与中排桌之间可横穿。[一](../../../work/department_store/qa/stock_a_final/views/06_tea.jpg) · [二](../../../work/department_store/qa/stock_b_final/views/06_tea.jpg) |
| 二楼挑廊 | 第一局长凳后面是告示牌，第二局是盆栽，告示牌移到另一段隔墙边。[一](../../../work/department_store/qa/stock_a_final/views/17_gallery_wall.jpg) · [二](../../../work/department_store/qa/stock_b_final/views/17_gallery_wall.jpg) |

初测曾抽到一张凳子压进茶座柱脚。该桌向室内略移，额外凳位调整到桌子靠内一侧。初测还发现高筐会先于柜面挡住挑廊的观测射线。复查会辨认射线是否确实先碰到目标柜上的货物。[凳子与柱脚的首次碰撞](../../../work/department_store/qa/stock_trial_1206/walk.json) · [早期视线检查](../../../work/department_store/qa/stock_trial_1205/walk.json)

两套最终摆法分别用正常玩家控制器走完 35 个路线点，再反向走回；另外来回绕过柜端、穿过收货区，并横穿二楼茶座。实测两座楼梯都能上下，三处街侧外门仍将人挡在楼内。每套的 80 组物件都有实际支撑面，61 个跟随物件的碰撞盒与其他实体无相交。另对所有候选货位、两种朝向的碰撞盒组合做了静态检查，8 条预留通道未测到超过 4 毫米的侵入。漫游阶段的复测限于单个玩家。[摆法一实走](../../../work/department_store/qa/stock_a_final/keycheck/walk.json) · [摆法二实走](../../../work/department_store/qa/stock_b_final/keycheck/walk.json) · [全货位几何检查](../../../work/department_store/qa/stock_a_final/slot_clearance.json)

两套摆法都在茶座验证过凳子移位后的实时阴影。RTX 4070 Laptop，1280 × 720，Forward+，关闭垂直同步；营业厅机位分别预热 50 帧并采样 120 帧，GPU 第 95 百分位为 4.92 和 4.94 毫秒。[摆法一采样](../../../work/department_store/qa/stock_a_final/art/review.json) · [摆法二采样](../../../work/department_store/qa/stock_b_final/art/review.json)

在仓库根目录可用新目录名独立复核。

```powershell
& ./work/department_store/qa/verify.ps1 -Run shelf_review_a -LayoutSeed 1205 -Art
& ./work/department_store/qa/verify.ps1 -Run shelf_review_b -LayoutSeed 1210 -Art
python ./work/department_store/qa/check_slots.py ./work/department_store/qa/shelf_review_a/slot_clearance.json
```
