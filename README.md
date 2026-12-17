# 山城百货 · 打烊时分

本仓库保留《山城百货》的玩法提案、三层商场工程、美术制作源、测试记录和历史试玩包。开发过程从最初的室内躲猫猫提案开始，共保留 48 个历史版本。

## 运行游戏

使用 Git LFS 拉取资源，再用 Godot 4.6.3 打开 [work/department_store/game/project.godot](work/department_store/game/project.godot)。等待资源导入完成后按 F5 进入联机菜单。想单独逛商场，可以运行同目录的 walk.tscn。

```powershell
git lfs install
git clone https://github.com/2017112429yinjiu/chongqingking.git
Set-Location chongqingking
git lfs pull
godot --headless --path work/department_store/game --import
godot --path work/department_store/game
```

仓库中的 Windows 启动脚本和打包脚本从 `work/tools/godot-4.6.3` 读取 Godot。该工具目录由本机提供。只用 Godot 编辑器时可以直接打开项目。

## 内容索引

- [玩法规格](docs/next-project/SPEC.md)与[场景、联机和试玩记录](docs/next-project/department-store)
- [工程和制作源](work/department_store)与[历史试玩包](outputs)。联机时使用匹配的客户端和服务端版本。
- [材质来源和原图校验值](work/department_store/source/finishes/sources.json)。制作脚本会从 `work/assets_incoming` 和 `work/project` 读取字体、贴图与来源记录，原相对路径已保留。
- [商品美术来源](work/department_store/source/finishes/shop_art_sources.json)、[音乐](work/department_store/source/music_credits.json)、[音效](work/department_store/source/sfx_credits.json)和[字体许可](work/assets_incoming/r20_noto/LICENSE.txt)。

各项第三方资源适用各自的许可。本仓库没有为整个项目授予统一的开源许可。
