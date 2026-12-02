# 南区路裙房的原生返图与实走

父版 `a2bf275ae6d7c27d53394de0a7aacd1e59304adf`。同一台云端 Linux 的 Godot 4.6.3 进入正常 `first_shift.tscn`，按同一视图矩阵、投影矩阵和日照复拍。原玩家格网两眼保持 1280×720、垂直视场 68°。现场朝向与玩家近眼另有分辨率登记。渲染使用 OpenGL Compatibility 和 Mesa llvmpipe。

[查看同机位前后对照](comparison.jpg) · [矩阵、逐像素比较与渲染器](verification.json) · [原始引擎输出](native-run.zip)

| 机位 | 父版原帧 | 候选原帧 | 最大 RGB 通道变化超过 12 的像素占比 |
|---|---|---|---:|
| 09a | [父版](before/09a.png) | [候选](after/09a.png) | 3.90% |
| 09b | [父版](before/09b.png) | [候选](after/09b.png) | 0.00% |
| 09-street-2023 | [父版](before/09-street-2023.png) | [候选](after/09-street-2023.png) | 8.53% |
| 09-apron-eye | [父版](before/09-apron-eye.png) | [候选](after/09-apron-eye.png) | 67.43% |

## 正常玩家往返

去程／回程 17.145／17.179 米。两向共计 10 个检查点，原地转身，回到起点的三维误差 0.066 米。[足迹、沿线地面与运行中 PBR 贴图](normal-walk.json)

| 相邻原路线 | 去程 | 回程 |
|---|---:|---:|
| binjiang_70 | 15.23 m | 15.16 m |
| binjiang_71 | 29.18 m | 29.23 m |
| binjiang_72 | 24.58 m | 24.61 m |
| binjiang_73 | 16.49 m | 16.45 m |

[相邻通路实走及折返点](neighbour-walks.json) · [Blender 源复开](blender-reopen.json) · [分块成员校验](baked-cells.json) · [父版层高](parent-sections.json)

第一版近眼可见一条旧楼板外缘穿过底层橱窗。原几何的一条面边跨过约 40 米；将旧楼板在西段按 0.5 米切分后才随外立面折转，原像素的首撞转为店柱、卷帘和玻璃。软件渲染退场时 GL 纹理释放的两条报错在父版、候选日志均有记录。[失败原帧](first-pass/09-apron-floor-edge.png) · [同像素 Blender 首撞](first-pass/floor-edge-rays.json)
