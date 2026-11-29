# 分块和全细节的绘制成本

Windows 工作站在 e9738a78、Godot 4.6.3 Forward+、1280 × 720 上为每眼采集 72 帧；分块模式等待五个近格全部就绪。RTX 4070 Laptop 的分块／全细节 GPU 中位分别为 18 号 25.66／6.54 ms，20 号 41.18／8.85 ms，21 号 34.22／4.30 ms。21 号两侧的三角数和绘制调用相同。收到并核验全部逐帧与三份 GPU 日志。21 号全细节 A2、分块 B2、全细节 A3 的中位为 75.98、76.15、75.78 ms；三轮该眼的图元和绘制调用完全相同。[逐机位帧时、显存与时钟](../../grid-return/windows-e9738a78/hardware.md)。[原始登记](desktop-initial.json)

云端复核了相机视锥、实际材质通道、投影、近格和远格实例。修复前打包丢失了原作者的深度网格。18、20、21 三眼各有 310、172、338 个位于视锥内并有原始阴影网格的近景对象。8bd6a3cb 起，缓存恢复这些网格，并在原始网格仍存活时复用其缓冲。远格使用独立焊接顶点的深度几何。

本次对 799 个近景资源和 25 个远格资源检查了专用深度网格。远景颜色顶点 1,830,222，深度顶点 1,051,043；逐角校对 2,972,877 个顶点，最大位置偏差 0.0 米。[修前](authored-depth-before.json) · [修后](authored-depth-after.json) · [实际同时可见与绘制实例](corrected-draw-inventory.json)

## 云端原生软件数据

云端使用 X11、Mesa llvmpipe 和 OpenGL Compatibility。光照、阴影、分辨率、矩阵和五格就绪状态保存在每次 Godot 运行中。下表的阴影三角面数来自渲染服务，耗时为四帧墙钟中位，含软件栅格化。`final-gl-paged` 与 `final-gl-full` 使用同一份最终游戏文件。[各运行制作提交](run-versions.json)

| 云端运行 | 机位 | 条件 | 可见三角面 | 绘制调用 | 阴影三角面 | 墙钟中位 ms |
|---|---|---|---:|---:|---:|---:|
| final-gl-full | 18 | full | 813,918 | 1,212 | 2,690,862 | 8,777.2 |
| final-gl-full | 20 | full | 1,131,026 | 1,789 | 3,230,702 | 10,651.8 |
| final-gl-full | 21 | full | 244,023 | 392 | 818,049 | 5,216.7 |
| final-gl-paged | 18 | paged | 853,024 | 1,500 | 2,856,984 | 9,381.3 |
| final-gl-paged | 20 | paged | 1,164,695 | 1,898 | 3,256,425 | 13,059.0 |
| final-gl-paged | 21 | paged | 244,023 | 392 | 818,049 | 4,421.4 |
| original-gl-full | 18 | full | 813,990 | 1,212 | 2,691,150 | 8,798.9 |
| original-gl-full | 20 | full | 1,131,098 | 1,789 | 3,230,990 | 10,681.2 |
| original-gl-full | 21 | full | 244,023 | 392 | 818,049 | 4,287.4 |
| original-gl-paged | 18 | paged | 853,096 | 1,500 | 2,857,272 | 8,696.3 |
| original-gl-paged | 18 | far-no-shadow | 853,096 | 1,248 | 2,511,834 | 9,025.9 |
| original-gl-paged | 18 | far-hidden | 724,332 | 1,140 | 2,511,834 | 9,585.6 |
| original-gl-paged | 20 | paged | 1,164,767 | 1,898 | 3,256,713 | 10,432.8 |
| original-gl-paged | 20 | far-no-shadow | 1,164,767 | 1,669 | 3,114,204 | 11,989.3 |
| original-gl-paged | 20 | far-hidden | 1,059,520 | 1,498 | 3,114,204 | 10,033.9 |
| original-gl-paged | 21 | paged | 244,023 | 392 | 818,049 | 3,943.2 |
| original-gl-paged | 21 | far-no-shadow | 244,023 | 392 | 818,049 | 4,181.3 |
| original-gl-paged | 21 | far-hidden | 244,023 | 392 | 818,049 | 4,725.9 |

18 和 20 的远格确实参与阴影；关闭远格投影时，可见三角面数保持原值。21 的远格没有进入该相机，关掉远格或其阴影都保留同组绘制计数。单凭远影无法解释 RTX 在 21 的用时差异。[同矩阵软件实测](native-comparison.json) · [父版逐帧](original-gl-paged.json)

云端 Vulkan Forward+ 能运行独立原生窗口。全城全细节冷启动观测 964 秒、峰值常驻约 12 GiB，停止时还没有达到首个可计时的游戏帧。软件设备的这个结果单独留档。修复后硬件帧时仍需在工作站用同一提交回采。[冷启动原始记录](software-forward-cold-start.json) · [驱动输出](software-forward-driver.log) · [公开资源指纹](material-public-readback.json)
