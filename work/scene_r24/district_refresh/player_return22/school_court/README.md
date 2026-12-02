# 从第 24 格街口走进游戏校园

Windows 可双击[试玩第24格校园](../../../../试玩第24格校园.cmd)。在云端可从仓库根目录运行以下命令。

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --player-return=school-front
```

玩家站在原来的校前人行道。走上石牌右侧的三级台阶，在铺花前坪左转。两扇铁门敞开，门框两边接着墙体。进门后可以走上球场、从篮架旁走到教学楼底层回廊，再转身穿过同一扇门回街。WASD 移动，鼠标转向。普通首班也装载这套出入口。

街面校点使用区教委的现行校名。2019 年街眼支持石牌、踏步和铺花前坪。2025 与 2026 年的政府名录可证学校仍在此处。三期卫星观测的绝对精度均为 8.47 米。院内教学楼、球场、两边围墙、两扇开启铁门与陈设按游戏尺度原创。[校点沿革与卫星影像元数据](../school_sidewalk/site-history.json)

[12 月 3 日实体校园与坡道](../dec03_feedback/README.md) · [较早版本角色去回原帧](evidence/README.md)

## 制作和运行

Blender 源打包了使用的图像，可独立重开。[school-court.blend](school-court.blend) · [运行 GLB](../../../../project/chongqing_godot_v05/assets/school_court/school-court.glb)

从仓库根目录重建需要 Python、Pillow、NumPy、Noto Sans CJK、Blender 4.3.2 和 Godot 4.6.3。石材、灰泥、砖、金属、玻璃与地面的自配颜色和法线取自项目现有许可纹理。门匾、教学楼标牌和球场标牌用 Noto Sans CJK 绘制。球线、篮圈、篮网、栏杆和窗框均为自制网格。[项目材质出处](../../../../project/chongqing_godot_v05/docs/MATERIAL_PROVENANCE.json)

```sh
src="$PWD/work/scene_r24/district_refresh/player_return22/school_court"
game="$PWD/work/project/chongqing_godot_v05"
out=$(mktemp -d)
python "$src/textures.py" "$out/textures"
blender -b -t 2 --factory-startup --python-exit-code 1 -P "$src/build.py" -- "$out"
blender -b "$out/school-court.blend" --python-exit-code 1 -P "$src/reopen.py" -- "$out/reopened.json"
cp "$out/school-court.glb" "$game/assets/school_court/"
godot --headless --editor --path "$game" --import
mkdir "$out/walk"
CQ_QA_DIR="$out/walk" LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a godot --path "$game" \
  --fixed-fps 60 --audio-driver Dummy --rendering-method gl_compatibility --disable-render-loop \
  --script "$src/walk.gd" -- --explore-500 --player-return=school-front --day-one-test --qa-still-frames
```

公共前坪修订沿用 [school_sidewalk 的 Blender 生成器](../school_sidewalk/build_sidewalk.py)。在其原有构建说明的分格输入末尾依次追加 school-sidewalk-cells.zip、podium09-cells.zip 和 corner10-cells.zip。本轮输出作为 school-court-cells.zip 覆盖，仓库内已含运行包。12 月 3 日的再修订将街口和原创校园放在同一物理场景。角色经连续坡道进入球场，穿门事件记录来自同一角色在门边的实际位移。完整分格叠加顺序见[本轮生成说明](../dec03_feedback/REBUILD.md)。
