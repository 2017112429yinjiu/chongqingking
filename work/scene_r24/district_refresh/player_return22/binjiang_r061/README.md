# 04 格长江滨江路 R061

本批以 2020 年 4 月 27 日三处街眼、相邻街眼的桥间开口和开放道路拓扑区分江侧上层车道、下方装卸街及北侧已有绿墩桥。三处街眼配准至项目 way 734116601，平面残差小于 0.006 米。原记录的 Z 同为 1.8，无法确定绝对路面高程。游戏按西端原车面及上下层通行净空接坡。现场照片仅供观察，公共资源内的铺装、桥缘、蓝白钢管及结构由制作源生成。开放道路与 OSM 许可见 [坐标及来源](map-registration.json)，三台相机见 [登记眼](stations.json)。

## v1 检查点 · 下层实骑未通过

父版为 b7a11076。上层去、回均走过全部 82 个目标，实骑 295.10 和 295.14 米，离地均为零。下层去程只到 1/61，行驶 6.93 米，有 54 个离地帧。回程到 61/61，行驶 168.61 米，有 18 个离地帧。v1 独立检查点用于复现以上失败。[实骑原始轨迹](evidence/v1-failed/r061-rides.json) · [下层实走](evidence/v1-failed/lower-walk.json) · [父版三机位](evidence/parent-b7a11076) · [v1 同矩阵](evidence/v1-failed/native-registered-v1) · [上层同平面站位](evidence/v1-failed/native-upper-v1) · [剖面与引擎原始输出](evidence/v1-failed/raw-runs.zip)

## 西端接坡

在 v1 同车输入的第 137 个物理帧，车身位于 E57.296、N−185.625、H−5.609。前缘两次撞到 `COL_R061_LoadingStreet` 位于 E58.000、N−185.578、H−5.464 的坡面，法线上分量约 0.469。下方仍有旧地形。轮迹断面 E58.000、N−185.661 的铺面比原有效地面高 0.23853 米，旁边还有较高的既有道路。回程第一次离地位于 E59.077、N−185.807。

新版按轮迹下的原实体接坡，两端各用 15 米渐接，横断面加密到两轮经过的宽度。西端铺面起点低于原街面 0.012 米，E59.2 处平顺高出 0.01432 米。车身、碰撞控制器、路点平面位置和测试输入保持相同。原分格包重新烘焙，855 个解压成员的内容哈希全部一致。较长的铺面由正常场景直接加载。[轮迹断面、同机位新旧图和原始轨迹](evidence/accepted) · [可复现的失败检查点](https://github.com/2017112429yinjiu/chongqingking/tree/5642db30d8800c6f036b7cd98f5ebeed75947069/work/scene_r24/district_refresh/player_return22/binjiang_r061)

## 重建和试玩

使用 Blender 4.3.2、Godot 4.6.3 及原项目已登记的纹理。下列命令从仓库根目录执行，Godot 编辑器导入后，每项巡检使用独立的空输出目录。正常游戏读取随版本提交的 25 格分格包。

```bash
s=work/scene_r24/district_refresh/player_return22/binjiang_r061
j=work/project/chongqing_godot_v05
out=$(mktemp -d)
blender -b --factory-startup --python-exit-code 2 -P "$s/build.py" -- "$out"
python "$s/bank.py" "$out"
cp "$out/acceptance-r061.blend" "$s/"
cp "$out/upper-stations.json" "$s/"
cp "$out/acceptance-r061.glb" "$out/acceptance-r061.json" "$out/r061-bank.glb" "$j/assets/district_500/"
blender -b "$s/acceptance-r061.blend" --python-exit-code 2 -P "$s/reopen.py" -- "$out/reopen"
godot --headless --editor --path "$j" --import
export CQ_QA_DIR=$(mktemp -d)
godot --path "$j" --headless --fixed-fps 60 --script "$PWD/$s/rides.gd" -- --explore-500 --day-one-test --qa-still-frames
export CQ_QA_DIR=$(mktemp -d)
godot --path "$j" --headless --fixed-fps 60 --script "$PWD/$s/walk.gd" -- --explore-500 --day-one-test --qa-still-frames --refresh-plot=binjiang-r061-lower
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=binjiang-r061
```

修改网格后依 [分格烘焙说明](../cells/README.md) 重烘。下层试玩点为 `--refresh-plot=binjiang-r061-lower`。制作源和游戏增量分开存放，原有上层贯通路线另留 [实骑记录](evidence/v1-failed/green-pier-rides.json)。

用 `wheel_survey.gd` 代替 `rides.gd` 可另存每个物理帧的车身和两轮射线。每次给 `CQ_QA_DIR` 指定新的独立目录。用下层入口运行 `walk.gd` 时追加 `--r061-west-join-walk`，可步行经过修前的第一处碰撞并原路折返。两端的逐 0.1 米横断面可由 `blender -b --factory-startup --python-exit-code 2 -P "$s/join_sections.py" -- "$out/join-sections.json"` 从实际导出重新计算。
