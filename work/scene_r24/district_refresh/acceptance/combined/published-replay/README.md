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
