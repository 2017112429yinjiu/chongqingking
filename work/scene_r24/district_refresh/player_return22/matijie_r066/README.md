# 马蹄街 R066 · 格 22

OSM way 59146654 经过马蹄街下坡弯道。2023-05-15 三个连续摄影站沿街道从北往南排列。每一眼的 ENU、方向 192°、水平目标、68° 垂直视场、设备高度 2.32 米和现场链接见 [stations.json](stations.json)。游戏沿用原工程控制点与高度基准。摄影车与地图中心线在弯内的横距分别约 0.13、3.14、5.04 米。地图中心线提供道路走向，接头和墙脚另以街眼及原有通路约束。

在工程根目录设置 `CQ_QA_DIR` 为新目录，以 Godot 4.6.3 运行以下命令。三站每站横量 36 米，间隔 0.25 米。输出收录逐点碰撞层、侧向四档首碰和 2 至 30 米视距标尺。格号以玩家 1 至 25 编号。

```sh
godot --headless --fixed-fps 60 --path work/project/chongqing_godot_v05 \
  --script work/scene_r24/district_refresh/player_return22/matijie_r066/survey.gd -- --explore-500
```
