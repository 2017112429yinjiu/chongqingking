# 第 24 格制作提交的 R24 原生巡检

制作提交 `40e8d058694c95b585470f0d8c51df6be3ce7dd5`。玩家沿原道路去程通过 26/26 个方向，回程通过 26/26 个方向。教练路线完成 28/28 段，实骑 3454.04 米。[逐项数值及保留的失败](results.json) · [全部原始运行、截图和命令](official-runs.zip)

地面方格 10,000 点，道路断面 16,004 点。与先前同查询对照，方格和断面分别有 0、0 处首碰高度变化。本次各有 240、48 个短投射未命中。

北缘旧高度复核上次有 260 条失败，本轮 260 条，含 222 个方格和 38 个断面，新增 0 条，已恢复 0 条。正常北口双向 8 目标，结果为到达。 上游汇总脚本退出码为 1。

Godot 4.6.3 运行原 GDScript，每向三批道路。Linux 原生画面采用 OpenGL Compatibility 与 Mesa llvmpipe。原计时脚本取得 450 个帧间隔样本。逐帧耗时的第 95 百分位为switchback 25.10 秒、crossing 35.68 秒、301 31.35 秒。窗口 (1152, 648)，内部视口 (692.0, 389.0)。 另一次逐帧实绘补测取得 24 个样本，各机位帧间隔中位数为switchback 23.55 秒、crossing 31.95 秒、301 24.57 秒。 软件计时仅描述此云端主机。

| 项目 | 进程退出码 | 通过数量 |
|---|---:|---:|
| ground | 0 | 见逐项记录 |
| pavement | 0 | 10/10 |
| sections | 0 | 3/3 |
| teaching | 0 | 85/85 |
| save_resume | 0 | 4/4 |
| counter | 0 | 7/7 |
| single | 0 | 8/8 |
| lunch | 0 | 35/35 |
| market | 0 | 5/5 |
| repair | 0 | 10/10 |
| north | 2 | 45/305 |
| ride | 0 | 28/28 |
| turns | 0 | 7/7 |
| older_crossings | 0 | 19/19 |
| junction_profiles | 0 | 67/67 |
| sites | 0 | 15/15 |
| home | 0 | 13/13 |
| bridge | 0 | 42/42 |
| restore | 0 | 5/5 |
| software-frame-intervals | 0 | 见逐项记录 |
| timing | 0 | 见逐项记录 |
| player_out_0 | 0 | 9/9 |
| player_out_1 | 0 | 9/9 |
| player_out_2 | 0 | 8/8 |
| player_back_0 | 0 | 9/9 |
| player_back_1 | 0 | 9/9 |
| player_back_2 | 0 | 8/8 |

## 重跑

在 Linux 检出中准备可执行的 Godot 4.6.3、Blender 4.3.2 及 Xvfb。从仓库根目录执行以下命令。每次采用新目录，逐个原始退出码保存在各项目的 exit-code.txt。

```bash
qa=$(mktemp -d)
runner=work/scene_r24/district_refresh/acceptance/combined/verify-linux.sh
export GODOT_BIN=godot BLENDER_BIN=blender LIBGL_ALWAYS_SOFTWARE=1
export CQ_R24_VISUAL_LIMIT=3600 CQ_R24_TIMING_LIMIT=28800
for phase in initialize roads state visual software-timing timing report
do
    case "$phase" in
        software-timing|timing) export LP_NUM_THREADS=4 ;;
        *) export LP_NUM_THREADS=2 ;;
    esac
    bash "$runner" "$qa" "$phase"
done
```

Windows 沿用原始入口 `district_patrol/verify.ps1 -AllRoads -Timing`。本页计数来自上述 Linux 引擎运行。
