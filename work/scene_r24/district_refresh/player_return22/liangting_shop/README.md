# 凉亭子生活超市与楼上住宅

这里是 500 米城区第 24 格、旧地块 43，对应 Windows 玩家返图 22。从店前街边进入可步行上店阶。沿灰砖墙向东走过树池，可从楼侧石梯登上回廊，走到原游戏后门。[正常试玩入口](../PLAY.md) · [四组游戏原生对照](evidence/four-game-views.jpg) · [玩家行走照片](evidence/walk) · [运行记录](evidence/verification.json)

## 同一条街的四个机位

玩家原图为 2560 × 1392。项目按原图的九个锚点配准，折到 864 × 486 后的重投影误差为 3.64–11.34 像素。云端前后均按这份配准取 960 × 540、垂直 68°。三个街眼用 800 × 500、垂直 70°。各组前后的眼点、目标、投影、日照和五个高精度分格逐项相等。Windows 原帧与云端图的相机配准有上述误差。[原 Windows 返图](../evidence/windows/22.png) · [九点配准](../registration/public-02-22.json) · [四台相机](stations.json)

| 位置 | 修前 | 修后 | 同址观察 |
| --- | --- | --- | --- |
| Windows 玩家位置 | [修前](evidence/before/22-south-shop.png) | [修后](evidence/after/22-south-shop.png) | 后梯与招牌的遮挡、楼上折阳台、路肩 |
| 凉亭子西站向东北，22° | [来向](evidence/before/43-east-street-eye.png) | [来向](evidence/after/43-east-street-eye.png) | 沿灰砖街墙看向店廊和树带。[2019 街眼](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291519293591L&heading=22&pitch=0&fovy=70&width=800&height=500) |
| 凉亭子中站，329° | [正面](evidence/before/43-front-street-eye.png) | [正面](evidence/after/43-front-street-eye.png) | 内退店阶、绿色横匾、右侧院门、浅青绿小粒面与窗栏。[2019 街眼](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291519265961L&heading=329&pitch=0&fovy=70&width=800&height=500) |
| 凉亭子东站回望，287° | [回望](evidence/before/43-west-street-eye.png) | [回望](evidence/after/43-west-street-eye.png) | 院门右墩、墙上标牌和转折面能从第二个方向互认。[2019 街眼](https://mapsv0.bdimg.com/?qt=pr3d&panoid=09029200121906291519229851L&heading=287&pitch=0&fovy=70&width=800&height=500) |

## 店前的尺度和承托

2019-06-29 三眼共同约束招牌两端 E105.56/N164.43、E108.85/N166.05，端距 3.67 米，留一变化约 1.2 米。正、侧两站又分别选定小蓝牌、大牌左上与左下角、门右砖墩。四点交会在招牌基线向院内 0.50–0.55 米，两眼独立估高相差约 0.68–0.86 米。灰砖墙、院门、店前收边和阳台采用可见关系，店内与上层住宅的用途、私门边界和树的准确尺寸仍待证。招牌使用项目自制「生活超市」字面。[交会像素、站点和误差](field.json) · [道路 OSM 1025797976](https://www.openstreetmap.org/way/1025797976)

修前中站 49 条均布视线有 7 条在约 1.9 米处先碰梯台立柱，东站有 12 条先碰外挑楼梯。向同一招牌投 15 条线，东站修前全部被梯挡，修后全部命中招牌。中站修后 12 条直接命中招牌，另 3 条先碰到店前行道树；玩家位置和西站均为 15/15。店前灰砖回墙、带石帽的院门、铺带和镶边树池沿街相接。马赛克阳台在两翼折回，窗口有内退、格栅和窗帘。原后门与街边落点保留，游戏回廊在楼侧连接原宽 1.72 米、高差 2.862 米的 6＋14 级两跑。北门和店前三级台阶均可分别走到。[剖面图](evidence/sections.png) · [父版原始记录](evidence/parent-run.zip)

从招牌西端沿街量 1.82、4.02、7.46、12.80 米四条断面，取真实三角面交线。原住宅基座局部裁到灰砖回墙与店廊的内表面，4,077 个原向上面保持逐顶点相同。店前铺带与下面街侧地形分别校核，新铺面搭接范围内只改一块地形网格。九个固定像素另记可见首面、碰撞面及法线。初稿的挑板和墙帽侵占六个净空位，第二次原生图暴露右侧铺面折起；返修后的真实角色又在楼廊撞到伸过来的树枝。检验新增上层路线至实木枝干的近距采样。三个树池、主干和店前灰铺位置在修剪中保留。站在楼上后门朝街回望，原生图能看见近树冠遮景。重开源后从实际角色眼点量到最近叶面 0.83 米，正中视线到叶面 3.45 米。[原始首碰、失败走测和最终复测](evidence/shop-run.zip)

## 玩家实走

| 路线 | 去程（米） | 回程（米） |
| --- | ---: | ---: |
| 正常出生点至西站 | 11.763 | 11.702 |
| 西站经正面到东站 | 26.704 | 26.722 |
| 东站接后梯街边落点 | 4.464 | 4.403 |
| 楼侧两跑和回廊到原后门 | 22.293 | 22.235 |
| 街边到店前三级门槛 | 5.057 | 5.028 |

原生与无窗口各走完 10/10 段。原生 66/66 个目标点，一个角色连续走完，段间传送 0 次，最终脚点距原出生点 0.043 米；表中为控制器逐物理帧累计的水平路程。单跑再查原北门与后梯，共 4 个方向。凉亭子全路仅在第一端安置一次角色，来回 172.432/172.406 米，回到原点误差 0.062 米。[全部逐帧轨迹及独立复跑](evidence/shop-run.zip)

Blender 4.3.2 重开 19 个网格。两跑和平台共 28 个朝上面，140 个落脚抽样在 1.80 米内均无顶撞。上层通道至实木树枝的 7,888 个近距样本，最小轴线间距从 0.008 米增至 0.766 米。游戏角色实际记录的 31 个楼梯沿程净空点全部通过，16 类表面均绑定颜色、法线、粗糙度和有效 UV。全区 885 项资源逐一与本机正式烘焙吻合，其中 155 项由本次增量提供。

Godot 4.6.3 在 Linux Mesa llvmpipe 的 OpenGL Compatibility 窗口渲染。固定图启用太阳阴影。驱动报告 VSync 设置受限、次表面散射仅在 Forward+ 可用，抓图进程退出时有两条纹理释放提示。载入、抓图和此段通行均有独立记录。Windows 和硬件帧时待工作站复核。[实际 X11 试玩窗口](evidence/play-window.png)

## 重建与复核

使用同一工程的 Blender 4.3.2、Godot 4.6.3。从仓库根目录运行，先用 Git LFS 还原此处增量、正常游戏和下列脚本所引用的既有父源与许可材质。[独立 Blender 源](liangting-shop.blend) · [增量 GLB](../../../../project/chongqing_godot_v05/assets/district_500/liangting-shop.glb) · [材质和后梯路径](../../../../project/chongqing_godot_v05/assets/district_500/liangting-shop.json)

```sh
shop="$PWD/work/scene_r24/district_refresh/player_return22/liangting_shop"
project="$PWD/work/project/chongqing_godot_v05"
assets="$project/assets/district_500"
out=$(mktemp -d)
python "$shop/materials.py" "$assets/liangting_shop" --font /usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc
blender -b --python-exit-code 2 -P "$shop/build_shop.py" -- "$out"
cp "$out/liangting-shop.blend" "$shop/"
cp "$out/liangting-shop.glb" "$out/liangting-shop.json" "$assets/"
blender -b "$shop/liangting-shop.blend" --python-exit-code 2 -P "$shop/reopen.py" -- "$out/reopen.json"
blender -b "$shop/../public-fronts.blend" --python-exit-code 2 -P "$shop/profile_source.py" -- after "$out/sections.json"
godot --headless --editor --path "$project" --import
```

手工调整网格后，需要从正常组装场景重烘。下面的命令核对底包、中兴路、马蹄街和本次增量叠合后的每一项。已发布的试玩入口直接使用已核对的增量包。

```sh
cells="$shop/../matijie_r066/cell_hashes.py"
python "$cells" "$out/prior.json" "$assets/district-cells.zip" "$assets/zhongxing-r002-cells.zip" "$assets/matijie-r066-cells.zip"
CQ_QA_DIR="$out" godot --headless --fixed-fps 60 --path "$project" --script "$shop/../cells/bake.gd" -- --explore-500 --day-one-test --qa-still-frames --qa-bake-cells "--qa-delta-hashes=$out/prior.json"
mv "$project/.cq_district_cells" "$out/loose"
python "$cells" "$out/baked.json" "$assets/district-cells.zip" "$assets/zhongxing-r002-cells.zip" "$assets/matijie-r066-cells.zip" "$out/district-cells-delta.zip" --loose "$out/loose"
cp "$out/district-cells-delta.zip" "$assets/liangting-shop-cells.zip"
```

以下按每秒 60 个固定物理帧驱动真实控制器，每次使用独立输出目录。原生固定机位用 `grid_review/capture.gd`，射线首碰用同目录 `probe.gd`。各自传 `-- --explore-500 --grid-guide="$shop/stations.json"`。窗口原生复核保留太阳阴影；普通软件试玩入口沿用项目的无太阳阴影设置。

```sh
shot=$(mktemp -d)
owners=$(mktemp -d)
CQ_QA_DIR="$shot" LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a godot --fixed-fps 60 --path "$project" --rendering-method gl_compatibility --disable-render-loop --disable-vsync --script "$shop/../grid_review/capture.gd" -- --explore-500 "--grid-guide=$shop/stations.json"
CQ_QA_DIR="$owners" godot --headless --fixed-fps 60 --path "$project" --script "$shop/../grid_review/probe.gd" -- --explore-500 "--grid-guide=$shop/stations.json"
for script in "$shop/walk.gd" "$shop/whole_lane.gd" "$shop/../../street_groups/matix/approach.gd"; do
  CQ_QA_DIR=$(mktemp -d) godot --headless --fixed-fps 60 --path "$project" --script "$script" -- --explore-500 --refresh-plot=43 --day-one-test --qa-still-frames
done
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --refresh-plot=liangting-shop
```

灰砖、街边石铺、青绿马赛克和搪瓷字牌的十张图由本项目绘制。文字取 Noto Sans CJK Bold。踏步石、混凝土、木、漆金属、树皮与叶片使用本项目已有的 Poly Haven CC0 材质，帘布沿用已登记的 Cotton Jersey。各面通过原生材质绑定核对颜色、法线、粗糙度与 UV。2019 街眼只作观察，公开仓库提供其链接、取点数字、原创几何及游戏画面。[材质作者和许可](../../../../project/chongqing_godot_v05/docs/ASSET_LICENSES.md) · [扫描材质来源](../../../../project/chongqing_godot_v05/docs/MATERIAL_PROVENANCE.json) · [项目材质署名](../../../../project/chongqing_godot_v05/docs/MATERIAL_CREDITS_zh.txt) · [字体许可](../../../../project/chongqing_godot_v05/assets/fonts/LICENSE_Noto_CJK.txt)
