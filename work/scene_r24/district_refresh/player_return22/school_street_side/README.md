# 从街边看校园

本页保留 f5648f5d 的失败对照。玩家指出场地和大门分处机动车道两侧。当前可玩入口及同一院内的复测见[街边进校园](../one_campus/README.md)。

在首班正常场景中，校前街角正对低位练习场和上院教学楼前翼。两扇学校门、原球场与回廊仍在同一个可步行场景中。练习场有两副朝场内的篮架、分色边区和白色训练线。上院前翼有通行底廊、连续窗廊和侧墙，从上院前坪可以沿步桥走到低场。

Windows 使用[街边试玩入口](../../../../试玩校前街边操场.cmd)。从原校门实走可使用[原来的校园入口](../../../../试玩第24格校园.cmd)。Linux 街边入口如下。

```sh
bash work/scene_r24/district_500/play.sh --software -- --explore-500 --player-return=school-street-side
```

玩家退回的原机位取自[登记矩阵](../dec03_feedback/cameras.json)的 `02-street-side`。眼点为 ENU (70, 166.6, 41)，目标为 (65, 224, 54.5)，垂直视场 68°，画幅 800 × 500。街边试玩时眼点按实际路面和正常角色眼高确定。校址及公开街口依据沿用[场地记录](../school_sidewalk/site-history.json)。新增练习场、教学楼前翼和跨街步桥均为原创游戏空间。

玩家站在原机位时能看到的正常游戏画面见[街边原生返图](evidence/fixed/paged-02-street-side.png)。

## 这个校址在 2025–2026 年的情况

区政府 2025 年学校信息和区教委 2026 年公办学校名录均登记菜家石堡 28 号为重庆精一民族小学校。2024 年决算记载精一校点迁到蔡家石堡，复旦中学外国语学校同年与杏林中学合并。街景里的旧校名对应拍摄年份。[2025 年学校信息](https://www.cqyz.gov.cn/zjyz/spjy/xxxy/202503/t20250325_14438499.html) · [2026 年学校名录](https://www.cqyz.gov.cn/bm_229/qjw/zwgk_97157/jczwgk/ywjy/ywjy/jw_gbywgyxx/202608/t20260804_15892250.html) · [迁址决算](https://www.cqyz.gov.cn/bm_229/qjw/zwgk_97157/fdzdgknr_97159/ysjs1/js/202511/t20251111_15154066.html) · [合并决算](https://www.cqyz.gov.cn/bm_229/qjw/zwgk_97157/fdzdgknr_97159/ysjs1/js/202511/t20251111_15153732.html)

三期正射影像支持街块里长灰屋面、较亮屋面和树冠的相对关系。最新查到的当地影像摄于 2025 年 10 月 28 日，2026 年 11 月发布，地面分辨率 0.34 米，来源给出的绝对精度 8.47 米。当前逐栋用途、门后平面和楼层仍缺同址资料。街边可见的练习场、连桥及教学前翼系游戏美术设计，邻近住宅沿用原归属。[三期影像与判读记录](../school_sidewalk/site-history.json) · [2026 年 11 月发布的影像版本](https://www.arcgis.com/home/item.html?id=83b1b21c156f4c62a6dc0d90b088879c)

## 制作及复核

[编辑源](street-side-campus.blend)、[场地数据](site.json)和[构建脚本](build.py)使用 ENU 米制。材质引用[原校园源](../school_court/school-court.blend)已内嵌的原创运动地面、教学楼饰面、金属和石材。街肩放坡另由 50 个地面采样点定形。石板在原有许可地面色图和法线上自行制作 0.60 × 0.30 米的错缝，铺装边有实厚。Blender 源和 GLB 均内嵌这些纹理。组合源在[校区合模](../dec03_feedback/district-review.blend)内按世界坐标链接新旧各层。

```sh
site=work/scene_r24/district_refresh/player_return22/school_street_side
out=$(mktemp -d)
blender -b --factory-startup --python-exit-code 1 -P "$site/build.py" -- "$out"
blender -b "$out/street-side-campus.blend" --python-exit-code 1 -P "$site/reopen.py" -- "$out/source.json"
```

将新 GLB 放在 `work/project/chongqing_godot_v05/assets/school_court/street-side-campus.glb`，保留同名导入配置并用 Godot 4.6.3 重新导入。Windows 在本目录用 PowerShell 运行以下入口；像素计数使用 Python、Pillow 和 NumPy。

```powershell
.\verify.ps1 -Godot "C:\Godot\Godot_v4.6.3-stable_win64.exe"
```

[固定街眼检测](views.gd)先采正常材质原帧，再原位采分类材质的两次深度测试画面，周边住宅、展栏石墙和路面照常参与遮挡。[可见面积](measure_views.py)按真正渲染出的像素和连通面积统计球场、场线、篮架、楼身及窗廊。两处邻近站位另以物理首碰地面加 1.65 米取景。[步行验证](walk.gd)核对原地转身的去回、左转校门、住宅 41 与 42 入口、桥下道路和通行净高。
