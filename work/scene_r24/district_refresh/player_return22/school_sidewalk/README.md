# 第 24 格校前人行街面

正常游戏可直接打开原街景机位，玩家站在人行道上面向校牌、前坪和左边第二道门。

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --player-return=school-front
```

这个定位沿用登记的70°视场，可立即用 WASD 步行。[正面入口原帧与去回](evidence/front-entry/README.md)

从坡下完整走一段街面的入口为 `--explore-500 --refresh-plot=school-sidewalk`。玩家从坡下人行道起步，经过低石牌和三级踏步，可沿灰砖弯墙走到坡上并原路返回。[两组原生前后图与玩家回望](evidence/README.md)

本页所存初版返图记录街面与原封闭门廊。当前可玩版在前坪左转后穿过校门进入原创游戏校园。[教学楼、球场和连续往返](../school_court/README.md)

## 2025 至 2026 年的校点

渝中区教委的旧名录将蔡家石堡28号列为杏林中学。复旦中学外国语学校的决算确认了2024年的合并，精一民族小学校的决算记载了校点迁到蔡家石堡和校舍维修开支。2025年学校介绍和2026年8月公办学校名录均在菜家石堡28号列出重庆精一民族小学校。两种写法各随原始资料。[沿革、官方出处与影像日期](site-history.json)

2024年3月25日、2025年5月20日和10月28日的卫星影像都可见长灰屋顶和树冠。三期影像标注的绝对精度均为8.47米，长灰屋顶对应的开放轮廓标作住宅，游戏保留该邻楼。校门后较浅色的建筑退进，主要依据仍是2019年正面街景。贴在石牌上的现行校名、左转处的门廊、窄窗与抹灰面是游戏自制。2025至2026年精确的校牌样式、后楼归属和校园纵深仍待同址实拍。[三幅历史街面照片的出处](field-notes.json)

2025年7月的完工报道另有三幅片区街面实拍，第一幅可见绿色护学步带。报道范围内有两所学校，三幅均缺少能与28号旧前坪共同配准的石牌与踏步。本次仍按已定位的旧街眼制作三阶和铺花。[渝中区融媒体中心的片区实拍](https://cqrb.cn/contry/dy44/2025-07-01/2337434_pc.html)

## 玩家可见的改动

从街上可先看见低石牌与三级灰石踏步，后面是浅底扇形小砖铺成的前坪。前坪向左接退进的浅色门面，其前柱、梁底、格扇和后墙分处不同深度。沿坡侧墙有深浅两层砌体和通透铁栏，绿篱下有独立的枝干和叶面。校园内部未实测，试玩聚焦公开街面。

东侧沿街机位的黑色薄边，在修前画面和物理射线上都命中旧挡墙。原 Blender 源里的单面石片斜穿路面，本层移除实测街段上的14片，保留支撑原有上层通路的独立步面。可编辑源、原始失败和同眼返图可分别复查。[实走及固定机位](evidence/README.md)

街砖、石材、铁件、树干与绿叶复用项目中已登记的材质。扇纹砖与绿篱底冠各有自制的颜色、法线和粗糙度贴图。校牌用 Noto Sans CJK 自绘。[项目材质来源](../../../../project/chongqing_godot_v05/docs/MATERIAL_PROVENANCE.json)

## 重建与复核

在仓库根目录执行。制作使用 Blender 4.3.2，导入、分格和行走使用 Godot 4.6.3。基底用到相邻目录的 `public-fronts.blend`、`ridge-footway.blend`、`matijie_r066/matijie-r066.blend` 与 `liangting_shop/liangting-shop.blend`。独立可编辑源为 [school-sidewalk.blend](school-sidewalk.blend)。

```sh
school="$PWD/work/scene_r24/district_refresh/player_return22/school_sidewalk"
game="$PWD/work/project/chongqing_godot_v05"
out=$(mktemp -d)
python "$school/fan_texture.py" "$game/assets/district_500/school_sidewalk"
python "$school/foliage_texture.py" "$game/assets/district_500/school_sidewalk"
python "$school/school_labels.py" "$game/assets/district_500/school_sidewalk"
blender -b -t 2 --python-exit-code 1 --python "$school/build_sidewalk.py" -- "$out"
cp "$out/school-sidewalk.blend" "$school/"
cp "$out/school-sidewalk.glb" "$out/school-sidewalk.json" "$game/assets/district_500/"
blender -b "$school/school-sidewalk.blend" --python-exit-code 1 --python "$school/reopen.py" -- "$out/reopen.json"
godot --headless --editor --path "$game" --import
```

四个美术网格及旧挡墙沿用原分格节点，新增前坪实体提供地面与侧面碰撞。重烘工具见 [cells/bake.gd](../cells/bake.gd)，以父版的整包及前三个增量作为比对输入。安装增量的顺序和所需父版清单 SHA 写在 [district_cells.gd](../../../../project/chongqing_godot_v05/scripts/district_cells.gd)。玩家复核只需仓库内已提交的运行包。要从导出重新生成同一分格增量，可在干净检出中执行下列命令。`godot` 应指向官方 4.6.3，烘焙暂存目录在输出后移到工程外。

```sh
cells="$school/../cells"
pack="$game/assets/district_500"
hashes="$school/../matijie_r066/cell_hashes.py"
mkdir "$out/bake"
python "$hashes" "$out/base.json" "$pack/district-cells.zip" "$pack/zhongxing-r002-cells.zip" \
    "$pack/matijie-r066-cells.zip" "$pack/liangting-shop-cells.zip"
CQ_QA_DIR="$out/bake" godot --headless --fixed-fps 60 --path "$game" --script "$cells/bake.gd" \
    -- --explore-500 --day-one-test --qa-still-frames --qa-bake-cells --qa-delta-hashes="$out/base.json"
mv "$game/.cq_district_cells" "$out/bake/loose-stage"
cp "$out/bake/district-cells-delta.zip" "$pack/school-sidewalk-cells.zip"
python "$hashes" "$out/bake/check.json" "$pack/district-cells.zip" "$pack/zhongxing-r002-cells.zip" \
    "$pack/matijie-r066-cells.zip" "$pack/liangting-shop-cells.zip" "$pack/school-sidewalk-cells.zip" \
    --loose "$out/bake/loose-stage"
```

用两个独立输出目录分别复核固定机位与普通步行。

```sh
mkdir "$out/fixed" "$out/walk"
CQ_QA_DIR="$out/fixed" LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a godot --fixed-fps 60 --path "$game" \
    --rendering-method gl_compatibility --disable-render-loop --script "$school/../grid_review/capture.gd" \
    -- --explore-500 --grid-guide="$school/views.json"
CQ_QA_DIR="$out/walk" LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a godot --fixed-fps 60 --path "$game" \
    --rendering-method gl_compatibility --disable-render-loop --script "$school/walk.gd" \
    -- --explore-500 --refresh-plot=school-sidewalk --day-one-test --qa-still-frames
```

新正眼入口的原生测试也用 `walk.gd`。在独立的 `CQ_QA_DIR` 运行，玩家参数为 `--explore-500 --player-return=school-front --day-one-test --qa-still-frames --forecourt`。脚本先测正常出生相机并保存带 HUD 的首帧，再从同一处登阶和返回。

用相同的行走命令追加 `--old-contact` 可复测旧挡墙停点。追加 `--forecourt` 可从游戏街面走到石牌后的前坪，再转身返回。每次使用独立的 `CQ_QA_DIR`。

同眼像素复验父版使用 `../grid_review/probe.gd`，候选使用本目录的 `surface_probe.gd` 记录可见材质。两次均传入 `--grid-guide=学校制作目录/wall-rays.json`。用 `verify_wall_rays.py 旧目录/grid-owner-and-contact.json 新目录/grid-owner-and-contact.json 输出.json` 比较 30 条采样。用 Blender 打开本层源后执行 `--python measure_sheet.py -- 输出.json` 可对照原挡墙每个面的顶点、绕序、UV 和材质槽。原上层步带回归为 `footway/walk.gd`，原校前三级踏步及邻街玩法回归为 `public_edges/verify.gd`。
