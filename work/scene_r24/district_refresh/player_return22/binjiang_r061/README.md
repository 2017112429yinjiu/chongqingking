# 04 格长江滨江路 R061

本批以 2020 年 4 月 27 日三处街眼、相邻街眼的桥间开口和开放道路拓扑区分江侧上层车道、下方装卸街及北侧已有绿墩桥。三处街眼配准至项目 way 734116601，平面残差小于 0.006 米。原记录的 Z 同为 1.8，无法确定绝对路面高程。游戏按西端原车面及上下层通行净空接坡。现场照片仅供观察，公共资源内的铺装、桥缘、蓝白钢管及结构由制作源生成。开放道路与 OSM 许可见 [坐标及来源](map-registration.json)，三台相机见 [登记眼](stations.json)。

## v1 检查点 · 下层实骑未通过

父版为 b7a11076。上层去、回均走过全部 82 个目标，实骑 295.10 和 295.14 米，离地均为零。下层去程只到 1/61，行驶 6.93 米，有 54 个离地帧。回程到 61/61，行驶 168.61 米，有 18 个离地帧。v1 独立检查点用于复现以上失败。[实骑原始轨迹](evidence/v1-failed/r061-rides.json) · [下层实走](evidence/v1-failed/lower-walk.json) · [父版三机位](evidence/parent-b7a11076) · [v1 同矩阵](evidence/v1-failed/native-registered-v1) · [上层同平面站位](evidence/v1-failed/native-upper-v1) · [剖面与引擎原始输出](evidence/v1-failed/raw-runs.zip)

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
