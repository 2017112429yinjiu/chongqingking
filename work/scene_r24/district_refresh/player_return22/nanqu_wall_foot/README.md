# 南区路汇口的分隔墙脚

父版 `e19b0c345888857339586f45f94608280a6dc319` 的 Windows 首班画面在石墙脚显示一小片斜插入沥青的绿土。相机为 ENU（95.896706，−90.406746，10.788132），目标为（103.896706，−92.006746，9.038132），垂直视场 68°，分辨率 1280 × 720。云端用相同矩阵复现了四次外区地面首碰和一次独立河岸层的可见首碰。[原眼、两个低眼和像素中心](eyes.json)

`COL_Outer500_Surface_07_03` 同时承担绘制和碰撞。用原南区路和新路的实际三角面共同确定车面上缘，高出车面的土面投影为 0.16757 平方米。这五个土面三角形的完整投影为 0.26692 平方米，全部落在实有沥青内。五个不同原顶点共六个顶点索引下收到游戏 U9.125 米。路幅、路面、标线、石墙网格均沿用原件。[土面和道路三角形的交叠测量](measure_overlap.py)

`R22_Bank_Outer` 提供视觉河岸。E100 附近的竖直折面在一个相邻像素出现在车面之前。按实有车面和石墙顶的投影限定小块修整范围，其中 5 个原三角形局部裁切，留存 40,723 个完整原三角形。斜面按原三角形插值法线、UV 和边缘坐标，退入路床处降到同一高程。两种网格保留各自的原节点、实际游戏着色器和碰撞角色。[生成两块增量网格](build.py) · [原生可编辑源](nanqu-wall-foot.blend)

## 重建与核对

在仓库根目录执行。几何生成使用 Python、NumPy 和 Shapely，原生图比对另用 Pillow。Godot 4.6.3 与 Blender 4.3.2 对应仓库的固定版本。

```sh
u=work/scene_r24/district_refresh/player_return22/nanqu_wall_foot
j=work/project/chongqing_godot_v05
mkdir -p /tmp/cq-nanqu-wall
python "$u/build.py" /tmp/cq-nanqu-wall
python "$u/measure_overlap.py" /tmp/cq-nanqu-wall
blender -b --python-exit-code 2 -P "$u/editable.py" -- build /tmp/cq-nanqu-wall
blender -b /tmp/cq-nanqu-wall/nanqu-wall-foot.blend --python-exit-code 2 -P "$u/editable.py" -- inspect /tmp/cq-nanqu-wall
```

生成的 `nanqu-wall-soil.glb`、`nanqu-wall-bank.glb` 对应游戏 `assets/district_500` 里的两份增量。制作文件的隐藏参考集合保存原三角形、实有车面、石墙和登记相机。可在 Blender 里编辑两个网格，再用上一步的 `editable.py` 选择 `export`，把选中的两个部件分别导出到指定目录。游戏装配时在原节点恢复原材质。修改网格后需重新导入并重烘正常游戏的分格包。[原分格制作方法](../cells/README.md)

```sh
godot --headless --editor --path "$j" --import
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=nanqu-wall
```

同层窄高度窗的地面射线与包含多层的高架射线各自保留。正常分格和全细节场景分别核对可见三角面、角色物理首碰及四条道路去回。截图采用已登记游戏场景相机与原日照，两台低机位分别沿墙看和回望。[物理采样](contact.gd) · [逐像素与接触对照](check.py) · [原生图比对](frames.py)
