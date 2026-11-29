# 22 处组合场景的固定画面

同一套游戏资源及 25 格加载包的制作提交为 `0e0855d7de294ae7398bf2f75eb646839672596d`。每一站等待当前镜头的五个近景格装入，再使用 Godot 4.6.3、OpenGL Compatibility、Mesa llvmpipe 和 960×540 的视口出图。Windows 原图保留原始分辨率、HUD 和字节。

| 图号 | 组合场景原生帧 | 父版 / 该批改后大于 12 的像素 | 组合 / 该批改后大于 12 的像素 |
|---|---|---:|---:|
| 01 | [01-bedroom](01-bedroom.png) | 35,214 | 0 |
| 02 | [02-school-approach](02-school-approach.png) | 52,939 | 14,807 |
| 03 | [03-retaining-display](03-retaining-display.png) | 8,174 | 346 |
| 04 | [04-registered-footway](04-registered-footway.png) | 103,510 | 275 |
| 05 | [05-mapped-window](05-mapped-window.png) | 46,246 | 0 |
| 06 | [06-blue-awning-lane](06-blue-awning-lane.png) | 53,684 | 0 |
| 07 | [07-rear-stair](07-rear-stair.png) | 30,603 | 0 |
| 08 | [08-washroom](08-washroom.png) | 42,899 | 0 |
| 09 | [09-undercroft](09-undercroft.png) | 83,732 | 0 |
| 10 | [10-core-end-wall](10-core-end-wall.png) | 250,061 | 841 |
| 11 | [11-drain-and-upper-lane](11-drain-and-upper-lane.png) | 118,084 | 36,054 |
| 12 | [12-mailboxes](12-mailboxes.png) | 46,452 | 0 |
| 13 | [13-player-gallery](13-player-gallery.png) | 2,337 | 0 |
| 14 | [14-garden-verge](14-garden-verge.png) | 83,409 | 74 |
| 15 | [15-elevation-2](15-elevation-2.png) | 69,098 | 0 |
| 16 | [16-registered-tunnel](16-registered-tunnel.png) | 99,838 | 62 |
| 17 | [17-rail-abutment](17-rail-abutment.png) | 35,145 | 4,662 |
| 18 | [18-green-span](18-green-span.png) | 58,766 | 14 |
| 19 | [19-under-span](19-under-span.png) | 270,618 | 768 |
| 20 | [20-guoco-passage](20-guoco-passage.png) | 84,756 | 1,283 |
| 21 | [21-arcade-doors](21-arcade-doors.png) | 102,017 | 0 |
| 22 | [22-south-shop](22-south-shop.png) | 25,920 | 147,145 |

差值取每个像素 RGB 三个通道的最大绝对差。分区远景的细节层级、相邻后续批次和最终接头都可能反映在最后一列。每张图的原件、分辨率、字节 SHA、视图和投影矩阵均已逐项复查。[矩阵](matrices.json) · [逐图人眼与五格就绪记录](resident-views.json) · [原件 SHA 和逐像素计数](../picture-comparison.json)
