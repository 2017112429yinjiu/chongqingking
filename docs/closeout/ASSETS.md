# 《重庆外卖王》资产目录

**从山城百货的第一排货架开始找。** 周转筐在扫描模型库，矮凳在菜摊导出层，保温箱有单独的 Blender 源。它们能组成第一轮真假物件。两层楼的尺度和视线可参考一单元与蓝砖楼，商场本身需要按搜藏路线重新建模。[新项目玩法规格](../next-project/SPEC.md)

## 整理了多少

盘点以 2026 年 12 月 5 日本机的 `work/` 和 `outputs/` 为范围。逐文件读取 **25,969 个文件，73,689,670,747 字节（68.63 GiB）**。其中 20,089 个路径由 Git 跟踪，5,880 个只在本机；一个原件的历史副本、导出、导入设置和截图分别计数。扫描范围含 105 个 `.blend`、175 个 `.glb`。Godot 主工程 `assets/` 内的 50 个 GLB 另有对象目录，列出 4,409 个带网格的节点实例，以及各文件的材质与动画名。历史层、编辑器代理和当前层都包含在这 50 个文件中。

按 SHA-256 合并统计，有 **17,810 种不同的文件内容**。Git LFS 的 10,728 个路径逐项与提交记录的大小、指纹一致；本机历史档案的 5,877 项逐项与既有清单一致。余下 3 个本机文件是封存前已有的 25b 工程 ZIP、散列文件和校验说明。此次也核对了 ZIP 整包指纹。[历史档案清单](../version-control/local-archives.json) · [25b 包的原校验记录](../../outputs/工程打包/重庆外卖王_R24_25b_ce1841b_20261125_完整工程_校验.json)

| 想找什么 | 打开哪里 | 能查到什么 |
| --- | --- | --- |
| 任意文件、同名版本或内容相同的副本 | [逐文件清单](catalog/files.jsonl) | 每行一项，相对路径、字节数、Git 跟踪状态、本次读取的 SHA-256。按相同散列可找相同字节的副本，原件各留原位 |
| 某个筐、楼梯、柜面藏在哪个 GLB | [主工程 GLB 对象目录](catalog/runtime-glb.jsonl) | 每行一个 GLB。每个 `mesh_nodes` 条目依次给出节点序号、节点名、网格序号、网格名。GLB 内的合并网格可能包含多个道具 |
| 谁制作的、哪里拿到的、以前改了什么 | [全工程许可与来源说明](../../work/project/chongqing_godot_v05/docs/ASSET_LICENSES.md) · [原始进件](../../work/assets_incoming) | 先查具体对象对应的 `PROVENANCE`、`asset_record` 或 `assets.json`，再取贴图、字体与所需署名。下表给出了候选物件的近路 |
| 旧游戏的最后状态 | [25b 整城源](../../work/scene_r24/district_patrol/city_and_patrol.blend) · [Godot 工程](../../work/project/chongqing_godot_v05/project.godot) · [街区验收历史](../../work/project/chongqing_godot_v05/docs/DISTRICT_PATROL_R24.md) | Blender 4.3.2、Godot 4.6.3，正式入口 `first_shift.tscn`。历史数据和本机存放边界见[版本控制说明](../VERSION_CONTROL.md) |

### 百货首轮取用单

“优先试”表示已找到源文件或库键、相关导出及来源记录。工作量按相对大小估计；取出、导入新项目、多人同步及视觉验收都是后续原型工作。

| 资产，建议用途 | 制作源和可定位的运行件 | 借用条件与第一件要做的事 |
| --- | --- | --- |
| **周转筐**，优先试，低 | [扫描模型库](../../work/project/chongqing_blender_v05/scanned_assets/prepared_assets.blend)中取 `plastic_crate_01`，配套[纹理](../../work/project/chongqing_blender_v05/scanned_assets/textures)和[逐项作者、来源](../../work/project/chongqing_blender_v05/scanned_assets/source_credits.json) | 项目登记为 Poly Haven CC0。保留扫描质感，另给一面做可画区域和同尺寸的查验碰撞。真品、玩家用同一份筐 |
| **菜摊矮凳、篮筐和板车**，矮凳优先试，低至中 | [制作脚本](../../work/scene_r24/street_photo_study/author_workday.py) · [板车制作](../../work/scene_r24/street_photo_study/household_and_cart.py) · [运行件](../../work/project/chongqing_godot_v05/assets/street_use_r24/workday.glb)。可按 `Workday12_StallSeat`、`Workday12_SortingBasket`、`Workday12_ProduceHandcart` 找到 | 一个 GLB 内有多组物件。切出矮凳后把原点移到凳脚中心，在侧光下检查四脚着地；板车先当收货间的真陈设。木纹改制和实拍来源各看[街面台账](../../work/scene_r24/street_photo_study/asset_record.json) |
| **方保温箱**，优先试，低 | [独立箱体源](../../work/scene_r24/day_one/demonstration/insulated_box.blend) · [箱体 GLB](../../work/project/chongqing_godot_v05/assets/vehicles/first_shift_box.glb) · [制作和依赖](../../work/scene_r24/day_one/demonstration/asset_sources.json) | 项目制作的箱盖、内壁和提手可作近看轮廓。首轮把盖子合好，从箱体源独立取件，卸掉与车和手部表演的挂接 |
| **柜台、工作灯**，样间道具，低至中 | [服务柜独立源](../../work/characters/serving_counter_r18/serving_counter.blend) · [运行件](../../work/project/chongqing_godot_v05/assets/characters/serving_counter_r18.glb)，柜面节点 `CQ_Worktop` · [来源](../../work/characters/serving_counter_r18/PROVENANCE.json) | 原创几何、已有 CC0 木纹、OFL 字体。原记录台面高 0.795 米，可据此试站姿视线。旧柜偏窄，商场柜组需按新过道尺寸排布 |
| **茶架、备餐台与搪瓷器**，二楼茶座，按件拆，中 | [窗前陈设制作记录](../../work/scene_r24/window_life/asset_record.json) · [陈设运行件](../../work/project/chongqing_godot_v05/assets/rooms_r24/rooms.glb)中有 `Room15_TeaShelf`、`Room15_TeaService` · [搪瓷油碗与勺](../../work/project/chongqing_godot_v05/assets/counter_r21/chilli_station.glb) | 先取能辨认用途的一组。杯碗留作背景，避免很小的物件成为只靠像素找人的伪装 |
| **灶台、后场和旧墙饰面**，参考室内陈设，中至高 | [面馆制作脚本](../../work/scene_r24/district_connections/author.py) · [运行件](../../work/project/chongqing_godot_v05/assets/connections_r24/connections.glb)，含 `D18_NoodleKitchen` · [室内砖、水磨石和生姜扫描原件](../../work/assets_incoming/r24_noodle) | 组合模型混有房壳和旧街区网格。按柜位取局部，检查新的 UV、接触面及贴图来源；把旧厨房的出餐动线留作空间参考 |
| **门洞、梯段、后廊和楼牌**，供尺度与观察路线参考，高 | [单元楼记录](../../work/scene_r24/indoor_delivery/assets.json) · [单元层](../../work/project/chongqing_godot_v05/assets/indoor_delivery/unit.glb)，节点 `COL_Unit22_Stairhall` · [连廊层](../../work/project/chongqing_godot_v05/assets/vertical_run/vertical.glb)，节点 `COL_Blue24_Crossing` · [连廊材质记录](../../work/scene_r24/vertical_run/assets.json) | 这些层含旧楼开口、替换面和相邻遮挡。商场重建独立墙壳，照旧例量净高与两侧视线。新版整城源及父层见[25b 来源](../../work/scene_r24/district_patrol/assets.json) |
| **砖、旧木、水磨石、楼层字**，首个样间，低至中 | [材质来源总账](../../work/project/chongqing_godot_v05/docs/MATERIAL_PROVENANCE.json) · [水磨石原件记录](../../work/assets_incoming/r24_noodle/old_mosaic_floor/PROVENANCE.json) · [已有字体子集](../../work/project/chongqing_godot_v05/assets/fonts/first_shift_sources.json) · [OFL 正文](../../work/project/chongqing_godot_v05/assets/fonts/R20_OFL.txt) | 逐材质取颜色、法线和粗糙度及对应记录。墙砖定实际边长；柜号换为虚构编号。旧字库按字裁剪，新文案先查缺字，重裁时沿用来源与命名记录 |

### 其余资产去向

| 资产族 | 原位入口 | 在下一项目中的去向 |
| --- | --- | --- |
| 人物、骨架、表情、动作 | [角色制作源](../../work/characters) · [运行模型及逐角色来源](../../work/project/chongqing_godot_v05/assets/characters) · [100STYLE 署名](../../work/project/chongqing_godot_v05/assets/characters/100STYLE_CC_BY_4.0_NOTICE.txt) | 人形搜方若需要再取。项目分别记录了 MPFB/MakeHuman 资产、Microsoft Rocketbox 的 MIT 声明及 100STYLE 的 CC BY 4.0 署名和改编信息，按所取模型和动作追溯 |
| 车、树木、绿植、天空、城市背景 | [车辆](../../work/project/chongqing_godot_v05/assets/vehicles) · [家具和绿植扫描库键](../../work/project/chongqing_blender_v05/scanned_assets/manifest.json) · [天空](../../work/project/chongqing_godot_v05/assets/sky) · [街区各层](../../work/project/chongqing_godot_v05/assets) | 植物可选作入口真陈设，车辆与交通先归档。换图时逐项带走材质与贴图，室内首测优先用能参与判断的道具 |
| 声音、着色器、光照与导入配置 | [冲洗声](../../work/project/chongqing_godot_v05/assets/lane_r20/rinse.wav) · [制作记录](../../work/project/chongqing_godot_v05/assets/lane_r20/PROVENANCE.json) · [着色器](../../work/project/chongqing_godot_v05/shaders) | 主工程资产内有一份 WAV。澡堂可研究水声，百货的脚步、凳脚、门铃需单独试音。依赖街区坐标的着色器先在一块板上试 |
| 控制、交互、订单、存档与 QA | [交互目标接口](../../work/project/chongqing_godot_v05/scripts/interaction_target.gd) · [脚本](../../work/project/chongqing_godot_v05/scripts) · [旧验证目录](../../work/project/chongqing_godot_v05/verification_r24) | 借用可操作距离、可见面、正常输入走查的方法。配送状态机留在旧项目；查验所有权、房主计时、绘画同步需另做 |
| 用户提供的两份 MAX、提取轮廓和城市底图 | [两份 MAX 的作者与权利记录](../../work/scene_r24/city_frame_11864101/sources.json) · [城市配准报告](../../work/project/chongqing_godot_v05/docs/CITY_FRAME_R24_REVIEW.md) · [OSM 派生数据](../../work/project/chongqing_godot_v05/source_data) | 两份 MAX 的作者、游戏商用和署名条件均登记为未确认；原包及派生远景留作本地研究。OSM 单列，原工程保留贡献者署名和 ODbL 派生数据。本提案采用虚构楼宇平面 |
| 参考照片、玩家原图、失败样例、实机录像 | [八张实拍及各自来源](../../work/scene_r24/street_photo_study/reference/实拍来源.md) · [巡检玩家图](../../work/scene_r24/district_patrol/player) · [手部反馈](../../work/scene_r24/day_one/demonstration/player) · [终版实测](../../work/project/chongqing_godot_v05/verification_r24/district_patrol/final25b) | 供比对和定位。实拍逐张登记作者与许可，玩家反馈保留历史上下文。制作贴图从已登记的游戏素材取 |
| 原始交付包、老版本、恢复点、内部对照 | [R15 恢复清单](../../outputs/R15原始资产/RECOVERY_MANIFEST.json) · [检查点](../../work/checkpoints) · [25b 既有完整工程包目录](../../outputs/工程打包) · [本机历史档案散列](../version-control/local-archives.json) | 25b 在 11 月 25 日已留一份工程 ZIP 及校验说明。R15 的三份工程包已在本机，最终引擎照片 ZIP 在恢复记录中仍为未下载。找旧版本先查对应时点的原始索引 |

## 全量目录的读法

| 盘点位置 | 文件数 | 内容 |
| --- | ---: | --- |
| `work/project/` | 11,068 | Blender、Godot、运行源、导入配置、各代实机证据 |
| `work/r16_scene/`、`r17_scene/`、`scene_r19/` 至 `scene_r24/` | 7,661 | 可编辑制作层、整城历史快照、试做、退回件、玩家截图及原位检查 |
| `work/assets_incoming/` | 3,394 | 外部原件、上游工具源码、素材包、原始授权与作者记录 |
| `work/characters/` | 144 | 角色、载具、柜台等独立制作源和试验 |
| `work/checkpoints/`、`work/gpu_trial_r22/` | 3,070 | 恢复点及独立试验工程 |
| `work/audit/` | 387 | 历史测量、脚本、原始检查记录 |
| `work/` 顶层文件、`experiments/`、`reference_r20/` 等其余位置 | 214 | 工具脚本、专项研究与参考 |
| `outputs/` | 31 | 原始包、校验文件、阶段图与已有制作规划 |

**在 PowerShell 查一件东西。** 以下在仓库根目录运行，列出所有含 `StallSeat` 的运行模型与节点名。也可直接在逐文件清单搜索文件名或 SHA-256。

```powershell
Get-Content -Encoding utf8 docs/closeout/catalog/runtime-glb.jsonl | ForEach-Object {
    $model = ConvertFrom-Json -InputObject $_
    foreach ($node in $model.mesh_nodes) {
        if ($node[1] -like '*StallSeat*') {
            [pscustomobject]@{ Model = $model.path; Node = $node[1]; Index = $node[0] }
        }
    }
}
```

**快照范围。** 文件清单覆盖两个数据根目录下的现存普通文件，包括仅本地的压缩包、检查点、重复试玩工程及 Blender 自动备份。工具安装 `work/tools/`、Git 内部目录、Godot 导入缓存及 Python 缓存跳过。压缩包以原包计一项；现有包内清单仍随档案保存。对象目录只读取主工程 GLB 的场景元数据，本次未把全部 Blender 场景开机重审或做跨工程导入。仓库根说明与 `docs/` 的历史索引单独保存在 Git 中。

完整本机可用 Python 3.11+ 运行 [盘点脚本](catalog_assets.py)，参数为一个新输出目录，例如 `python docs/closeout/catalog_assets.py ../cq-inventory-check`。脚本从安装位置定位仓库、逐文件重新计算散列，并拒绝覆盖已有清单。新克隆只会盘到该机器实际具备的文件，部分 Blender 外链还需要重新定位。[Git、LFS 与外部库](../VERSION_CONTROL.md)
