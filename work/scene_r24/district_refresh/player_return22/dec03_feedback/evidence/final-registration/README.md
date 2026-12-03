# 同一提交的完整目录巡检

制作提交 `99ce6fe25921b20fd2f4427b80f717dba4ab4cba`。Godot 4.6.3-stable (official) 重新导入工程。通过 PowerShell 7.6.10 在 Linux 原样执行 [verify.ps1](../../verify.ps1) 的九项检查。原生绘图使用 Compatibility 和 llvmpipe (LLVM 19.1.7, 256 bits)。采集到 41 张 PNG。

| 入口 | 退出码 | 检查数 | 原始画面 |
|---|---:|---:|---|
| contacts-walks-lod | 0 | 65 | 物理或像素射线记录 |
| street-and-court | 0 | 25 | [01-street](../school-walk/01-street.png) · [02-left-facing-open-gates](../final-registration/street-and-court/02-left-facing-open-gates.png) · [03-just-inside](../school-walk/03-just-inside.png) · [04-court-and-hoop](../school-walk/04-court-and-hoop.png) · [05-arcade-look-back](../school-walk/05-arcade-look-back.png) · [06-return-to-street-gate](../school-walk/06-return-to-street-gate.png) · [07-back-at-left-turn](../school-walk/07-back-at-left-turn.png) · [08-street-look-back](../school-walk/08-street-look-back.png) · [fixed-along-wall](../school-walk/fixed-along-wall.png) · [fixed-front-walk](../school-walk/fixed-front-walk.png) |
| fixed-world-cameras | 0 | 见原始记录 | [01-court](../after/01-court.png) · [02-rear](../after/02-rear.png) · [02-street-side](../after/02-street-side.png) · [03-stair-return](../final-registration/fixed-world-cameras/03-stair-return.png) · [04-thin-end](../after/04-thin-end.png) · [04-wall-up](../final-registration/fixed-world-cameras/04-wall-up.png) · [05-tree-foot](../after/05-tree-foot.png) · [06-east-rear](../after/06-east-rear.png) · [07-rail](../final-registration/fixed-world-cameras/07-rail.png) · [08-south-shell](../after/08-south-shell.png) · [09-turn](../after/09-turn.png) · [10-east-foot](../final-registration/fixed-world-cameras/10-east-foot.png) · [10-west-foot](../after/10-west-foot.png) · [11-walled-lane](../final-registration/fixed-world-cameras/11-walled-lane.png) · [far-district](../final-registration/fixed-world-cameras/far-district.png) |
| low-side-back | 0 | 见原始记录 | [01-exterior-long](../final-registration/low-side-back/01-exterior-long.png) · [02-outside-wing](../after/02-outside-wing.png) · [05-root-low](../after/05-root-low.png) · [07-rail-side](../after/07-rail-side.png) · [09-landing-side](../after/09-landing-side.png) · [10-foot-low](../after/10-foot-low.png) · [11-lane-back](../after/11-lane-back.png) · [11-lane-eye](../final-registration/low-side-back/11-lane-eye.png) |
| school-street-registered | 0 | 见原始记录 | [along-wall](../school-walk/fixed-along-wall.png) · [front-walk](../school-walk/fixed-front-walk.png) |
| original-wall-pixels | 0 | 见原始记录 | 物理或像素射线记录 |
| east-foot-full | 0 | 15 | [10-east-low](../east-foot/after-paged/10-east-low.png) · [10-east-oblique](../east-foot/after-paged/10-east-oblique.png) · [10-east-wide-grounded](../east-foot/after-paged/10-east-wide-grounded.png) |
| east-foot-paged | 0 | 18 | [10-east-low](../east-foot/after-paged/10-east-low.png) · [10-east-oblique](../east-foot/after-paged/10-east-oblique.png) · [10-east-wide-grounded](../east-foot/after-paged/10-east-wide-grounded.png) |
| r066 | 0 | 40 | 物理或像素射线记录 |

R066 保留 16 种原登记材质的全部要求。实测两个构件组共 79 个表面。接地树池在 Dec03MatiHousingAndEdges 中读到颜色、法线、粗糙度与有效 UV。18 段去回均到达。校门薄片在原 30 个像素处的可见和物理首碰各为 0。

[含机位、路程、首碰和材质路径的结果](results.json) · [PowerShell 原汇总](powershell-summary.json) · [九项原命令、控制台和 JSON](commands-and-reports.zip)

## 马蹄街往返

| 原登记线路 | 去程米 | 回程米 |
|---|---:|---:|
| 主街下行与上行 | 47.101 | 47.208 |
| 下坡与原 OSM 节点 | 12.805 | 12.824 |
| 东侧步带 | 53.731 | 54.349 |
| 原 34 号接头 | 49.069 | 49.224 |
| 原 35 号接头 | 28.659 | 28.387 |

18 段合计 98 个目标，逐段停滞接触为零。持续使用同一玩家，中途重新放置 0 次。

原住宅 42 号梯和 34 号折角梯在各自返向各记录到最长 12 个连续离地物理帧。两条原路线均到达全部目标。

Windows 可直接在试作分支运行同一份 verify.ps1。校前沿街与正面两眼由 [校前采集脚本](../school-street/capture.gd) 读取[原相机矩阵](../school-street/cameras.json)。各入口、继承脚本、控制文件和 SHA-256 见[输入清单](inputs.json)。东楼采样断面在探测脚本中定义。在 Git 中检出本批并还原项目运行所需的 LFS 后即可复跑。
