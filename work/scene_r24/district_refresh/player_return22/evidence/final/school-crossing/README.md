# 42 号原住宅楼梯与街面接头

原楼梯、窗台和坡脚挡墙保留。公开学校入口在旁边的巷道，原住宅输入仍走原来三处目标。在 6c57e704，人物前进 1.397 米撞上脊顶步道的竖面。原失败记录包含碰撞名称、法线、脚点和命令。[原停点](first-blocked-42.json) · [早期楼梯往返](old-published-out-and-back.json)

实测提交 `0e0855d7de294ae7398bf2f75eb646839672596d` 在街侧用有石纹、法线和粗糙度的承托面接近原楼梯。铺面进深 2.10 米，中段净宽 2.50 米，两端沿脊线各渐接 1.95 米。游戏人物从原脚点走出 8.043 米，并沿同一组点返回 8.010 米，两向各到 2/2 个目标。沿脊线另走 30.054 和 30.046 米，实测 19 个路面支承。另行检查了学校巷口的去回。[已安装场景的原输入](installed-original-route.json) · [纵走支承](walk-along-ridge.json) · [Blender 重开](blender-reopen.json)

同一组原脚点和 1189 个局部格点在改前、改后共比对 1216 对物理柱。新增的石坡在 174 处补上承托；这些游戏尺寸用来衔接既有高程。两幅 800×500 画面沿用同一矩阵、光线和候选分块设置。[脚点断面](sampled-foot-heights.json) · [两机位矩阵和差异](same-cameras.json) · [实测值](result.json)

| 玩家视角 | 6c57e704 | 修后 |
|---|---|---|
| 街边往阶脚看 | [旧街边](residential-42-roadside-before.png) | [新街边](residential-42-roadside-after.png) |
| 原楼梯回望街边 | [旧回望](residential-42-return-before.png) | [新回望](residential-42-return-after.png) |
