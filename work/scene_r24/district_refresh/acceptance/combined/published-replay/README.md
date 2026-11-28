# 修车铺试玩与南线两版复跑

在两个独立 Git 检出上运行正常首班场景，分别读取制作前的 `cb36b07c1128acdd871923610bf6704c6ac5d57a` 和公开验收版 `6c81955e9eacc35396fcdef726abf36ec0757817`。两版使用 Godot 4.6.3、同一份原始 `district_500/routes.gd`、60 固定帧率和各自的新存档目录。每次指定 `CQ_ROUTE=south`，保留车辆控制器、原采点和输入。父版直接加载自己的场景脚本及资产。

| 历史路线 | 制作前抵达点 | 发布版抵达点 | 发布版停点 E、N（米） | 两次停点差（毫米） |
|---|---:|---:|---|---:|
| 步行去程 | 5/6 | 5/6 | 66.21，-136.20 | 0.12 |
| 骑行去程 | 5/6 | 5/6 | 65.83，-136.21 | 0.92 |
| 步行返程 | 0/6 | 0/6 | 98.12，-126.57 | 0.00 |
| 骑行返程 | 0/6 | 0/6 | 98.54，-126.45 | 2.80 |

四项在两版的相同区段停止，最大停点差 2.80 毫米。骑行去程最后一次接触在原地表与既有滨江裙房之间变化，两版仍停在同一处。原完整矩阵通过 16/20。玩家可从南区路西端接回原车道，或在东端经 176968735、1189963552 分别接入 176034697。三个接头都有独立的去回实骑记录。[两版原始数据](comparison.json) · [制作前轨迹](south-production-parent.json) · [发布版轨迹](south-release.json) · [三个可用接头](../southern-mapped-join-rides.json)

在公开验收版另从街入铺，用 E 将胎压充到 2.4 bar。玩家抵达工具斜近景后进院并回到同一街边，13 项通过。Blender 4.3.2 重开五个工作台与工具网格。Godot 对 12 个材质表面实测均有 UV、色图、法线和粗糙度。正常试玩窗口使用 X11、800×450、OpenGL Compatibility 和 Mesa llvmpipe。[正常交互实走](repair.json) · [试玩窗口原图](repair-play.png) · [改前、改后同眼与工具斜近景](../../south/repair-evidence/README.md)

两个检出复用了已校验的 LFS 文件与 Godot 导入缓存。第一次只复用 `.godot/imported` 时，GLB 自动拆出的外部纹理缺失，场景装配失败。补入对应已发布模型的纹理及导入映射后重新启动。[首次装配失败日志](first-incomplete-import.log) · [云端实测目录与数据指纹](comparison.json)

## 在检出中复跑同一南线

分别在上面两个提交准备好 Godot 项目和导入缓存后，在仓库根目录执行。每次给 QA 一个新目录。原路线会把走、骑和去、回四项都写入 `routes.json`，遇到停点后退出码为 1。

```sh
qa=$(mktemp -d)
CQ_QA_DIR="$qa" CQ_ROUTE=south XDG_DATA_HOME="$qa/data" XDG_CONFIG_HOME="$qa/config" \
  godot --headless --path work/project/chongqing_godot_v05 --fixed-fps 60 \
  --script "$PWD/work/scene_r24/district_500/routes.gd" -- --day-one-test --qa-still-frames
```

## 在修车台发布版复走全区接头

在 `6c81955e` 的正常首班场景读到南片 GLB 的 SHA-256 为 `350a108db0c7ab777f6a56ec6f444ff5b247642c3f58a3ac28e104efacbd60c5`。18 条公共路线去回 36/36，95 项检查通过，各线折返点两程间传送数为零。西片原 8 线都可往返。34 从街肩进马蹄街走了 11.95 米，原路回街 11.99 米。

同次修车实走中，玩家抵达工具斜近景的脚点距新台面平面边缘 0.881 米，距最近柱脚包边 1.174 米。扣除站立胶囊 0.30 米半径，净距分别为 0.581 米和 0.874 米。玩家由街口走 14.88 米到打气处，按 E 充到 2.4 bar。从服务点去看工具 2.56 米、回 2.61 米，再进后院 12.87 米、回同一街口 28.10 米。工作台、台钳和三件手工具在 Blender 4.3.2 重开时都带 UV。运行中的 12 个表面均查到色图、法线和粗糙度。[本次净距、逐线结果和游戏窗口](release-checks.json) · [命令、日志和轨迹](release-run.tar.gz)

正常试玩打开在工具斜近景，X11 窗口为 800×450。此次从窗口读取的 PNG 与上次公开原图的 SHA-256 相同。软件后端为 Mesa llvmpipe，音频回落到 Dummy。本次打气、历史南线两版和三个现有接头的原始 JSON 也分别重现了已公开文件的完整字节，复跑记录列出了对应路径和 SHA-256。[正常玩家窗口原图](repair-play.png)

首次联合步测漏传 `--qa-dir`，18 条线走完后写 JSON 失败。原日志在压缩包的 `registered-walks-missing-qa-argument` 中。下列命令将输出写入新建的两个目录。

从仓库根目录运行，使用 Godot 4.6.3。18 条步行线读取本次实跑的登记点。每条到终点后由同一个角色原地转身。骑行另从南区路三个接头各自的真实车面起步。[步行采点](registered-walk-plan.json)

```bash
scene="$PWD/work/scene_r24"
project="$PWD/work/project/chongqing_godot_v05"
survey="$scene/district_refresh/acceptance"
plan="$survey/combined/published-replay/registered-walk-plan.json"
qa=$(mktemp -d)
mkdir -p "$qa/walks" "$qa/rides"

CQ_QA_DIR="$qa/walks" XDG_DATA_HOME="$qa/walks/data" XDG_CONFIG_HOME="$qa/walks/config" \
  godot --headless --fixed-fps 60 --path "$project" --script "$survey/verify.gd" \
  -- --day-one-test --qa-still-frames --explore-500 "--qa-dir=$qa/walks" "--acceptance-routes=$plan"

CQ_QA_DIR="$qa/rides" XDG_DATA_HOME="$qa/rides/data" XDG_CONFIG_HOME="$qa/rides/config" \
  godot --headless --fixed-fps 60 --path "$project" \
  --script "$scene/district_refresh/street_groups/nanqu_rail_grade/through_joins.gd" \
  -- --day-one-test --qa-still-frames --explore-500 "--qa-dir=$qa/rides"
```
