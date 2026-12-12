# 山城百货 · 联机躲猫猫

## 试玩 29

在「单人练习」或同版本的局域网房间可体验本次更新。公网开房需要客户端和专服都使用 29。[Windows 客户端](../../../outputs/山城百货-联机试玩-29.zip) · [Windows 专服](../../../outputs/山城百货-云端专服-29-windows-x64.zip)

伪装师用 F 缩小后，在三楼箱包部打包桌上按一次 P 就能定身、取色和画身体。P 收笔后保留原藏点，E 可起身。吹口哨可以连按，每名躲藏者从上次得到口哨分起，满 5 秒再吹可再得 5 分。[画板按键回归](../../../work/department_store/qa/review29_ui/controls.json) · [计分边界与结算](../../../work/department_store/qa/review29_whistle/rules.json)

三个独立 Windows 游戏进程完成一轮。远端伪装师按 P 后落笔，三端均收到同一部位的涂装和姿势。另一名玩家分两次连续吹哨，每次连按两下，三端结算均为 10 分。另在本机启动发行包中的 Windows 专服，先用三个客户端、再用一个客户端加两个 AI 完成首轮。[三端同步记录](../../../work/department_store/qa/review29_network) · [专服记录](../../../work/department_store/qa/review29_dedicated)

品茗间的招牌挂到靠窗茶柜上，茶桌直面过道，侧边增设带藤背的等候长凳。两套种子下都走过正面横向通道和通往茶柜的侧路。三楼打包桌上换成带空心胶卷、黄铜轴和切齿的封箱器。[品茗间](../../../work/department_store/qa/review29_walk/tea-tasting.jpg) · [封箱器](../../../work/department_store/qa/review29_walk/packing-dispenser.jpg) · [两套陈设的行走记录](../../../work/department_store/qa/review29_walk/walk.json)

## 试玩 28

完整解压 Windows 试玩 28，双击 `开始游戏.cmd`，在主菜单点「进入上海服」。该入口固定连接 `182.254.135.67:24735`（UDP），昵称选填。单人练习、局域网建房和自由漫游也都在主菜单。试玩 28 沿用试玩 27 的联机协议和地图，可进入现有专服。[Windows x64 试玩 28](../../../outputs/山城百货-联机试玩-28.zip) · [工作区直接启动](../../../work/department_store/联机山城百货.cmd)

试玩 28 的发行包通过了 75 项界面与操作检查，包括主菜单默认焦点、局域网地址留空时直拨上海服，以及离开后再次进入。开发机默认 Meta 代理下直拨超时。经实体网卡转发测试流量后，三个独立试玩 28 客户端加入上海服，同步了种子 `4244511529`、移动和首轮结算。使用代理遇到连接超时时，可将该游戏地址设为直连。[主菜单实机截图](../../../work/department_store/qa/win28_public/main.jpg) · [客户端与公网测试记录](../../../work/department_store/qa/win28_public)

### 试玩 27 的公网专服

上海 Windows 专服的加入地址为 `182.254.135.67`。打开试玩 27 的「加入房间」，在「房主的局域网 IPv4 地址」一栏填入这个公网 IP，点「连接房间」。12 月 12 日从开发机的实体网卡经公网连续测了两组，每组三个独立客户端，均同步了陈设、进入搜捕并收到首轮结算。开发机走默认 Meta 虚拟网卡时连接超时。使用代理的玩家如遇同一现象，可让这个 IP 走直连。[公网客户端验证](../../../work/department_store/qa/win27_public_verified) · [服务器配置记录](../../../work/department_store/qa/win27_service/deployment.json)

朋友继续使用同一份 Windows 试玩 27。服务器上线后，每个人在主菜单填写服务器公网 IPv4，点「加入房间」。专服在首位玩家进房后等 30 秒，人满三位时最多再等 5 秒。届时不足三人会由 AI 补位。所有人离开后，同一地址可以接待下一组。[Linux ARM64 专服包](../../../outputs/山城百货-云端专服-27-linux-arm64.zip)

Windows Server 2022 x64 使用试玩 27 同版本的 Godot 和专服资源包。在服务器上用管理员 PowerShell 执行 `install-windows.ps1 -Archive <压缩包路径> -Sha256 <核对过的压缩包哈希>`。安装程序用 Local Service 账户运行开机任务 `ShanchengPlaytest27`，监听 UDP 24735，日志在 `%ProgramData%\ShanchengPlaytest\logs\server.log`。云端入站规则也需要放行 UDP 24735。临时前台运行可解压后双击 `Start-Server.cmd`。[Windows x64 专服包](../../../outputs/山城百货-云端专服-27-windows-x64.zip) · [Windows 安装脚本](../../../work/department_store/server/install-windows.ps1)

Linux ARM64 的备选方案是 Oracle Cloud 主区域内标注 Always Free 的 Ampere A1，Ubuntu 24.04 ARM64，1 OCPU、6 GB 内存、50 GB 启动卷。创建前须核对账户剩余免费配额、镜像和实例的计费标记，以及该区实时容量。公网子网须有 Internet Gateway 路由，云端入站规则及 Ubuntu 防火墙放行游戏端口 UDP 24735，管理端口 TCP 22 仅对管理者公网地址放行。[Oracle Always Free 资源与容量说明](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)

在目标主机解压专服包后，从该目录执行 `sudo sh install.sh`。安装脚本先校验包内文件，再启用 systemd 服务并检查监听端口与主进程。用 `journalctl -u shancheng -n 30` 查看启动记录。公网验收需要从云主机以外运行试玩 27，实际加入房间并完成一轮。[安装脚本](../../../work/department_store/server/install.sh) · [systemd 配置](../../../work/department_store/server/shancheng.service)

本地回归在 Windows 上使用 Godot 4.6.3 无界面进程，读取 Linux 导出的服务端 PCK 和已发行的 Windows 客户端 PCK，按六倍时间运行。先让三个客户端参加同一轮，再让单个客户端连接原进程，检查 AI 补位及第二组结算。原生 ARM64 启动和互联网连通性需要在实例上单独验证。[测试入口](../../../work/department_store/qa/dedicated.ps1)

## 试玩 27 · 在藏点调色

单人试画可从「创建房间」进入，用 AI 补到三人并指定首轮「伪装师」。选完货品，F 缩小，E 落位，P 打开身体涂装。头、身体和四肢可以各自上色。右键拖动可绕到背面，滚轮缩放。1、2、3 摆姿，R 或 Shift+R 原地转动。V 切到巡场高度，P 收笔。[原画板](../../../work/department_store/qa/store27_before/player-paint-board.png) · [新调色簿](../../../work/department_store/qa/store27_paint/painter.jpg) · [地砖藏点](../../../work/department_store/qa/store27_paint/floor-inspection.jpg)

例如在茶庄窗边，选第一格，按住空格单击墙裙，再点「铺底色」。选第二格采木柜的暗边，调低覆盖率，在贴近柜沿的一侧画上窄线。第三格可留给窗框的亮边。用 Ctrl+1–6 切换笔色，C 收起调色簿以便看完整个藏点。颜料能分别调金属、粗糙、自发光。三套配色均可命名，点「保存」可跨对局、跨启动复用。联机同步的是最终的身体涂装，其他玩家从自己的角度和光照看它。[调色、笔迹与材质验证](../../../work/department_store/qa/store27_paint/interface.json)

主菜单改用百货店招，选物和结算各用一张货单。搜捕视野保留倒计时、生命、职业和弹量，近身得分在走动时即时显示。近身范围从 6 米扩大到 10 米，高差上限 1.8 米，与存活对手之间无遮挡，实际水平移动每满 4 米得 1 分。多名对手只计一次。[主菜单](../../../work/department_store/qa/store27_ui/main.jpg) · [搜捕视野](../../../work/department_store/qa/store27_ui/seek.jpg) · [满房结算](../../../work/department_store/qa/store27_ui/full_score.jpg) · [计分边界与隔墙验证](../../../work/department_store/qa/store27_rules/proximity.json)

### 架构审查

- 将近身计分范围、高差和计分步长集中到一份配置，服务端判定和试玩包说明共用。每个物理帧先让所有人移动，再判断附近是否有对手。[配置](../../../work/department_store/game/nearby_score.json) · [房主计分](../../../work/department_store/game/nearby_score.gd)
- 将职业表、回合关键时点和联机状态字段各自集中定义。八个瞬移和强制换形候选落点属于百货场景，在 Godot 场景属性中可编辑。调色簿存档、点选身体表面与笔迹合成各自独立。[职业表](../../../work/department_store/game/occupations.gd) · [地图落点](../../../work/department_store/game/walk.tscn) · [配色存档](../../../work/department_store/game/paint_themes.gd)
- 现存扩展风险是职业逻辑仍按中文名分派。新增职业或给现有职业改名，需同时检查房主施放、角色资格与 AI 选择。在增加下一批职业前，应给每个职业稳定的内部 ID，并将显示名独立配置。[房主施放](../../../work/department_store/game/private_room.gd) · [角色资格](../../../work/department_store/game/shop_actor.gd)

从该 Windows 压缩包重新解压并打开游戏，用 1280×720 和 960×540 验证完整界面。房主作画和客户端作画各跑一次同机三进程 ENet，均从 45 秒准备走到四分钟搜捕结算，核对三端陈设摘要、底漆材质、有覆盖率的局部笔迹、姿势与排名。[大窗口](../../../work/department_store/qa/store27_ui/controls-1280x720.json) · [小窗口](../../../work/department_store/qa/store27_ui/controls-960x540.json) · [房主作画](../../../work/department_store/qa/store27_lan/three.json) · [客户端作画](../../../work/department_store/qa/store27_remote_paint/three.json)

试玩 27 压缩包 SHA-256 为 `4cbe55c506ad061e1126d37b361a8ad53649b1ed999a4e20b8b5c43fdc7a0ae8`。两种窗口各通过 71 项键鼠和界面检查，涂装与实机界面通过 37 项检查，近身计分通过 13 项边界检查。

## 试玩 26 · 错柜搜捕

每轮抽职会弹出九秒的职业图解，H 随时重看。按住 Tab 显示全员本轮和累计积分，同分并列，松开回到对局。出窍后按 V 切换观察对象。涂鸦师沿用伪装师身份，F 缩小，E 定身，P 打开画板。点击场景缩略图可取画笔色，姿势按钮在站立、蜷蹲和俯卧之间切换。[职业图解](../../../work/department_store/qa/market26_interface/hider-assignment.jpg) · [排名](../../../work/department_store/qa/market26_interface/ranking.jpg) · [画板](../../../work/department_store/qa/market26_interface/painter.jpg)

抓方有 6 发在匣、30 发备弹，R 换弹用时 2 秒，打空自动装填。火力大师的 F 从备弹立即补满弹匣，冷却 18 秒。验货员一次成功抽检后的冷却为 12 秒，杀意感知每 10 秒自动提示。巡场员双手托枪，奔跑、射击和换弹时肩、肘、膝与枪的朝向一起变化。藏方在空中也能按 E 定身，再按 E 下落。[持枪](../../../work/department_store/qa/market26_interface/hunter-ready.jpg) · [换弹](../../../work/department_store/qa/market26_interface/reload.jpg)

正式搜捕剩 2:08 提醒错柜，2:00 普通货品强制换形，优先尝试当前位置。小猫保留猫形，已经缩小的涂鸦师换姿势。双方在敌人 6 米内、垂直高差不超过 1.8 米且无遮挡时，每实际移动 4 米加 1 分。藏方每按一次 T 吹哨加 5 分，可以连续吹响。Windows 试玩包中，同机三个独立 ENet 进程从准备期走完四分钟搜捕和结算，核对了三端陈设、换弹、排名、姿势、绘画和悬停。[三人联机记录](../../../work/department_store/qa/market26_network/three.json) · [对局操作验证](../../../work/department_store/qa/market26_interface/interface.json)

三楼六组双面书架按货区换上十二款印刷封面。文学书刊用短篇和诗集，画报与连环画用插图，练习本用格线和姓名栏。书脊、叠放和退书车也一起重做。钟表行窗边取件柜向西移了 1.70 米，柜长从 6.80 米缩到 5.92 米。窗边侧门扩大到 3.55 米，钟表工作间门宽增至 3.70 米，工作台向后移了 3.52 米，空出连接两侧门的横通道。两种种子下各实走了正门、工作间侧通道、取件柜端头和后排横通道。[文学书刊](../../../work/department_store/qa/market26_store/literature.jpg) · [旧版侧门](../../../work/department_store/qa/market26_before/pickup-door.jpg) · [新版侧门](../../../work/department_store/qa/market26_store/pickup-door.jpg) · [八条通行记录](../../../work/department_store/qa/market26_store/walk.json)

在最终解压包里，种子 1205 和 1210 各跑通了 47 项全楼通行与碰撞检查，包括从两部楼梯正反向走通三楼。初次后移的工作台曾挡住横通道，已保留当时的失败记录。职业图解也避开了三张货卡的重抽按钮，并复测了点选、画板和 16 人积分榜。[布局 1205](../../../work/department_store/qa/market26_circuit_1205/walk.json) · [布局 1210](../../../work/department_store/qa/market26_circuit_1210/walk.json) · [工作台调整记录](../../../work/department_store/qa/market26_workbench_trial/circuit-1205.log) · [键鼠操作记录](../../../work/department_store/qa/market26_interface/controls.json)

中场换形参考《逆战》躲猫猫的时空错乱，身体姿势与配色结合参考《MECCHA CHAMELEON》。山城百货采用自己的时点、职业限制、近身计分和货单式界面。[逆战玩法图解](https://jingyan.baidu.com/article/fdbd4277f100dcb89e3f480f.html) · [MECCHA CHAMELEON 开发者介绍](https://store.steampowered.com/app/4704690/MECCHA_CHAMELEON/)

## 试玩 25 · 小猫提速

[Windows x64 试玩 25 归档](../../../outputs/山城百货-局域网试玩-25.zip)

躲猫猫专家的常速从 4.615 提至 5.538 米/秒，按住 Shift 疾跑从 6.9225 提至 8.307 米/秒，均提高 20%。常速时小跑，疾跑时切换为奔跑步态，步频随实际移速调整。[实机位移与落柜记录](../../../work/department_store/qa/cat25_release/motion.json)

## 试玩 24 · 小猫的眼神和步态

[Windows x64 试玩 24 归档](../../../outputs/山城百货-局域网试玩-24.zip)

在大厅选「创建房间」，点「用 AI 补到 3 人」，将首轮职业选为「躲猫猫专家」。站定后缓慢向两侧转动视角，可以看见眼球先转、头颈随后跟上。两耳有轻微错开的转动，闭眼时上下眼睑与眼眶周围的毛皮一起运动。眼睛沿用 Fripouille 原来的虹膜纹理，角膜在店内灯光下可见高光。[实机短片](../../../work/department_store/qa/cat24_release/cat-in-store.mp4) · [旧版同机位](../../../work/department_store/qa/cat24_before/portrait.jpg) · [新版同机位](../../../work/department_store/qa/cat24_release/cat_expression/portrait.jpg)

慢走时左右交替移重，疾跑时肩胛前送、脊背屈伸，急转时尾巴滞后摆动。步频按当前 70% 体型计算。用 Blender 重开两版源文件，在直线匀速、每只爪着地中段取样。脚掌后移速度与角色前进速度之间的相对误差，中位数从三种步态各约 30% 降到各低于 0.1%。[试玩 23 脚掌测量](../../../work/department_store/qa/cat24_before/pads.json) · [试玩 24 脚掌测量](../../../work/department_store/qa/cat24_release/pads.json)

Windows 成包内用正常职业入场，从过道加速、折返、二段跳，落到 0.94 米高的玻璃柜面。同机三个独立联机进程中，由藏方客机控制小猫，房主和抓捕者都观察到了两个方向的视线、完整闭眼和起跳至落地。第一版眼睑沿用眼窝的法线纹理，闭眼时出现亮条。换成毛皮色后，补了眼眶收拢，消除了固定的圆边。[转弯与落柜记录](../../../work/department_store/qa/cat24_release/turn-and-leap/motion.json) · [抓捕者观察记录](../../../work/department_store/qa/cat24_release_network/three.json) · [眼睑初稿](../../../work/department_store/qa/cat24_lid_study/socket-texture.jpg) · [成包闭眼近景](../../../work/department_store/qa/cat24_release/cat_expression/blink.jpg)

## 试玩 23 · 茶庄迎客与霰弹搜捕

[Windows x64 试玩 23 归档](../../../outputs/山城百货-局域网试玩-23.zip)

二楼西茶庄的茶柜、样品架、供水台、卡座和随局移动的货品一起转过 180°。从主楼梯上来可以看到茶柜的陈列面，绕到柜台另一侧仍能进入卡座。三楼钟表工作间进深从 2.73 米增加到 8.03 米，正门宽 2.35 米，两侧保留横穿通道。已在两种陈设下分别从楼梯走进茶庄，穿过工作间，并走完两次全楼巡检。[楼梯口看茶庄](../../../work/department_store/qa/hunt23_floor_1210/tea-landing.jpg) · [工作间入口](../../../work/department_store/qa/hunt23_floor_1205/workshop-door.jpg) · [分桌路线](../../../work/department_store/qa/hunt23_floor_1205/whole-building.json) · [拼桌路线](../../../work/department_store/qa/hunt23_floor_1210/whole-building.json)

每轮先准备 45 秒，开门后搜捕 4 分钟。用左键发射霰弹。抓捕者起始有 12 发，每发 8 丸，按命中位置和丸数扣藏方生命。弹尽自动换拳，个人火力全开时立即换回无限弹。空击不扣生命，Shift 奔跑速度为 7.5 米/秒。技能徽章、血条、剩余弹壳和末段屏幕边缘的速度线可在实机图中对照。[抓捕视角](../../../work/department_store/qa/hunt23_controls/shotgun.jpg) · [末段火力](../../../work/department_store/qa/hunt23_controls/frenzy.jpg)

双方按空格起跳，空中再按一次可以二段跳，落地恢复。小猫的外形和碰撞缩小 30%。存活藏方按 T 从本体发出定位口哨，成功一次另得 5 分，冷却 20 秒。成包检查中，一摞画报从二楼地面跳上 1.75 米高的茶点柜，落稳后发出口哨。[柜上藏点](../../../work/department_store/qa/hunt23_controls/hider-perch.jpg) · [霰弹分区、二段跳、口哨与结算](../../../work/department_store/qa/hunt23_controls/rules.json)

同机三个独立 ENet 进程跑完整轮，游戏时钟按四倍速推进。房主和两位客机核对了相同陈设种子及所有陈列物的位置、朝向、可见性与碰撞状态，均观察到小猫二段跳、远端口哨声源和抓方弹尽换拳。火力大师在剩余 45 秒恢复武器，全场在剩余 30 秒进入末段。结算时两次有效口哨另加 10 分。[主机记录](../../../work/department_store/qa/hunt23_lan_final/host.json) · [藏方客机](../../../work/department_store/qa/hunt23_lan_final/two.json) · [抓方客机](../../../work/department_store/qa/hunt23_lan_final/three.json)

## 试玩 22 · Fripouille

[Windows x64 试玩 22 归档](../../../outputs/山城百货-局域网试玩-22.zip)

躲猫猫专家现在使用 Guillaume Bolis 照着自家猫制作的 Fripouille。游戏沿用原作的脸型、橘白被毛、眼睛、胡须和蒙皮权重。作者以 CC BY 4.0 发布，原作链接、下载指纹和适配说明随包附在 Cat-credits.json。首次导入时，眼球和胡须偏离面部。重新对齐三个部件的绑定坐标，并按实际爪底校准了站立高度。[实机近景](../../../work/department_store/qa/cat22_release/portrait.jpg) · [实机跑跳](../../../work/department_store/qa/cat22_release/cat-motion.mp4) · [模型来源与署名](../../../work/department_store/source/cat22/credits.json)

解压版从大厅指定首轮职业后，检查了待机、慢走、小跑、疾跑、起跳、收腿、下落伸爪和落地八段动作。猫从一楼过道跳到 0.94 米高的柜面。同机三个 ENet 进程中，房主和抓捕者都看见客机小猫完整的跑跳过程。另用同一试玩包通过了 30 项职业检查，包括小猫第一枪存活、第二枪出局。[柜台落点](../../../work/department_store/qa/cat22_release/motion.json) · [抓捕者看到的动作](../../../work/department_store/qa/cat22_windows_network/three.json) · [职业回归](../../../work/department_store/qa/cat22_windows_roles/roles.json)

## 试玩 21 · 百货店里的短毛猫

[Windows x64 试玩 21 归档](../../../outputs/山城百货-局域网试玩-21.zip)

在「创建房间」用 AI 补到三人，展开首轮身份选择框，点「首轮职业 · 躲猫猫专家」。WASD 移动，Shift 疾跑，空格跳。小猫仍能抵挡第一枪。新模型按短毛家猫的比例制作，保留虎斑、白爪和胡须。身体和眼睛随柔性骨骼变形，步态按实际速度切换。腾空时先收爪，下落时前爪前伸，接触柜面后四肢屈曲承重。[实机跑跳短片](../../../work/department_store/qa/cat21_release/cat-motion.mp4) · [店内近景](../../../work/department_store/qa/cat21_release/portrait.jpg)

模型和原始绑定来自 Paweł Wałasiewicz 的《Domestic cat, rigged》，按 BlenderKit Royalty Free 许可用于这款游戏。项目保留了可编辑的 Blender 源，重调被毛和虹膜，补做鼻镜和胡须，并制作待机、慢走、小跑、疾跑、起跳、收腿、下落伸爪和落地八段动作。[模型来源及授权](../../../work/department_store/source/cat21/credits.json) · [试玩 21 编辑源文件](https://github.com/2017112429yinjiu/chongqingking/blob/a4fef37/work/department_store/source/store_cat.blend)

解压后的试玩包在一楼使用实际移动和碰撞，从过道跳进玻璃柜的空货位。脚底最高约 1.42 米，落稳在 0.94 米高的柜面。同机三个独立 ENet 进程中，客机操控小猫，房主和抓捕者均看见起跑、收腿、伸爪及落地。职业回归检查的 30 项均通过。[柜台落点与逐帧爪位](../../../work/department_store/qa/cat21_release/motion.json) · [抓捕者客户端记录](../../../work/department_store/qa/cat21_windows_network/three.json) · [职业检查](../../../work/department_store/qa/cat21_windows_roles/roles.json)

## 试玩 20 · 职业进场

[Windows x64 试玩 20 归档](../../../outputs/山城百货-局域网试玩-20.zip)

多人房每轮抽取五种藏方职业、三种抓捕职业中的一种。想单独试指定职业，可创建房间，用 AI 补到三人，在「首轮身份」下拉框选择职业后开始对局。真人队友加入后，一起随机抽签。

| 新职业 | 局内用法 |
| --- | --- |
| 躲猫猫专家 | 全轮扮小猫，直接开始找藏点。移动速度为普通藏方的 1.3 倍，跳高为 1.5 倍。第一枪消耗抵挡，第二枪被抓获。第一枪有短促的软碰声，第二枪响起抓获铃。只有打中第二枪的人得 30 分。 |
| 复制专家 | 在可落稳的位置按 F 留下同款复制体，每轮可用两次。打中复制体会让它消失，按空击结算。与本体完全重合时优先命中本体。 |
| 模型专家 | 选物后按 F，原地随机换成另一种放得下的物品。换装成功才消耗本轮次数。 |
| 验货员 | 瞄准六米内同柜的两到四件同款货。按住 F 稳住准星 1.5 秒，得到整组抽检结果。每轮成功抽检一次。 |
| 火力大师 | 平时每 0.5 秒可发一枪，倒数 45 秒起每 0.25 秒可发一枪，按住可连发，空击免扣血。 |

小猫采用原创虎斑、奶油色爪袜和带黄铜扣的瓶绿色项圈。四足步态、头和尾巴分别驱动。复制体与玩家共用陈列实物的模型。验货框沿用柜台价签的金色四角，同组每件货的标记相同。[小猫实机近景](../../../work/department_store/qa/roles20_final_art/cat-shop.jpg) · [抽检饼干罐](../../../work/department_store/qa/roles20_final_art/inspection.jpg)

倒数 45 秒，火力大师先听到本轮《Final Four-Note Dash》。其他人继续听《Silent Step》，到 30 秒从同一版末段曲目的指定起点加入。原版从 0:22 起，副版从 1:20 起。成包用同机三个独立 ENet 客户端跑了两轮，分别让房主、客机担任火力大师，按实时速度经过这 15 秒。房主那轮的副版从 80.55 秒连续播到 95.61 秒，客机那轮的原版从 22.62 秒播到 37.67 秒。[房主曲目与播放位置](../../../work/department_store/qa/roles20_release_lan/host.json) · [客机曲目与播放位置](../../../work/department_store/qa/roles20_release_lan/two.json)

成包的 30 项职业检查覆盖了两种命中音、小猫分别被两名射手命中、复制体与本体重叠、模型专家重复发动、抽检中途移开准星，以及倒数 40 秒时普通抓捕者和火力大师各打中一具复制体。[实机判定记录](../../../work/department_store/qa/roles20_final_art/roles.json)

复测可对解压目录运行 `qa/roles20.ps1 -Run <新目录名> -PackageDir <解压目录>`。三端音乐走查用 `qa/play_room.ps1 -Run <新目录名> -Mode roles -Audio -Speed 1 -PackageDir <解压目录>`。抽检的早期用例随机挑选测试柜位，移动准星与脚下站位同时变化，没能稳定重复真货对照。最终用例固定在一楼三个饼干罐位，先摆两件真货，再把玩家放进第三个空位。对局本身继续按每轮种子摆货。[早期抽检记录](../../../work/department_store/qa/roles20_trial_b/roles.json)

Windows 成包另开三个进程，从大厅开房走完四轮，逐轮比较陈设和结算，并测了抓光藏方、抓捕者空击出局和时间耗尽。AI 练习测了单房四轮、16 人房的 4 抓 12 躲，以及两个客户端和 AI 同房。这些联机检查均在同一台 Windows 电脑上执行。[四轮对照](../../../work/department_store/qa/roles20_release_rounds/comparison.json) · [满房记录](../../../work/department_store/qa/roles20_release_ai/full.json) · [混合房客机记录](../../../work/department_store/qa/roles20_release_ai/guest.json)

## 试玩 19 · 三楼营业街

[Windows x64 试玩 19 归档](../../../outputs/山城百货-局域网试玩-19.zip)

从主楼梯上来，挂钟标出渝州钟表行的入口。后勤楼梯口的红色店招通向旅行箱包部。中段是隔着走廊的山城书社和文化用品部。四间店的墙都接到顶，正门朝向走廊，侧门连接店内横道。楼梯之间可以一直沿走廊走，也可以穿店从窗边绕行。原有阅览室、修表工作间和箱包整备间仍能进入。[两座楼梯改造前后的同视角](../../../work/department_store/qa/shops19_windows_1205/landings.jpg)

钟表行的玻璃柜和挂钟墙围着维修柜台，书社在书岛间摆了双面新刊台。箱包部的软包、草帽和挎包架分布在展台两侧，文化用品部的绘图桌陈列纸卷和铅笔。首次核对发现书刊架嵌墙、阅览桌碰柱，已挪开。调整后复查 3,300 个候选陈设姿态，未检出超过 4 毫米的重叠冲突。[店内钟表柜](../../../work/department_store/qa/shops19_windows_1205/clock-counter.jpg) · [绘图柜](../../../work/department_store/qa/shops19_windows_1205/drafting-counter.jpg) · [货位检查](../../../work/department_store/qa/shops19_clearance/slots.json)

解压后的 Windows 包分别以种子 1205、1210 从两座楼梯上楼，用实际行走控制进出四店，并检查六处视线遮挡。两个楼梯口到四家店柜台的八条 AI 路径均能连通。同一台电脑的三个独立联机客户端完成四轮，每轮核对了各端的实际陈设和结算。[1205 成包记录](../../../work/department_store/qa/shops19_windows_1205/sales-floor.json) · [1210 成包记录](../../../work/department_store/qa/shops19_windows_1210/sales-floor.json) · [四轮三端对照](../../../work/department_store/qa/shops19_windows_lan/comparison.json)

另用成包的抓捕者走过两轮。第二轮从一楼走主楼梯上三楼，依次查看修表台、书社阅览桌、窗边盆栽和东侧打包台。两名藏方按测试指定的货位就位，一人扮盆栽，旁边有两盆真货，另一人扮矮凳，旁边有三张真凳。这次检查覆盖通行与陈设同步，辨认难度还要靠真人对局判断。[抓捕者逐站记录](../../../work/department_store/qa/shops19_hunter_windows/three_views.json) · [藏方货位](../../../work/department_store/qa/shops19_hunter_windows/answer.json)

## 试玩 18 · 搜捕与百货隔间

[Windows x64 试玩 18 归档](../../../outputs/山城百货-局域网试玩-18.zip)

主钟从 3:35 连续倒数。3:00 开门，剩余 0:30 切入火力全开，0:00 结算。正常空击扣 5 生命，命中立即抓获。出局者本轮只能观战。射手看到准星金色交叉和玩家名字，并听见确认铃。末段按住左键无限连贴，发射间隔由 1 秒缩短至 0.5 秒，空击免扣。双方按住 Shift 以 1.5 倍速度奔跑。抓捕者每 10 秒看到一次红色方位弧和中央文字。[规则实测](../../../work/department_store/qa/hunt18_rules/final.json) · [感知实机画面](../../../work/department_store/qa/hunt18_interface/seek.jpg)

贴标器有纸卷、送纸轮、握把和吐出的价签。两只脚的落地声交替从抓捕者脚下发出，开枪用玩具发射器的实录，确认铃只在射手端播放。三类音效使用 CC0 素材，原文件名与哈希随包附上。首次单独核对客户端声音时，一名玩家漏记了末段的一次发射。后续版本用可靠消息发送发射声，与阶段切换保持顺序，脚步仍按位置实时发送。[音效来源](../../../work/department_store/source/sfx_credits.json) · [Windows 试玩包音频输出测量](../../../work/department_store/qa/hunt18_windows_audio/audio.json) · [抓获画面](../../../work/department_store/qa/hunt18_windows_audio/hit.jpg)

一楼窗边新增量衣室，二楼品茗间围合了原有茶桌。三楼分出报刊阅览室、钟表工作间和箱包整备间。中央增加三层报刊转架，阅览桌和箱包矮台使用每轮共用的货位清单。首轮走查发现钟表隔墙占了横向通道、茶间侧墙碰到货篮位，已调整。两个预览种子分别通过原有 48 项行走和陈设检查。五个新隔间各自走过门洞往返，并验证眼高墙面遮挡。[种子 1205 动线](../../../work/department_store/qa/hunt18_final_1205/walk/walk.json) · [种子 1210 动线](../../../work/department_store/qa/hunt18_final_1210/walk/walk.json) · [成包门洞走查](../../../work/department_store/qa/hunt18_ship_1210/doorways.json)

同一台 Windows 电脑从成包打开三个独立客户端，四轮都核对了身份、场景陈设、提示归属和结算。第三轮打满时间，三个客户端都在余下约 30 秒时进入火力全开，抓捕者空击后仍为 100 生命。三个客户端都收到开枪声，只有当轮射手收到命中反馈。另在 Windows 试玩包实测 54 项界面操作。[四轮对照](../../../work/department_store/qa/hunt18_windows_enet/comparison.json) · [界面检查](../../../work/department_store/qa/hunt18_ship_ui/controls.json)

## 试玩 17 · 大厅和开门前的 35 秒

《Department Store Hunt》从进入主菜单开始循环播放。创建房间、加入房间和等队友时接着播。每轮躲藏准备开始时，《Door Almost Open》从曲首起播，覆盖选物、找藏点和落位的 35 秒。抓捕者开门时，普通搜捕音乐《Silent Step》从头开始。中途加入准备或搜捕阶段的玩家按房主的剩余时间对齐音乐。火力全开和双方胜利沿用各自的曲目。[原曲署名与文件指纹](../../../work/department_store/source/music_credits.json)

本机打开解压包，在 Windows 音频驱动 WASAPI 上用三个进程走过三轮。首轮按实际时长运行准备阶段。房主在还剩 0.98 秒时播放到原曲 34.02 秒，中途加入的客户端在还剩 28.60 秒时播放到 6.40 秒。结束后，三端都切回大厅曲。另复测了 54 项 UI 操作。早期无声驱动的播放时钟偏慢，结算短乐的结束检查曾失败，保留了该次记录。[房主各阶段的播放位置](../../../work/department_store/qa/music17_windows/host.json) · [中途加入记录](../../../work/department_store/qa/music17_windows/three.json) · [界面检查](../../../work/department_store/qa/music17_windows_ui/controls.json) · [无声驱动的首次检查](../../../work/department_store/qa/music17_release/host.json)

## 试玩 16 · 双方胜利结算

[Windows x64 试玩 16 归档](../../../outputs/山城百货-局域网试玩-16.zip)

结算小票出现时，抓捕方胜利播放《Victory Shop Motif》，躲藏方胜利播放《Victory Wink》，房间内双方听到相同的曲目。胜利音乐从曲首播放，最迟在 10 秒结算结束时停止。主菜单待配曲，当前开局 35 秒与普通搜捕共用《Silent Step》。[五份原曲的来源及指纹](../../../work/department_store/source/music_credits.json)

打开解压包后，用一个房主和两个客户端连续检查三轮，其中一人中途加入火力全开。三端记录到相同的曲目与胜负，两次火力全开之间有一轮提前结算。另从游戏主混音输出录取每次换曲后的 1.1 秒，与原件解码波形逐样本对齐，核对 00:22、01:20 以及双方胜利的开头。[房主记录](../../../work/department_store/qa/music16_release/host.json) · [中途加入的客户端](../../../work/department_store/qa/music16_release/three.json) · [音轨波形对照](../../../work/department_store/qa/music16_release/decoded_music.json)

## 试玩 15 · 回合配乐

[Windows x64 试玩 15 归档](../../../outputs/山城百货-局域网试玩-15.zip)

《Silent Step》从 35 秒躲藏准备开始，在开门搜捕时接着播，播到曲尾循环。每场首次进入最后 30 秒的「火力全开」时，房主随机选择一版《Final Four-Note Dash》。原版从 00:22 起播，文件名带 `(1)` 的版本从 01:20 起播。后续每次真正进入火力全开都换一版，提前结束的轮次保留下一次的选择。中途进房会跟到房主当前播放的段落。

躲藏方胜利时，全员随结算小票听到《Victory Wink》。曲子从头播一遍，提前离房会停播。四份 MP3 均保留了原始文件内容和内嵌署名。[音乐来源与原件指纹](../../../work/department_store/source/music_credits.json)

## 试玩 14 · 茶桌上的伪装师

[Windows x64 试玩 14 归档](../../../outputs/山城百货-局域网试玩-14.zip)

主菜单改用二楼茶庄的游戏内取景。茶桌上摆着红底梅花暖瓶和一份《山城晚报》。伪装师缩到五分之一身高，照着瓶身画了金边和白花，藏在提手旁。远处是正经过茶柜的巡场员。这张静帧用种子 1205 的实物陈设摆拍，标题、按钮和输入框继续在窗口内实时排版。[主菜单实机](../../../work/department_store/qa/title14_release/main.jpg) · [无界面的原图](../../../work/department_store/game/ui/tea_counter.jpg) · [Godot 摄影脚本](../../../work/department_store/source/photograph_menu.gd)

首轮试拍里，巡场员和暖瓶的轮廓重叠，小人也几乎被提手盖住。定稿时把巡场员挪到了后方过道，小人从提手旁露出半边身体。已在本机打开解压包的 Windows 程序，使用同一包的游戏资源在 1280 × 720 和 960 × 540 各通过 54 项输入与界面检查。[最初的取景](../../../work/department_store/qa/title14_scout/tea_counter.jpg) · [720p 检查](../../../work/department_store/qa/title14_release/controls.json) · [540p 检查](../../../work/department_store/qa/title14_release_540/controls.json)

## 试玩 13 · 打烊时分的主菜单与局内界面

[Windows x64 试玩 13 归档](../../../outputs/山城百货-局域网试玩-13.zip)

主菜单的「单人练习」直接和两名 AI 开局。「创建房间」保留人数和首轮身份选择，「加入房间」单独填写房主地址。「自由漫游」里按 Esc 可以返回主菜单。夕照百货插画由本项目使用内置 ImageGen 生成，中文标题和按钮在游戏内实时排版。[主菜单实机](../../../work/department_store/qa/menu13_release/main.jpg) · [原创插画](../../../work/department_store/game/ui/closing_time.png) · [完整生成提示词及来源](../../../work/department_store/source/finishes/shop_art_sources.json)

上方显示当前阶段和本轮剩余时间，左下显示身份、职业与生命，右下按当前状态列出可用操作及代价。三张选物卡显示真实模型和适合的藏点，每格可单独重抽一次。抓捕者准备时看到值班室等候画面，开门后才看见卖场。结算小票逐人列出表现分、胜方奖励、本轮得分和累计分，并放出本轮伪装与抓捕视角。满房时表格可以滚动。[选物](../../../work/department_store/qa/menu13_release/choose.jpg) · [抓捕](../../../work/department_store/qa/menu13_release/seek.jpg) · [结算](../../../work/department_store/qa/menu13_release/score.jpg)

早期候选只显示了阶段时间，复核 spec 后补回同时可见的全轮倒计时。最终解压包在 1280 × 720 和 960 × 540 各通过 54 项 Godot 输入与界面检查，覆盖连房地址错误、两名 AI 起局、选物重抽、灵魂出窍、作画权限、火力全开、16 人成绩滚动与漫游返回。[初版计时问题](../../../work/department_store/qa/menu13_ship/controls.json) · [720p 实测](../../../work/department_store/qa/menu13_release/controls.json) · [540p 实测](../../../work/department_store/qa/menu13_release_540/controls.json)

同一份解压包在本机运行一个房主和两个独立客户端，连续四轮都核对了陈设、身份和计分。四轮依次以藏方全部被抓、抓捕者全部出局、时间耗尽和藏方全部被抓结束。[三端四轮对照](../../../work/department_store/qa/room13_release/comparison.json)

## 试玩 12 · 长椅上的报纸、三楼白线和行走抖动

[Windows x64 试玩 12 归档](../../../outputs/山城百货-局域网试玩-12.zip)

本轮按玩家七张截图里的种子 `2540399280` 回到柜台前。一楼寄存柜的 21 扇门有编号、门锁、百叶通风口和冲压边，两格敞开的门后能看到寄存物。二楼茶点柜陈列菊花饼、小麻花、绿豆糕和芝麻薄脆。阅报栏的四张纸有不同刊头和正文，等候椅上能看到折页和夹在下方的纸边。收货台的摊开账簿印着货名、数量和复核章。三楼修配柜的料匣有取件号、掏手缺口和拉开的抽屉，台上的钟面朝顾客。旅行用品部的样品箱有弧形箱肩和随箱体收折的束带。[七张原始反馈](../../../work/department_store/qa/customer12_reports) · [柜台实机对照](../../../work/department_store/qa/customer12_final/counters.jpg) · [交接簿、修配柜与三楼地面对照](../../../work/department_store/qa/customer12_final/service.jpg)

漫游角色的碰撞和移动以每秒 60 次更新。旧相机直接继承碰撞体的位置，较高渲染帧率下会连续两帧看到同一位置，随后一次前进约 6.8 厘米。本版在两个物理位置之间按渲染时刻放置相机，鼠标转向沿用即时输入。房主的跟随相机和可见角色也按同样的时间比例显示。[相机位移、GPU 和帧间隔原始对照](../../../work/department_store/qa/customer12_final/review.json)

箱包区脚下交叉的两条白线来自下层八道梁及茶水间的隔墙。两者原来的顶面标高均为 8.40 米，24 个抹灰三角面与三楼水磨石重叠。现将顶面收到 8.15 米，封接在楼板厚度内。按同一段侧移连续渲染 25 帧，在这两条线上各取 48 个固定地面点，两条线旁边另各取 48 个对照点。[导出网格标高](../../../work/department_store/qa/customer12_review/caps.json) · [修前镜位](../../../work/department_store/qa/customer12_before_720/travel.jpg) · [修后镜位](../../../work/department_store/qa/customer12_ship_720/travel.jpg)

在 RTX 4070 Laptop 的 2560 × 1370 窗口内，两版都关闭垂直同步、渲染上限设为 120 FPS。连续按住 W 的 140 帧里，两版各走 4.78 米，GPU 耗时中位数分别为 6.62 和 6.61 毫秒，陈设一直稳定。相机原地重复帧从 70 降至 0，单帧位移第 95 百分位从 6.83 降至 3.42 厘米。联机房主的抓捕相机也独立采了 120 帧，本段原地重复帧为 0。隔墙正上方 48 个样点在 25 帧中的亮度摆幅中位数由 46 降至 5（0–255）。[房主镜头原始数据](../../../work/department_store/qa/customer12_ship/host_camera.json) · [地面侧移动图](../../../work/department_store/qa/customer12_final/floor_walk.webp)

首轮回归还记录到二楼茶廊告示牌旁曾有一次向下吸附 28 厘米。将漫游角色的贴地距离缩到 9 厘米后，原路径最大单步高差约 3.2 厘米。截图种子的 48 项检查已通过。[出现问题时的走查](../../../work/department_store/qa/customer12_step_trial/walk.json) · [原路径复测](../../../work/department_store/qa/customer12_snap_trial/walk.json) · [玩家种子双楼梯走查](../../../work/department_store/qa/routes12_player_seed/walk.json)

两套参考陈设（1205、1210）也各通过 48 项路线检查。另在二楼隔墙的 11 处接头逐点量到墙顶伸进楼板底面 10 毫米，距上层砖面 250 毫米。同机打开解压后的试玩包，以三个独立进程完成四轮，逐轮核对了陈设、落位与结算。[第一套路线](../../../work/department_store/qa/routes12_joint_a/walk/walk.json) · [第二套路线](../../../work/department_store/qa/routes12_joint_b/walk/walk.json) · [墙顶接头](../../../work/department_store/qa/routes12_joint_b/walk/wall_joints.json) · [三端四轮对照](../../../work/department_store/qa/room12_ship/comparison.json)

## 试玩 11 · 旧百货与可绘制的小人

[Windows x64 试玩 11 归档](../../../outputs/山城百货-局域网试玩-11.zip)

一楼从布匹、家电柜往收货区走，可以看到家电展销画、交接单和旧报纸。二楼的茶庄有春茶招贴和茶样挂签。三楼旅行用品部用山城渡船与箱包的广告画标出货区，书刊区增加了阅报栏。印刷品有纸边、折痕、钉点和轻微褪色，部分墙裙留下了低处的擦痕。保温箱、纸箱和硬壳旅行箱分别重做了箱盖模线、折盖封带和贴壳护角。真货与玩家的变形使用同一套商品网格。[试玩 10 / 11 同镜位对照](../../../work/department_store/qa/merch11_final/comparison.jpg) · [一楼收货告示](../../../work/department_store/qa/merch11_final/receiving.jpg) · [三楼旅行用品部](../../../work/department_store/qa/merch11_final/travel.jpg)

三层沿用同一套水磨石材质。64 厘米的砖格以楼层与坐标为种子，依砖改变石纹的取样位置、方向、尺寸与冷暖，亮度和角度的细小偏差从高斯分布取样。每层主通道上的磨耗也随位置渐变。砖缝宽 6 毫米。第一版导出把色差留在次要顶点色通道，本版已在最终 GLB 的主颜色通道上逐三角复核，一至三楼分别有 3,800、3,006、3,696 格。每场的货位仍会变化，各客户端看到的地砖花纹一致。[地面实机](../../../work/department_store/qa/merch11_final/tiles.jpg) · [逐层数据](../../../work/department_store/qa/merch11_final/floor.json)

只有本轮抽到**伪装师**的玩家能画身体。确认货品后按 **F** 变为五分之一小人，身高和受击胶囊均缩至 34.4 厘米，保留当前生命。按 **E** 落位即可按 **P** 打开画布。先选皮肤底色，再选笔色，画布从头顶延伸到脚底。起身后图案跟着身体移动。巡场员使用同一套圆润无脸的造型，戴绿帽、穿值班制服；从小人旁边经过时，身高和着装都可辨认。[巡场员与小人](../../../work/department_store/qa/merch11_final/staff.jpg) · [两笔绕到身体侧面的效果](../../../work/department_store/qa/merch11_final/painted.jpg) · [身体画板实机](../../../work/department_store/qa/ui11_final/paint.jpg)

《逆战》博物馆的场景图里，展品、墙绘和可伪装道具共享题材，从门口就能判断道具放在这里是否合理。这一版把广告、真货和玩家能变的物件按具体柜组配在一起。《MECCHA CHAMELEON》的商店图使用易辨的身体轮廓，让玩家借房内色块和图案藏身。山城百货为此制作了可绕身绘色的原创素体，保留旧商店自己的货品、制服和印刷画。[《逆战》博物馆专题](https://act.wegame.com.cn/nz/nz20160123/) · [同期藏点实图](https://www.jb51.net/gonglue/438028.html) · [《MECCHA CHAMELEON》开发者商店页](https://store.steampowered.com/app/4704690/MECCHA_CHAMELEON/?l=schinese) · [商店实机画面](https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/4704690/25f5c021fcaf118dee1ed17d638a35c05f0eec2f/ss_25f5c021fcaf118dee1ed17d638a35c05f0eec2f.jpg) · [原创插画来源、提示词与排版记录](../../../work/department_store/source/finishes/shop_art_sources.json)

两套陈设种子 1205、1210 各完成 48 项路线检查。收货区原闪烁位置两次都在 21 帧内检查了 207 个墙面点，切换材质的点为零。本机三个独立 ENet 进程从解压的试玩 11 完成四轮，每轮的陈设与结算一致。第二轮两名伪装师、第三轮一名伪装师成功作画，三个客户端复核到相同笔迹内容。第一和第四轮普通商品提交的绘制请求均未写入笔迹。独立界面检查还覆盖落位前后的权限、颜料恢复和 34.4 厘米碰撞体。本轮未在三台物理电脑上联测。[第一套走查](../../../work/department_store/qa/floor11_plan_a/walk/walk.json) · [第二套走查](../../../work/department_store/qa/floor11_plan_b/walk/walk.json) · [墙面复测](../../../work/department_store/qa/floor11_plan_b/wall_motion/wall_motion.json) · [三端四轮对照](../../../work/department_store/qa/humans11_final/comparison.json) · [界面与碰撞体检查](../../../work/department_store/qa/ui11_final/controls.json)

## 试玩 10 · 从选货到出窍

试玩 10 的历史操作记录见下表，当前绘画权限以试玩 11 为准。[试玩 10 归档](../../../outputs/山城百货-局域网试玩-10.zip)

要马上试到两项新操作，创建房间，用 AI 补到 3 人，在「首轮身份」选「我来躲」，再开始对局。

| 什么时候 | 操作 | 在画面里能看到什么 |
| --- | --- | --- |
| 开始布置 | 点实物、点品名或按 1 / 2 / 3。每格可单独重抽一次 | 三张卡显示店内真货和适合藏身的货区。头 10 秒到期时采用当前第一格，确定后即可走动 |
| 找到空位 | R 转朝向，E 落位，P 打开补画 | 可以手绘、盖色带或价签框、撤销最后一笔。画布下方显示已用笔数，旁边的本体同步更新 |
| 想看看自己藏得怎么样 | Q 灵魂出窍，WASD 飞行，空格 / Ctrl 升降，Shift 加速 | 三层店内可以自由观察。Tab 先到抓捕者附近，再轮看其他人。只有出窍的玩家能看到角色标记 |
| 想回身或换藏点 | 再按 Q 回身，然后按 E 起身 | 离体期间本体仍在原货位。被贴标会扣本体的生命并收回镜头 |
| 值班室开门后 | 抓方左键贴标，最后 30 秒可按住连贴 | HUD 显示两方存活数和自己的生命。准星旁保留现场视野，画面下方显示普通空击扣 10 或末段空击免扣 |

[选货实机画面](../../../work/department_store/qa/ui10_release/choose.jpg) · [货品补画](../../../work/department_store/qa/ui10_release/paint.jpg) · [出窍看抓捕者](../../../work/department_store/qa/ui10_release/spirit.jpg) · [竞品调研与完整规则](../SPEC.md)

用解压包的 Godot 4.6.3 进程验证了选物、重抽、超时、出窍升到三楼、回身和贴标。一次三端测试中，两名藏方碰巧都选了脚踏垃圾桶。两人出窍看抓捕者时，彼此画面中的两只桶仍在各自的原位；开门后，抓方看到的两只桶与两名藏方记录的模型和坐标一致。这些是同机三进程的操作与同步测试。两种身份在真人对局里是否感觉公平，还要看试玩反馈。[31 项操作检查](../../../work/department_store/qa/ui10_inputs/controls.json) · [三端本体对照](../../../work/department_store/qa/ghost10_peers/comparison.json) · [AI 练习房](../../../work/department_store/qa/practice10_release/hunt.json)

## 试玩 09 · 一个人开房练习

[Windows x64 试玩 09 历史包](../../../outputs/山城百货-局域网试玩-09.zip)

1. 点「创建房间」，再点「用 AI 补到 3 人」。名单里出现两名 AI 店员。
2. 直接点「开始对局」会随机抽身份。想先练抓人或躲藏，可以在「首轮身份」里选「我来抓」或「我来躲」。这个选项仅在房主是唯一真人时显示。
3. 三人局一抓两躲，藏方有 35 秒布置。用 WASD 移动，躲藏时用空格跳、R 转向、E 落位，抓捕时用鼠标左键贴标。一场四轮，从第二轮起所有人的身份和职业重新随机抽取。

和朋友测试时使用同一份 09 包，在主菜单填房主的局域网 IPv4 地址后点「加入房间」。房主可在大厅增减 AI，真人与 AI 合计最多 16 人，满员四抓十二躲。如果只想看三层场景，在主菜单点「单人漫游」即可。

藏方 AI 按本轮真实陈设寻找有同款真货的空位，可以走室内楼梯、跳上低架落位。同一空位只分给一名 AI。抓方 AI 从值班室出发，在货区寻找移动的物件，也会错贴真货。贴标距离、遮挡、空击扣血和结算走同一套房主判定。AI 由房主电脑运行。

联机回归与练习房测试分别使用 `qa/play_room.ps1` 和 `qa/test_practice.ps1`。后者可加 `-PackageDir <解压目录> -Graphics`，从解压包复查大厅、首轮两种身份、四轮返回大厅、满房和双进程人机混合房。[大厅画面](../../../work/department_store/qa/practice09_release/lobby.jpg) · [练习房测试入口](../../../work/department_store/qa/test_practice.ps1)

从 09 解压包启动的房主在首轮当抓捕者时，两名 AI 在准备期走到三楼，分别混入修配区窗边的盆栽和手推车。下一轮 AI 抓捕者成功抓齐两名藏方，整场四轮后返回大厅。16 人测试抽出 4 抓 12 躲，其中 11 名 AI 藏方都落在同款真货旁的空位。另从同一台 Windows 电脑启动两个独立客户端组成两名真人席位加一名 AI 的房间，客端收到了 AI 的角色快照，两端的货位清单和结算一致。[单人四轮记录](../../../work/department_store/qa/practice09_release/hunt.json) · [满房记录](../../../work/department_store/qa/practice09_release/full.json) · [混合房客端](../../../work/department_store/qa/practice09_release/guest.json)

早期测试中，抓方能在值班室里贴标，却走不出 90 厘米宽的门。将门洞中心和门内外走道连入寻路图后，首轮当藏方的复测记录到 AI 抓捕者离开起点超过 50 米。试玩 09 压缩包 SHA-256 为 `3f3a332d69efecabc5b0b465880b253763951e683d0c68772f2c128a89361bab`。[窄门修复前](../../../work/department_store/qa/practice09_hide1/hide.json) · [试玩包复测](../../../work/department_store/qa/practice09_release/hide.json)

另在这台电脑上用同一份解压包开了三个独立进程，不加 AI。四轮三端陈设与结算相同，分别跑到了抓齐、空击出局和时间到的结局。[三端逐轮对照](../../../work/department_store/qa/humans09_release/comparison.json)

## 试玩 08 · 三楼柜组与三种新伪装

[Windows x64 试玩 08 历史包](../../../outputs/山城百货-局域网试玩-08.zip)

钟表区在挂钟墙和修配台前增加了玻璃座钟柜、两座落地钟、表带样板和机芯图。书刊区有两张面向过道的画报矮台、明信片旋转架和还书车。箱包部围绕阶梯展台安排了行李台秤、硬壳木箱、帽盒、旅行海报和两架带接水盘的晴雨伞。画报封面、柜组海报和台秤刻度由本项目绘制，使用项目已有的 Noto 字体。[三楼六张实景](../../../work/department_store/qa/market08_final/departments.jpg) · [原版印刷图案](../../../work/department_store/source/make_market_prints.py)

| 新伪装 | 可混入的位置 | 走到那里怎样摆 |
| --- | --- | --- |
| 硬壳旅行箱 | 中央、窗边两座箱包展台，合计 8 个候选位 | 从低台靠过道的一边跳上去，让搭扣和相邻箱子的朝向相称 |
| 一摞《山城画报》 | 文学书刊架和窗边画报架前的矮台，合计 8 个候选位 | 平放在架前的上新区，封面与同款画报相同，可转向或补画 |
| 收拢的晴雨伞 | 晴雨伞柜、旅行部补货架，合计 10 个候选位 | 从开口一侧进架，把伞尖落在接水盘内，伞身靠在黄铜托齿之间 |

六组新货位随房主的当轮陈设同步。每种伪装每轮至少有一组同款真货与空位并存，相邻两轮每个品类都至少有一组改变占位。512 个种子和 48 次连续换轮通过复核。26 个新增候选位置逐一用对应变身实走，均能从过道进入、落位、补画、被抓捕者从可站立的位置瞄到，再起身退出。两套全店布局的双向路线及 15 种变物在两座楼梯的往返都已走通。[逐位置实走](../../../work/department_store/qa/market08_final/article_positions.json) · [轮换记录](../../../work/department_store/qa/market08_final/density.json) · [上下楼记录](../../../work/department_store/qa/market08_candidate/stairs/prop_stairs.json)

**抓捕者实走两轮。** 从 Windows 试玩包解压后的三个独立进程开房。为了覆盖新增外形，巡场测试指定了两轮要看的物品。两名藏方均从正常的一楼出生点出发，用游戏移动、跳跃和落位操作上三楼。抓捕者先沿主梯上楼，第二轮改走后勤梯，反向巡过相同的八处柜组。每个藏方都在 35 秒内落稳，三端的实际陈设一致。逐张检查了玩家在镜头里、视线能直达其模型，并保留了带正常准星的原始画面。[第一轮八个机位](../../../work/department_store/qa/market08_final/hunt_1.jpg) · [第二轮八个机位](../../../work/department_store/qa/market08_final/hunt_2.jpg) · [位置、时间与同步记录](../../../work/department_store/qa/market08_final/patrol_check.json)

第一轮，窗边两摞画报里有一名玩家；另一人在阶梯展台上靠着两只真箱子。第二轮，同一座展台多了一只真箱子，柜上四只箱子都摆得下；有一个箱子背面朝过道，翻面本身不能用来断定真假。雨伞的弯柄和挂牌比较醒目，但另外两把同款真伞也有这些细节。这是两轮实机观察，尚未测量真人辨认率。另用普通随机抽签模式完成了一场四轮，覆盖抓齐、空击出局和超时三种结算。[普通对局四轮记录](../../../work/department_store/qa/market08_match/comparison.json)

## 试玩 07 · 三层百货与每轮变化的空位

从主梯上三楼先到钟表修配区，沿途有挂钟、修配台、取件格，再往里是文具书刊、阅览桌、旅行箱和晴雨伞展台，另一头可从后勤梯下楼。窗边留给盆栽，桌边留给矮凳，打包桌旁能放纸箱。一楼补了线轴架和包装纸卷，二楼有报刊架和阅览板。修配单、桌脚磨痕和打包纸边按用途放在各自的柜组附近。[三层实机场景](../../../work/department_store/qa/market07_accepted/departments.jpg)

房主分别为 **8 张柜台、11 组货架、10 组桌边、6 组窗边、13 组后勤陈设** 抽取数量、实物和位置。每一类在同一轮都有满摆区，也有留两三个空位的区。每种变物至少有一处能插到真货旁边。相邻两轮在每一类中至少有一半货组改变占位组合。房主一起同步物件的显示和碰撞，玩家可以真正走进抽空的位置。抽查 512 个种子和 48 次连续换轮，八张玻璃柜合计出现满柜 1,075 次、空一格 849 次、空两格 1,059 次、空三格 1,113 次。[密度与逐轮变化记录](../../../work/department_store/qa/market07_candidate/density.json)

### 从抓捕者眼里看

最终压缩包在本机开三个独立进程，两轮都是一抓两躲。准备期由测试脚本把两名藏方布置到当轮有真货的合法空位，通过正式落位判定。搜方开门后用普通移动输入巡场，路线固定，按柜组取景。实机画面保留正常准星和技能提示，玩家位置另存供复盘。第一轮看了八张柜台和三组货架，第二轮从值班室沿主梯上三楼，看了八处修配台、阅览桌凳、窗边和打包台。另用同一试玩包完成四轮正常规则回归，三端每轮的实物位置、朝向、显隐、碰撞层和结算相同。[一楼巡场原图拼页](../../../work/department_store/qa/market07_accepted/hunt_1.jpg) · [三楼巡场原图拼页](../../../work/department_store/qa/market07_accepted/hunt_2.jpg) · [答案及三端比对](../../../work/department_store/qa/market07_accepted/patrol_check.json) · [四轮结算](../../../work/department_store/qa/market07_verified_room/comparison.json)

第一轮，搪瓷盆和饼干盒分别混入柜面与糕点架。相邻的纯陈设柜天然就会出现两件或四件，件数无法指出哪一件是玩家。第二轮，玩家混入三楼阅览桌前的凳列和箱包部窗边的花盆。帧中没有玩家专属轮廓、姓名或标色；窗边的侧光仍会让其中一盆先被注意到，桌边的间距从斜面也看得清。这是两轮实机画面复盘。真人熟图后的辨认率尚未测量。

### 通行与藏点

两套预览中分别有 76、59 个实际空位。逐点使用对应物件从过道靠近、走或跳入、落位、由抓捕者可站立的位置射线检查、补画和退出。两套都正反走过两座室内楼梯和三楼环线。另检查 3,040 个候选摆位及朝向、26 段预留过道。早期报刊架遮住续水台、铁盒在梯口细缝卡住的记录保留在各次试走中。最终包中 12 种物件分别走完两部楼梯的上行和下行。从出生点到三楼，铁盒到修配台落位 17.2 秒，矮凳到阅览桌边约 20.4 秒。[候选摆位与过道](../../../work/department_store/qa/market07_candidate/clearance.json) · [空位 A](../../../work/department_store/qa/market07_accepted/landingsA/landings.json) · [空位 B](../../../work/department_store/qa/market07_accepted/landingsB/landings.json) · [物件上下楼](../../../work/department_store/qa/market07_accepted/stairs/prop_stairs.json) · [准备期路线 A](../../../work/department_store/qa/market07_accepted/timedA/from_entrance.json) · [准备期路线 B](../../../work/department_store/qa/market07_accepted/timedB/from_entrance.json)

## 试玩 06 · 给躲藏者留一件货的位置

试玩 05 只有周转筐、木矮凳、方保温箱三种玩家外形。盆栽和立式告示牌已经出现在店里，当时只作陈设。日杂架原来用一整块碰撞体占满各层，靠墙货架也用一整块碰撞体封住了架内。试玩 06 给这些货架分别制作架板、立柱和实物碰撞，留下从正面能进去的空档。[旧版试玩](../../../outputs/山城百货-局域网试玩-05.zip)

| 抽到的物品 | 去哪里能摆得自然 |
| --- | --- |
| 周转筐 | 一楼日杂壁架下层、收货分拣矮架、卖筐的玻璃柜 |
| 搪瓷脸盆 | 一楼搪瓷壁架、日杂矮架、卖脸盆的玻璃柜 |
| 铁皮饼干盒 | 一楼糕点架与罐盒柜、二楼茶点边柜 |
| 方保温箱 | 一楼冷货箱列、东收货高架的底托 |
| 封口纸箱 | 一楼西收货高架底托、二楼交接桌旁 |
| 两轮手推车 | 一楼磅秤旁、二楼交接桌侧的停车位 |
| 木矮凳 | 一楼试衣人台旁、二楼茶桌或西卡座外侧 |
| 竹编提篮 | 一楼日用架的矮层、二楼茶庄礼品架 |
| 暖水瓶 | 二楼开水间备品架、候座旁的续水台 |
| 盆栽万年青 | 一楼进门的窗边、二楼候座和茶窗 |
| 脚踏垃圾桶 | 一楼包货台和收货清扫处、二楼开水间的回收台旁 |
| 折叠告示牌 | 一楼玻璃柜端头、二楼挑廊的通道侧边 |

七组营业架和边柜改成疏密有别的陈列，一侧较低，另一侧保留叠放的存货。三组靠墙架下层给小件留格，两座高架的底托给整箱留位。八张玻璃柜各有四个柜面位置，每轮摆三组同类货，藏方可以踩备货踏板跳进余下的位置。两层另外增加包货台、浇水壶、清扫具、收货单和候座续水台。位置由房主统一下发，玩家仍可在全店自由选择合法藏点。

![同一抓捕者视角，左边是空位，右边是躲藏者落位后](disguise-openings.jpg)

每套各验证 35 个空位，其中 12 个在货架和底托、8 个在玻璃柜面、15 个在营业及服务设施旁。两组预览种子和另外六个种子共完成 280 次验证。每次让正常大小的对应物品从近处过道走或跳入，调用房间的落位、补画和起身操作，再回到过道。抓捕者站立胶囊能放进观察位置，从眼高发出的贴标判定射线先碰到藏方。两条额外路线从默认藏方出生点连续行走，饼干盒落在糕点架需 7.9～8.2 秒，手推车经后勤梯上二楼需 21.2～21.6 秒。[展销藏点](../../../work/department_store/qa/disguise_spots_A/landings.json) · [补货藏点](../../../work/department_store/qa/disguise_spots_B/landings.json) · [额外种子](../../../work/department_store/qa/disguise_other_seeds) · [从出生点出发](../../../work/department_store/qa/disguise_entrance_B/from_entrance.json)

两种预览中的柜间通道和后勤楼梯均完成全楼往返，21 段预留通道通过碰撞复核。Windows 包解压后，以两套摆法各重复 35 次落位检查，并对照了共 84 张空位及落位画面。[全楼走查](../../../work/department_store/qa/disguise_store_A/walk/walk.json) · [货位净空](../../../work/department_store/qa/disguise_fit04/clearance.json) · [成包实机对照](../../../work/department_store/qa/disguise_package_spots/comparison.json)

在同一台电脑上用解压包启动三个独立游戏进程，以三倍模拟速度打完四轮。各轮均为一抓两躲，三端的全店陈设及新增同款实物位置、朝向一致。四轮覆盖藏方全部被捕、抓捕者空击出局及超时结算。[三人四轮记录](../../../work/department_store/qa/disguise_package_room/comparison.json)

## 试玩 05 · 布匹柜、家电展台与收货区

布匹柜有裁布桌、木尺、布样抽屉和直立布卷架。电视展台旁的两台台扇和两部手提收音机各用一张试机台。收货区以原有两座高架为中心，配笼车、封箱货垛、半开箱托盘和带验货板夹的移动货架。十五组陈设由房主统一摆放。单人漫游按 1 或 2 可以在同一机位切换。[一楼建模源](../../../work/department_store/source/floor_stock.py) · [试玩 04 历史包](../../../outputs/山城百货-局域网试玩-04.zip)

| 摆法 | 营业厅 | 收货区 |
| --- | --- | --- |
| 1 · 开柜展销 | 裁布桌朝向柜前，布卷停在柜端。台扇与收音机沿电视展台并排陈列 | 东西两架各配一辆笼车。西架旁核单，东架前开箱 |
| 2 · 集中补货 | 裁布桌转到柜端，布卷和布样移到柜前。台扇转到电视展台端头，柜前补进整箱电器 | 两辆笼车并到西架，待拆箱靠侧边。移动验货架移到东架 |

![一楼两套摆法在四个相同机位的实景](ground-stock-plans.jpg)

两套摆法分别完成 46 项玩家控制器与场景检查。实走覆盖三条玻璃柜间横道、两辆笼车的装卸面，以及从收货区到后勤梯二楼出口的往返。距地半米的两个截面，布匹柜前净宽分别为 1.54 和 1.60 米，家电展台前为 1.71 和 1.73 米。全图 21 段预留通道和 3,448 种候选姿态的碰撞复核通过。[展销走查](../../../work/department_store/qa/floor_sales_release_A/walk/walk.json) · [补货走查](../../../work/department_store/qa/floor_sales_release_B/walk/walk.json) · [货位净空](../../../work/department_store/qa/floor_stock_final_fit/clearance.json)

Windows 包解压后，本机三个独立游戏进程完成首轮抓捕和结算，再进入第二轮。首轮集中补货，次轮开柜展销，三端的一楼十五组物件及全店陈设的位置、朝向逐轮一致。包内漫游的两套摆法也分别复拍了四个机位。[三端核对](../../../work/department_store/qa/floor_stock_package_room/comparison.json) · [成包画面对照](../../../work/department_store/qa/floor_stock_package_views/pixels.json) · [改动前同机位](../../../work/department_store/qa/floor_04_reference/views)

## 试玩 04 · 二楼茶庄与临窗卡座

茶庄长柜背后增加了整面茶饼样柜。往西走到窗边，双眼茶炉上坐着铜壶和白铁壶。东侧卡座前增加了圆窗形博古架和双层玻璃茶点柜。三组原有卡座各补一套奉茶盘、壶、盖碗和暖水瓶。新摆的四张茶桌、八把竹椅、一副双瓶提架和一辆收盏车随每轮一起换位。

| 摆法 | 西侧茶庄 | 东侧临窗卡座 |
| --- | --- | --- |
| 分桌品茶 · 漫游按 1 | 一桌靠长柜试茶，另一桌贴近西卡座。双瓶提架放在卡座旁 | 两桌分开，各用两把面对面的竹椅。收盏车停在博古架与茶点柜之间 |
| 拼桌茶叙 · 漫游按 2 | 两张桌拼成长桌，两把椅子留在桌端，两把靠柜。暖瓶移到桌端续水 | 两桌在两组卡座前拼合，四把椅子分列长边。收盏车停在桌头 |

单人漫游可以停在原地按 1、2 对照。联机首轮随机选一套，后续每轮换到另一套，其他区域照常抽位。房主将整组家具的位置和朝向发给所有客户端，桌上的茶具与桌面一起移动。[陈设制作源](../../../work/department_store/source/tea_service.py) · [试玩 03 历史包](../../../outputs/山城百货-局域网试玩-03.zip)

![二楼茶庄与临窗卡座的两套摆法，左右分别为分桌和拼桌的 Godot 实机图](tea-service-plans.jpg)

两套摆法各用玩家控制器完成 38 项走查，往返经过柜后取茶口、西侧炉台、卡座旁的通道、茶点柜、桌端和楼梯。分桌时西、东两区两张桌子的中心分别相距 4.64 米和 4.70 米，拼桌后均为 1.17 米，桌边相隔约 1 厘米。两套中八把竹椅均朝向各自茶桌。全图 108 组可变陈设、3,500 种候选姿态和 14 段预留通道的碰撞检查通过。[分桌走查](../../../work/department_store/qa/tea_release_split/walk/walk.json) · [拼桌走查](../../../work/department_store/qa/tea_release_joined/walk/walk.json) · [货位与通道](../../../work/department_store/qa/tea_final_slots/clearance.json) · [更新前同机位](../../../work/department_store/qa/tea_03_baseline/views)

Windows 包解压后已启动单人漫游。本机三个独立进程完成了一轮抓捕、结算和下一轮重抽，首轮分桌、次轮拼桌，三端的实际陈设坐标和朝向一致。压缩包大小为 128,823,176 字节，SHA-256 为 `062a566e2d5d90c4e47f68fb6d83258759bc1690b618603af69e47b97faaf6a0`。[成包三端核对](../../../work/department_store/qa/tea_package_room/comparison.json) · [成包茶区八机位对照](../../../work/department_store/qa/tea_package_views/pixels.json)

## 试玩 03 · 大件柜组进店

从低街门进去，沿街橱窗里摆着两台脚踏缝纫机。柜台上方有「针织百货」和「搪瓷日用」木顶架，往厅内走是挂有整幅布样的双面布匹柜、试衣人台和三台显像管电视。门厅寄存柜有三排柜门。后勤梯旁的两座三层高架用来存整托货，两辆铁笼车每轮从三个停车位里抽位置。

二楼西挑廊摆了五米多长的茶庄柜台，东窗和西挑廊共设三组面对面卡座。茶室里用落地木格隔扇分桌，后墙是带抽屉和拱形柜楣的茶叶柜。开水间加了一台落地开水炉，后场收起的折叠桌竖放在运输架上。两层共新增 21 组大型陈设，其中两辆笼车随房主分配，全图共 94 组可变陈设。

![试玩 02 和 03 在相同机位、相同陈设种子下的店内实景](large-fittings.jpg)

新作的货柜、设备和布纹使用本项目的建模和绘制脚本。Blender 里的「11 Sales furniture and service bays」集合收纳本次家具和柜面招牌。[可编辑场景](../../../work/department_store/source/store.blend) · [家具建模源](../../../work/department_store/source/large_fixtures.py) · [试玩 02 原包](../../../outputs/山城百货-局域网试玩-02.zip)

首摆时缝纫机地台压进了柜端通道，向窗边移了 18 厘米。实走又发现后勤梯侧的笼车卡住转角，已移开停车位并将储架向室内收进 62 厘米。种子 1205 和 1210 最终各通过 32 项走查，包含柜岛前后、卡座之间、茶柜旁以及绕货架回楼梯的路线。固定大件与 94 组随机陈设按 3,472 个候选姿态检查，9 段预留通道均无碰撞冲突。[首次通道测量](../../../work/department_store/qa/large_fitting_clearance_trial/slot_clearance.json) · [受阻的试走](../../../work/department_store/qa/large_final_1205/walk/walk.json) · [1205 复走](../../../work/department_store/qa/large_release_1205/walk/walk.json) · [1210 复走](../../../work/department_store/qa/large_release_1210/walk/walk.json) · [货位检查](../../../work/department_store/qa/large_release_1205/slot_clearance.json)

Windows 包解压后已进入单人漫游。包内与工程使用同一种子复拍 33 个机位，24 张图逐字节一致，另外 9 张的逐通道平均绝对差均小于 0.33 个灰阶。另在本机用三个游戏进程完成了抓捕、结算和第二轮重抽，两轮的陈设坐标及朝向均逐端一致。包大小为 126,601,755 字节，SHA-256 为 `1d9971edb6615286db7e3f0f97bec45ff1471de5c3959b6d45e239bcbb7cb9a5`。[打包渲染对照](../../../work/department_store/qa/large_release_package_views/pixel_comparison.json) · [三端核对记录](../../../work/department_store/qa/large_release_room/comparison.json)

## 试玩 02 · 打烊前的店面

解压后双击「单人漫游」可独自走两层。低街门口有用旧的棕垫，雨伞架前的鞋印随步子逐渐变淡。日杂柜底积灰，柜脚旁能找到换下来的价签。往收货区走，磅秤台上搁着一筐待验的青菜，外叶散在桌脚边。转到包装台，拆过的纸板、验收联和剪断的打包带就落在车辙旁边。

二楼茶座有人看过晚报、嗑过瓜子，桌面留着杯圈，凳子下有拖擦印。开水间的抹布搭在台沿，水桶收在台下，水点从杯池前一路延到地漏。店内的旧痕迹属于建筑背景，三人共用同一张地图。周转筐、矮凳等 92 组陈设照常每轮换位。

![两层店面六处使用痕迹，均摄于种子 1205 的 Godot 玩家视角](daily-use.jpg)

菜叶、票据、鞋底纹和水渍由项目内脚本绘制。报纸翘角和叶片弯曲由网格表达。报头与票据使用随包署名的 Noto Sans CJK SC 字体。[图集绘制脚本](../../../work/department_store/source/make_trace_atlas.py) · [场景摆放源](../../../work/department_store/source/build_traces.py) · [更新前同机位](../../../work/department_store/qa/use_before/views) · [更新后同机位](../../../work/department_store/qa/use_final_1205/views)

两套陈设各通过 28 项原生走查，8 段预留通道在 3,460 个候选摆放姿态下均未发现碰撞冲突。Windows 压缩包解压后已启动单人漫游，并在本机用三个独立游戏进程完成第一轮抓捕、结算和第二轮抽签，逐端比对的两轮陈设均一致。压缩包为 124,456,973 字节，SHA-256 为 `b8c34729f2292d1e81b80ef5f62f9462d81f7da4d4667b4008b7101d87915f6e`。[走查 A](../../../work/department_store/qa/use_final_1205/walk/walk.json) · [走查 B](../../../work/department_store/qa/use_final_1210/walk/walk.json) · [通道检查](../../../work/department_store/qa/use_final_1205/slot_clearance.json) · [成包三端对照](../../../work/department_store/qa/use_package_room/comparison.json)

## 三个人怎么进

1. 三台 Windows 电脑使用同一份试玩包，各自解压到普通文件夹，双击「开始游戏」。本地工作区也可以直接启动「联机山城百货」。
2. 一人填昵称，点「创建房间」，把房间界面显示的同一局域网 IPv4 地址告诉另外两人。两人分别填自己的昵称和房主地址，点「加入房间」。`127.0.0.1` 用于同一台机器多开。默认通信端口为 UDP 24735。
3. 名单到三人后房主可点「开始对局」。客户端会先确认地图指纹并应用房主下发的最终陈设，再开始计时。中途加入的人先观战，下一轮参与抽签；人数跌破三人会作废进行中的回合。

![三人房间、物品视角、抓捕与本轮揭晓](lan-round.jpg)

## 一轮怎么玩

| 时刻 | 躲藏方 | 抓捕方 |
| --- | --- | --- |
| 开局 35 秒 | 三张卡选物。WASD 移动，鼠标环顾，空格跳上陈列面，R 转向，E 落位或起身。伪装师小人落位后可按 P 画身体 | 关在值班室里，现场画面遮住，移动和贴标锁定 |
| 常规搜捕 150 秒 | 初始 60 血，可以带着伪装换位置。中两张价签出局并观战 | 初始 100 血。左键贴标，距离 15 米，间隔 1 秒。命中扣对方 30 血；打空或打到真货、墙、队友，自己扣 10 血 |
| 最后 30 秒 | 广播一名存活躲藏者的楼层。时间到仍有人存活即获胜 | 可以按住左键，每 0.5 秒发一次。此时打空不扣血 |
| 揭晓 10 秒 | 全部藏方被抓，抓捕方提前胜；抓捕方全部空击出局，躲藏方提前胜 | 三端显示同一份表现分、胜方分和累计分，并重建本轮伪装近景及命中视角。无人命中时显示藏点附近的参考视角 |

伪装师按 **F** 变为五分之一小人，落位后按 **P** 可选底色并在身体上画最多 48 笔。逃生专家按 **F** 使用每轮一次的瞬移，只有落点附近 50 米内没有存活抓捕者时才消耗次数。队友可以在旁。抓捕者的「杀意感知」从搜捕第 10 秒起每 10 秒给一次最近藏方的粗略方向。所有人的笔迹、血量、得分和胜负以房主确认结果为准。

每轮表现分最高 60 分，胜方另得 40 分。命中一次得 10 分，抓获时另有 10 分由对目标造成伤害的人分摊。藏方按搜捕开始后每活满 30 秒得 10 分，抓捕者全部出局时仍存活的藏方补足 60 分。四轮后显示累计总分并返回房间，可再次开局。

## 商场补了什么

按完整的一件货品、茶具或可拿起的备品计数。旧版八组柜列的柜内共 246 件、柜面 27 件、墙架 45 件、收货纸箱 9 件、茶桌用品 16 件、茶柜杯具 18 件、洗涤间杯具 15 件，合计 376 件。本次新增 680 件，同口径合计 **1,056 件，为原来的 2.81 倍**。货架、桌车、板条、箱盖、标签和材质面均未拆作额外件数。[新增件数逐处清单](../../../work/department_store/source/stock_count.json) · [原版柜内审看](STOCK.md)

一楼增加日化、茶点、搪瓷三组货架，收货区增加分拣架、两处来货托盘、四只保温箱和包装台。蓝筐成组落在柜端附近，给伪装玩家留了能混进去的空位。二楼加了茶水服务柜、毛巾和备用杯架、收杯车、备茶车、靠墙竹筐。低街和高街门内都有雨伞架，等候凳上摆有报纸。92 组可变陈设每轮按种子分配货位，其余真货随同一版本的场景加载。[两层可编辑源](../../../work/department_store/source/store.blend)

![补货后的营业厅、收货架与茶水备品](lan-stock.jpg)

## 实测范围

- 在同一台 Windows 电脑上，从试玩压缩包解出的程序和游戏数据启动三个独立进程，通过 ENet / UDP 回环地址开房。按正常时钟走完布置、变物移动与落位、补画、贴标、结算和第二轮重抽。三端对比了每组陈设在场景中的实际坐标与朝向、完整货位清单、笔迹计数及每个人的结算。跨三台实体电脑的局域网连接仍待实测。[三端对照](../../../work/department_store/qa/lan_release01/comparison.json) · [试玩包实机画面](../../../work/department_store/qa/lan_release01)
- 另用加速时钟跑完四轮，分别覆盖抓齐两人、常规十次空击出局、最后 30 秒空击不掉血以及时间到藏方胜。每个进程独立保存了当轮的身份、职业、种子、生命和计分。几何验证还覆盖收货隔墙挡住贴标、冷却内连点只算一次、准备期贴标无效、有队友时的 49/50/51 米瞬移边界和无可用落点时保留次数。[四轮逐端复核](../../../work/department_store/qa/lan_release_clock/comparison.json) · [独立规则复测](../../../work/department_store/qa/lan_floor_1205/round_rules.json)
- 两套补货后的种子分别正反走完每向 35 个路线点，再穿过柜端、收货区和二楼茶座。复核 3,460 种候选位置与朝向，8 段预留通道未发现超过 4 毫米的碰撞盒侵入。原收货区墙端的横移检查也通过。[种子 1205](../../../work/department_store/qa/lan_floor_1205/walk/walk.json) · [种子 1210](../../../work/department_store/qa/lan_floor_1210/walk/walk.json) · [逐货位检查](../../../work/department_store/qa/lan_floor_1205/slot_clearance.json)

工作区的默认 Godot 场景已改为房间入口，原「漫游山城百货」仍直接进入单人场景。试玩包内含 Godot 4.6.3 Windows x64 程序、已导入的 PCK、启动脚本及许可文件。打包与测试入口见[构建脚本](../../../work/department_store/build_lan.ps1)、[三进程试玩脚本](../../../work/department_store/qa/play_room.ps1)和[结果对照脚本](../../../work/department_store/qa/compare_room.py)。

另一次三进程试走中，一人离开后回合中止，留房两人回到等候界面。第三人重新加入，房主重新开局，三人复核得到了相同的货位坐标摘要。[重连记录](../../../work/department_store/qa/lan_disconnect01)

试玩 01 的历史压缩包为 118,948,721 字节，SHA-256 为 `783c747f7323b22c4d69e14bc478292abddceb69a2b989c127333ff7bc7da00b`。[历史包](../../../outputs/山城百货-局域网试玩-01.zip)
