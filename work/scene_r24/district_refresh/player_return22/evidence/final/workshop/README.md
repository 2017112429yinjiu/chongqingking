# 修车台与街口的联合候选复测

Godot 4.6.3、Mesa llvmpipe，正常首班场景装入 25 格包。两台固定相机依次等到附近五格齐备后各保存 800×500 的原生帧。两台相机的视图与投影矩阵均与 034207b3 的登记值完全一致。

[原先穿模的机位](../../../../acceptance/south/refinement/after/00-tools-service-close.png) · [联合候选同机位](00-tools-service-close.png) · [玩家可达的斜近景](00-tools-reachable-diagonal.png) · [相机、像素与指纹](same-view.json)

在发布 GLB 上重测，父版台面与柱脚包边重叠 0.425 米。现台面与柱脚净距 0.720 米，四腿分别 1.597、1.861、0.793、1.241 米，台钳 1.148 米。原柱间净宽 3.690 米，工作台至原维修柜边缘留 0.555 米。五个工具和工作台网格在 Blender 4.3.2 重开，12 个材质表面各有实际 UV 与已解析图像。游戏实测也复核了色图、法线及粗糙度绑定。[导出几何](clearances.json) · [Blender 源实测](blender-reopen.json) · [工作台与工具制作源码](../../../../acceptance/south/repair_bench.py)

角色从原街肩走入 14.881 米，操作 E 到标准胎压 2.4 bar。重复 E 后车辆及钱包仍保持原值。抵达看清台钳的脚点并走回 2.605 米，继续入后院 12.864 米，再走 28.097 米回到同一街口，13/13 项通过。[正常玩家操作与实时材质抽查](normal-tyres-and-court.json) · [四个历史南线方向的同参复测](../south-exact-comparison.json)

使用正常 play.sh 从玩家可达的斜近脚点冷启动 6c57e704。软件渲染首段每隔约四秒检查窗口，先后 3 次采到启动画面。125.51 秒采到带 HUD 的修车现场，台钳、桌腿、柱脚分别与已发布同眼对照相关 1.000、1.000、0.99997。该次预览在截图后关闭，供全路巡检使用同一设备。[普通玩家窗口原生图](normal-window-preview.png) · [窗口与渲染器](normal-window-observation.json) · [采样](normal-window-first-frames.json)

## 本次正常试玩窗口

游戏 0e0855d7 从同一斜近脚点冷启动，231.18 秒采到带 HUD 的工作台。可见窗口为 800×450，由原 play.sh 启动。[实际窗口](../normal-game-window.png) · [设备、进程与采样时间](../window.json)
