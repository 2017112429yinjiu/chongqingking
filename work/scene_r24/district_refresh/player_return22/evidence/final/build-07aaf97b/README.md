# 500 米城区本次玩家验收

实际运行 `07aaf97b804fc32e76026c3283db31e403ed059e`，Godot 4.6.3.stable.official.7d41c59c4，Blender 4.3.2。运行时逐件核对 1,411 个工程文件及其中 487 个 LFS 实体。[工作树指纹](runtime-object-audit.json) · [原生实测数据](actual-results.json)

| 项目 | 实测结果 |
|---|---|
| 实际地面足迹 | 从裸 GLB 读 84 块地面的 638,955 条顶点记录，东、北各 500 米。Blender 源重开同值。 |
| 全城分格地面 | 两种显示模式的全部 2,500 个平面站逐层一致，2,484 站有地面交点，南缘 16 个空站逐坐标保留。 |
| 首班、存档重开、重进柜台、自由单 | 85/85、4/4、7/7、8/8 |
| 午餐、市场到 201、修车原入口 | 35/35、5/5、10/10 |
| 26 条路真实骑行 | 去程 26/26，返程 26/26，每向 9+9+8 条 |
| 原区组合巡游 | 28/28 个方向，3453.99 米 |
| 街组实走 | 18 条路线，36/36 个方向，95/95 项 |
| 北口原严格断面 | 45/305，相对 6c81955e 新增 0 处、解除 0 处、原失败明细变化 0 处 |
| 修车台、打气和进院回街 | 13/13 项 |

## 早期 500 米南线原参数复跑

| 旧线路及方式 | 到达目标 | 实际路程 m | 与历史停点相距 mm |
|---|---:|---:|---:|
| 去，步行 | 5/6 | 106.004 | 2.282 |
| 去，骑行 | 5/6 | 106.824 | 0.000 |
| 回，步行 | 0/6 | 7.819 | 15.519 |
| 回，骑行 | 0/6 | 11.003 | 0.000 |

## 现可玩的南侧接头

| 已登记接头 | 去程 m | 回程 m | 两向目标 |
|---|---:|---:|---|
| 1189963552 接 176034697 | 60.20 | 60.23 | 12／12 |
| 16 号接 176034697 | 50.92 | 50.91 | 12／12 |
| 西侧桥缘接原车道 | 63.21 | 63.18 | 13／13 |

[本次实际来回轨迹、停点与交互](south-playable.json)

早期矩阵 16/20 未通过的四项使用原脚本、方向、步行/骑行及六个原目标复跑。旧南线终止点和现可玩的入口分别登记，原失败记录完整保存。[四个旧停点及偏差](south-historical.json) · [三处已登记的可玩南向接头](south-playable.json) · [北口逐处](north.json)

共 27 个实际调用，原 Windows 脚本定义的 23 项均用 Linux 原生入口执行，另有存读档、市场、修车与软件墙钟四项。严格汇总退出 1。原计时直接运行 vertical_run/timing.gd，保留 1152 × 648 窗口、关闭垂直同步，实测内部视口为 692 × 389。仓库 Linux 封装为这套绘制项加上 --qa-no-sun-shadows，补充软件计时另列。云端设备为 OpenGL API 4.5 (Core Profile) Mesa 25.0.7-2+deb13u1 - Compatibility - Using Device: Mesa - llvmpipe (LLVM 19.1.7, 256 bits)。[逐项记录](actual-results.json) · [原报告](official-report.log) · [Windows／云端渲染成本](../../cells/render-cost/README.md)

修车台面到柱脚 0.720 米，四腿依次 1.597、1.861、0.793、1.241 米，台钳 1.148 米，柱间主走道 3.690 米。正常交互充到 2.4 bar 后，沿院口返回原街肩。30／34 西片的相同游戏机位和真实街眼、43／46 两处梯道、25 格 05／07／11 真实路径均保留原失败和结果。[修车原同眼与可达斜近景](../workshop/README.md) · [西片](../west-streets/) · [街面与楼梯](../store-and-stairs/) · [三格的同眼、玩家实走和旧种子](../../grid-return/README.md)

正常试玩在云端 X11 :0 打开，窗口 0x200003，800 × 450，状态 IsViewable。窗口实测记录包括台钳、桌腿和柱脚三处图像匹配及启动态排除。[玩家窗口原图](normal-game-window.png) · [X11 与后端记录](window.json) · [所有玩家入口](../../../PLAY.md)

本次原始包 122,419,183 字节，SHA-256 `cbcfd9cb6d0544adcdcc7d509ff7c2642390c05b97ba975c259f2f981c47d991`。收录运行命令、控制台记录、原始图和保存点。另列的 25 格专题原包及 150 张 Windows／Linux 原生帧可在逐眼索引直接打开。第三方街景仅保留来源与观察，归档画面由游戏产生。[原始包](native-run.tar.gz) · [逐文件校验](raw-manifest.json)
各地块的证据边界、公开可走的接头及室内玩法设计按旧地块编号登记。[20 处成片验收](../../../../acceptance/README.md) · [原地块及核心入口逐项表](../../../../evidence/plots.tsv) · [22 张玩家反馈逐图记录](../../../feedback.tsv)
50 眼采图的严格退出码为父版 2、候选 2。GLES3 析构分别报告 699,048 与 699,048 字节纹理未释放。两套 1280 × 720 原始图均已逐张解码。[父版引擎输出](../../grid-return/windows-e9738a78/linux-parent/engine.log) · [候选引擎输出](../../grid-return/windows-e9738a78/current-native/engine.log)
Windows 原始包在 e9738a78 采得 25 格 50 眼。使用原眼点和原目标，最终版云端原生复拍 50 张，另复拍父版同后端 50 张。原桌面八眼的 19 条射线和每眼 13 个断面另有逐条对照。[50 眼原图与最终版](../../grid-return/windows-e9738a78/README.md) · [RTX 4070 Laptop 五轮实测](../../grid-return/windows-e9738a78/hardware.md)
## 原计时脚本的 450 帧

| 机位 | 样本数 | 渲染 P50 ms | 渲染 P95 ms | 墙钟 P95 ms |
|---|---:|---:|---:|---:|
| switchback | 150 | 17075.60 | 22013.86 | 22063.75 |
| crossing | 150 | 23478.87 | 29574.61 | 29656.30 |
| 301 | 150 | 20957.46 | 26077.16 | 26051.44 |

视口 (692.0, 389.0)。设备 llvmpipe (LLVM 19.1.7, 256 bits)。渲染时间取 Godot 的视口计数，额外墙钟间隔见软件补测。
switchback 中位 16627.93 ms、crossing 中位 21927.99 ms、301 中位 20891.09 ms。

[GLB 各地块边界](glb-footprint.json) · [Blender 源各向实测](blender_footprint.json)
持久盘在本次环境恢复前可用 29.83 GiB，打完证据包时可用 4.30 GiB。工作区保留了制作源、真实 LFS、两套导入和历次失败证据。[磁盘原始读数](storage-at-archive.json)
云端 16 GiB 内存下，首班和玩家取景并行时两项 137 退出。保留首轮输出后串行重跑首班，并补走未完成的 07 途段。其余三条玩家路线的往返及九帧原图来自已经结束的实走。[两次退出、恢复与引擎校验](memory-retries.json)
原 200 米编辑器断面第一次仍遇到历史远景的 LFS 指针。已恢复并逐字节核验 1,214,552 字节原件，同一脚本复跑 3/3，引擎错误 0 条。远景按原用途仅供本地参考。[原错误及复跑结果](original-200m-replay.json) · [外部依赖指纹](original-200m-external-asset-receipt.json)
修车台从提交 acd61985 的原机位复拍。两张原生图均为 800 × 500，相机和投影矩阵逐项一致，37,971 个像素的最大通道差超过 12。[原柱穿桌](bench-and-west/acd61985-column-through-table.png) · [本次同机位](bench-and-west/00-tools-service-close.png) · [玩家可达斜近景](bench-and-west/00-tools-reachable-diagonal.png) · [30 号实际街眼](bench-and-west/30-exact-182-source-eye.png) · [34 号实际街眼](bench-and-west/34-exact-261-source-eye.png) · [六眼矩阵与逐像素对照](bench-and-west/comparison.json)
30 和 34 号的原游戏机位各为 700 × 440，与 1312c8d0 的相机及投影矩阵逐项相等。最大通道差超过 12 的像素分别为 81,298、64,899。按实景原站另外拍摄的两张图为 960 × 540。30 号深处旧街和楼界仍可见，2015 年的近似平行视线只约束近处墙脚、平台与小窗。[30 原图](../../../../acceptance/west/finish/after/30-field-axis.png) · [30 当前](bench-and-west/30-field-axis.png) · [34 原图](../../../../acceptance/west/finish/after/34-field-axis.png) · [34 当前](bench-and-west/34-field-axis.png)
玩家窗口已从修车台斜侧取到普通 HUD 和实际桌面画面。近处可见双钳口、横向滑杆和分开的手工具，右侧走道可通行。[正常窗口原图](normal-game-window.png) · [窗口、图像指纹与人工复核](normal-window-review.txt)
