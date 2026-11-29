# 22 张玩家退回图

当前可复跑的制作提交为 `07aaf97b804fc32e76026c3283db31e403ed059e`。修车店、30／34 西片、三个巡视网格和两套历史线路的最终实测已保存。原 200 米远景指针故障和 16 GiB 并行退出保留首轮原始记录；正式结果取各项成功复跑的检查或原规约真实失败。[当前结果](evidence/final/build-07aaf97b/README.md) · [三格实走和原机位](evidence/grid-return/README.md)

Windows 25 格原包所用游戏为 e9738a78，61,339,888 字节，SHA-256 `6092c6141564a794e07c58e3c72e215b7bb0fc623fa443e450245825a27780ed`。清单 66 项、50 张原生帧及 25 组脚下支承已核验。最终游戏仍为 07aaf97b。云端复测使用原 ENU 数值、1280 × 720 和 68° 垂直视场；11 格向北或向南均下俯 2.0045°。[全部原帧与同眼复核](evidence/grid-return/windows-e9738a78/README.md) · [实机计时](evidence/grid-return/windows-e9738a78/hardware.md)

本轮重现玩家在 Windows 运行 6c81955e 的 22 张原帧。按编号继续，一批交付一批源、运行增量、原生同眼与真实输入记录。当前以本目录、[逐图台账](feedback.tsv)和[原始 PNG](evidence/windows)为准。游戏区仍为 500×500 米。

01 的桌面解由橱门两面板八角约束，镜头的 ENU、目标点和 68° 垂直视场已入库。左上角任务距离只比较角色到面馆的水平距离。02 为 42 号中学公共门口。22 为 43 号南侧廊店。18、19 对应解放西路制作源 waterfront_underpass 的 02 号绿色墩和既有局部桥板。08 需用水槽与洗衣机、窗和树在房间内的三角形共同确定。三维库存项目是定位线索，实际露出的面由同眼核验。[01 镜头](registration/bedroom-01.json) · [实际场景盘点](evidence/registration/intake.json)

首张清单在新恢复的检出重验 22 个原文件。25 格共 2,500 个采样点的原始数据随公开提交保留。前次未提交的 grid-cache-test-v1、临时 Blender 源和运行输出没有出现在重启后的磁盘，后续以重新生成并复跑的数据验收。01／08 优先，其他 20 项及 100 米分块独立登记。


## 01 卧室与 08 洗漱间

在 Godot 4.6.3、Xvfb、Mesa llvmpipe 的正常首班场景重拍了 42 号卧室和 45 号洗漱间。每组前后图均为 960×540，视图矩阵与投影矩阵逐项相同。01 与 08 分别有 35,214 与 42,899 个像素的最大通道差超过 12。重开 Blender 4.3.2 确认五床、45 本书及贴图引用。沿实际门洞走到两处窗前并原路返回，运行记录保留每段输入、脚点和材质绑定。第一轮过道中线正撞两根原承重柱，原输出随复测入库。

[卧室改前](evidence/rooms/01-bedroom-before.png) · [卧室改后](evidence/rooms/01-bedroom-after.png) · [洗漱间改前](evidence/rooms/08-washroom-before.png) · [洗漱间改后](evidence/rooms/08-washroom-after.png) · [步行和材质](evidence/rooms/walk-and-materials.json) · [重建与试玩入口](rooms/README.md)

## 12 信报箱隔墙

以八个信箱框角恢复原图的 68° 镜头。在原墙厚内补了 0.401 米宽的石灰抹面墙垛和下部墙裙。首班场景分三个横向位置、四个标高量得 12/12 条射线先撞新墙。角色走完两跑上梯 6.917 米，再走回 6.975 米，去回各过四个点。固定图有 46,452 个像素的最大通道差超过 12。首测的其他树层加载报错及独立复测均保留。

[原机位改前](evidence/mail/12-mailboxes-before.png) · [原机位改后](evidence/mail/12-mailboxes-after.png) · [截线与实走](evidence/mail/walk-and-sections.json) · [相机控制点](registration/mail-12.json)

## 02 杏林中学门口与 22 凉亭子南廊店

在实装的两块地形上分别修整 2,776 及 1,569 个顶点，把街侧铺面接到两处各三级的门前踏步。43 号首测被上方旧侧挡卡住；逐面检查后局部开至 2.445 米，22 个后梯踏面及原楼体 4,077 个水平顶面保留。实走从门前上阶，再从同一点下阶，另走后梯两跑往返，共 9/9 项。三个往返的去回路程依次为 2.862/2.843 米、1.542/1.523 米、17.704/17.579 米。照片在 960×540 同矩阵同日照下重拍，首轮取像时另一个树层导入的报错留在原日志；分层发布设置的物理复测正常退出。

[校门改前](evidence/public/02-school-approach-before.png) · [校门改后](evidence/public/02-school-approach-after.png) · [南廊店改前](evidence/public/22-south-shop-before.png) · [南廊店改后](evidence/public/22-south-shop-after.png) · [路线和断面](evidence/public/walk-and-sections.json) · [首次卡点](evidence/public/first-clearance-failure.json)

## 18 和 19 的跨路桥面

沿开放道线 1256859184 把绿色墩上的原有单段接成约 212 米连续上层车面。旧背景城有两处合成楼壳压住车道，第一版清壳后还露出独立的屋顶梯间；按所属楼栋裁除后重回原眼。两向骑行各过 27 个路点，实长 213.245 和 213.256 米。下层另跑桥下骑行和茶摊交付。原始失败画面、实体归属、去回状态和同眼返图均随本批保留。

[上层骑行](evidence/underpass/upper-rides.json) · [桥下骑行](evidence/underpass/underpass-ride.json) · [茶摊交付](evidence/underpass/tea-handoff.json) · [18 原眼](evidence/underpass/18-green-span-after.png) · [19 原眼](evidence/underpass/19-under-span-after.png) · [改图前后统计](evidence/underpass/native-comparison.json)

## 13 金马校舍二层窗

二层外廊的玩家原眼复原后，沿屋架还查出四组穿窗树冠。保留两株实装树根，按校舍外包体留出 0.22 米；十个树网格最终余交为零。三组固定机位保留同投影和同视图。原取件交接按 E 完成，走到收件点 83.525 米，再沿楼内路线走到上层教室 53.841 米。

[玩家原眼改前](evidence/library/13-player-gallery-before.png) · [改后](evidence/library/13-player-gallery-after.png) · [修枝测量](evidence/library/canopy-clearance.json) · [取件和交付](evidence/library/delivery_take.json)

## 20 国浩通廊与 21 中兴街铺

国浩两侧裙房加入 0.26 米窗洞进深和连廊底部节点。中兴四铺逐个落槛，局部开掉原先遮住中间两铺的旧竖面。四铺的 12 条取景射线现在首撞玻璃或把手。实装材质逐面核到颜色、法线、粗糙度和 UV。街到廊店去回 25.867/25.907 米；国浩两塔间 47.787/47.827 米，上街 43.512/43.496 米。下街旧线两向仍撞 25 号石门翼，与禁用本次图层的同输入停点相距不足 1 毫米。

[20 原眼](evidence/arcades/20-guoco-passage-after.png) · [21 原眼](evidence/arcades/21-arcade-doors-after.png) · [门口首撞](evidence/arcades/first-visible-doors.json) · [运行材质](evidence/arcades/live-glass-materials.json) · [国浩原线](evidence/arcades/guoco-original.json) · [国浩复测](evidence/arcades/guoco-candidate.json)

## 10 原城北界的住宅端墙

原 200 米城的北边界在 N=100 处把住栋 809889604 拦腰截断，留下实装的两块平三角。用同一项目控制点投影开放房屋轮廓，补回缺失的 447.629 平方米，与邻屋 809889603 的实际平面交叠为零。六层窗洞、窗台与框采用试作排布，未证实的私宅内部沿用原作。五处屋顶实撞检查通过；角色沿建筑外脚去回走了 28.753/28.822 米。

[原眼改前](evidence/core_wing/10-core-end-wall-before.png) · [改后](evidence/core_wing/10-core-end-wall-after.png) · [地图来源和面积](core_crossing/footprint.json) · [屋面与步行](evidence/core_wing/mapped-604-walk.json)

## 05 山城巷临街两窗

原先两块石铺地形填到了窗格内；第一版降低原顶点时出现锯齿形侧坡。按两窗长度重新裁出窄的采光院，铺低位石板、做闭合侧挡和压顶。首测图随档保留。原眼同矩阵复拍有 46,246 个像素的最大通道差超过 12。玩家沿两窗去回走了 6.643/6.569 米，12 个运行断面逐点量了真窗台到步面的净高。

[改前](evidence/mapped_window/05-mapped-window-before.png) · [改后](evidence/mapped_window/05-mapped-window-after.png) · [窗前实走](evidence/mapped_window/window-verge.json) · [逐窗断面](evidence/mapped_window/built-sections.json) · [原街门洞](evidence/mapped_window/doors.json)

## 03 红展栏、06 蓝篷巷与 07 后梯

给 41 号原展墙接了石铺平台、背坡和端部压顶。墙后 23 个断面均有实物承托。末端一条射线恰在裁边上，精确边线结果和向内 3 厘米复测一并保留。两楼间石铺巷接回凉亭子低位路线；46 号后门继续使用原先的 33 级踏步，双手栏净距 2.198 米。三个去回依次是 13.753/13.722、13.188/13.235、13.642/13.746 米。

[红展栏原眼](evidence/north_yards/03-retaining-display-after.png) · [蓝篷巷原眼](evidence/north_yards/06-blue-awning-lane-after.png) · [后梯原眼](evidence/north_yards/07-rear-stair-after.png) · [实走及逐点截面](evidence/north_yards/north-yard-walks.json)

## 09 住宅悬空与 15 窗外草坡

09 的 262 个边界点量得楼板最高离地 5.593 米。沿旧楼南立面的 11 条眼高射线全部命中新石基。15 的三排重复住宅窗分别做了原生配准，草线和外机共同确定玩家所见的那一层。按可见窗台高程 31.347 米疏开窗前，最大地形调整 1.252 米。窗边覆盖 137 个断面。原相机前后各拍一帧，物理输入实走四段，七项通过。[09 对照](evidence/terrain/09-undercroft-after.png) · [15 对照](evidence/terrain/15-elevation-2-after.png) · [去回和截线](evidence/terrain/house-footings.json) · [误配留档](evidence/terrain/first-floor-registration)

## 17 铁路北桥台

玩家图与原生实拍有 222 个三维／图像对应点。两股铁路的明暗线交接控制保留在独立源中。11 条截线首撞新承托，原铁路双墩仍在，玩家沿桥脚公共侧步行 17.637 米后折返 17.482 米。原生画面退出时 Mesa 报两项释放纹理提示，前后图与矩阵均已写出。[登记眼改前](evidence/rail/17-rail-abutment-before.png) · [改后](evidence/rail/17-rail-abutment-after.png) · [实走](evidence/rail/rail-portal-walk.json) · [公路平面核对](evidence/rail/public-road-clearance.json)

## 04 校门方向的公共步道

旧石墙侧面和原地形经 Windows 图与父版的 56 个对应点锁住。补成石铺步道和回接坡端后，首次走到 42 号仍撞窗台。按四个身体高度读取实际突出尺寸，局部向既有路肩渐宽 1.335 米。最窄 1.55 米，19 处承托逐点命中，实走去程 30.247 米、返程 29.992 米并回到原脚点。[原机位前后](evidence/footway/native-comparison.json) · [改后画面](evidence/footway/04-registered-footway-after.png) · [两次旧障碍](evidence/footway/first-attempt) · [实际轨迹](evidence/footway/footway-trip.json)

11 号落水管旁的公共通道、三处树池及开放轮廓长屋已从原眼回拍。22 个承托断面有效，玩家从瓦顶住宅步行到马蹄街 28.902 米，原路返回 28.862 米。保存首次端线未命中与补测。[两次去回及同眼](evidence/mati_slope) · [长屋轮廓与证据边界](school_slope/README.md)

16 号西匝道按地图接回既有雷家坡东洞门。原眼拍到西口外部包面，另存同层两端车手视角。实车去回 304.401 / 304.542 米，每向 52 点，离地帧 0/0。面层整改前三次失效的实际撞体保留。[同眼、两端车手视角、轮迹与故障](evidence/bore) · [源与平面归属](ramp_portal/README.md)

17 号北铁路台的接坡避开山城第三步道、山城巷及其支路。三段中心和双侧共 348 根碰撞柱逐层与父版一致，现场角色六向行走，原铁路两侧承托及桥脚登降另测。原裸端、草披陡切面和最终露石面按同眼留档。[三路实走与同眼](evidence/rail/protected-paths)

14 号西片窗前的园路按实测地表补齐两条原石带之间的路床。实机匹配 843 点，153 根候选断面均有新表面。园侧两段去回分别为 12.878 / 12.809 米和 8.288 / 8.244 米。第一次色图在眼前偏黄，经原位复拍调至邻接铺面的矿物灰色。保留原带、首版和最后两种材料的原图。[原生同眼和实走](evidence/garden) · [原石纹及改色来源](west_path/stone-source.json)


## 修车铺、43 号店廊和 100 米分块

修车台的固定原眼、柱间桌腿净距、打气和回街均已归档。43 号店廊的上层主墙随原住宅斜向接进，后梯的 22 个原踏面保留。第一次转角支柱在同址 329° 眼遮字，失败图与把支点移到平台另一侧后的原生图并列。正常分块采用相机六个视锥面和 25 个实际包围盒。玩家图 07 对应 46 号住宅，前后梯分别穿槛检查。实测游戏提交为 `0e0855d7de294ae7398bf2f75eb646839672596d`，后续提交补登记证据。[试玩入口](PLAY.md) · [实跑数值和窗口](evidence/final/README.md)
