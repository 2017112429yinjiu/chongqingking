# 第 10 格解放西路火柴坊转角

在普通探索入口沿火柴坊西头起步，绕过旧址短立面到上街，然后原路返回。地图 704006706 给出平面方向。业主同址街景中，窗下有连续浅色矩形石板步带、矮路缘和暗色车面，砌体在窗头、楼层线脚与竖墩处分出前后层。长立面对街可见成列树冠与白线。第三方照片仅作观察。[业主原址多角度照片](https://18t-mansion.cn/humanities.php) · [贴街角度](https://18t-mansion.cn/images/humanities/pic13_1.png) · [开放轮廓](https://www.openstreetmap.org/way/704006706)

```sh
GODOT_BIN=godot bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=corner10
```

父版西侧折返点 E216.442／N−105.636，脚下 H12.870 米。短立面两端的原地面从约 11.67 米升至 13.53 米。沿解放西路现有 `COL_EastSeam_Walkway` 的实际边线取横断面，把灰色石板接向上层街面。西侧转角补有厚度的收边，低街排水槽嵌在步带里，近眼可见竖墩砖线脚与窗旁投影。铺装色、法线、粗糙度由制作脚本生成。路缘和铁件使用项目许可材质。

第一次接回人行道时，西端两条相距 26 厘米的地面射线落到不同表面，高差 16.21 厘米。沿旧人行道铺设了 0.96 米宽的找坡石带，最外缘和原内缘都有同层射线复测。新铺带宽度为游戏施工尺寸。[原始断面与修后实测](evidence/README.md)

道路缓存的横断面显示，旧址外侧距离墙约 7–10 米处已经是解放西路可骑车面。照片里树列位于街对面，逐树坐标和拍摄者站位未知。试玩沿用原车道、树木和楼体，石板宽度、转角半径、排水槽间距是用于衔接现有两层路面的游戏尺寸。开窗与原有玩法门保持原位置。[现场文件索引](field.json)

## 重建

```sh
s=work/scene_r24/district_refresh/player_return22
g=work/project/chongqing_godot_v05
python "$s/corner10/make_textures.py" "$g/assets/district_500/jiefang_textures"
blender -b -t 3 --python-exit-code 1 -P "$s/corner10/build_corner.py" -- /tmp/cq-corner10-build
```

Blender 4.3.2 从原 `outer_district.blend` 和 `east-road-seam-09b.blend` 读取承托面。将 `corner10.blend` 放到本目录，`corner10.glb` 和同名 JSON 放入游戏 `assets/district_500`。Godot 4.6.3 导入后沿用第 09 格的增量烘焙命令，父包再叠加 `podium09-cells.zip`。第 10 格的原生对照采用紧接在前的第 09 格父版。[实走、机位与检查记录](evidence/README.md)

从仓库根目录复核路缘和相邻街线。每条命令使用新的输出目录。

```sh
s="$PWD/work/scene_r24/district_refresh/player_return22"
g="$PWD/work/project/chongqing_godot_v05"
qa="$(mktemp -d)"
mkdir "$qa"/{walk,contacts,neighbours,frames}
CQ_QA_DIR="$qa/walk" godot --headless --fixed-fps 60 --path "$g" --script "$s/podium09/walk.gd" -- --explore-500 --refresh-plot=corner10 --day-one-test --qa-still-frames
CQ_QA_DIR="$qa/contacts" godot --headless --fixed-fps 60 --path "$g" --script "$s/corner10/contact.gd" -- --explore-500 --day-one-test --qa-still-frames
CQ_QA_DIR="$qa/neighbours" godot --headless --fixed-fps 60 --path "$g" --script "$s/podium09/regression.gd" -- --explore-500 --factory-streets --day-one-test --qa-still-frames
CQ_QA_DIR="$qa/frames" LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a godot --fixed-fps 60 --path "$g" --rendering-method gl_compatibility --disable-render-loop --script "$s/grid_review/capture.gd" -- --explore-500 --grid-guide="$s/corner10/views.json"
```

第三项同时复走国浩最初的低街线。25 号石门翼墙处的停点会使巡检返回 2，JSON 另列两侧独立尝试的轨迹和五条相邻街线的连续往返。
