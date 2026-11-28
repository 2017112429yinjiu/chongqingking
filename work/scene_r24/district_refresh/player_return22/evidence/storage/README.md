# 云端轻量工作法

首次实测持久盘可用 12,357,632 字节，inode 可用 1,961,752 个。两个检出共享 Git 历史，原云端运行目录约 21 GiB。普通 /tmp 与工作树同属 overlay。独立 tmpfs 在 /dev/shm，实际访问该挂载后读到总量 9,441,329,152 字节。针对已结束巡检，按文件签名查找 Godot OpenGL 的 GLSC 二进制，保存原路径、长度和 SHA-256，再逐个压缩到临时盘并解压回读。转移结束时持久盘可用 3,269,902,336 字节。 [逐项统计](receipt.json)

复跑时使用新的 QA 目录保存脚本输出、相机、存档和原生画面。将同版、同后端的 shader_cache 指向独立的可重建缓存目录，对完整 Godot 场景和编辑器导入使用同一个 flock。原始美术、LFS 原件、未提交文件和失败记录保存在持久盘。临时盘重启后由引擎重建着色器。

以下命令适用于已结束的 QA 树。最后一个参数是新的持久盘清单路径。 [缓存转移脚本](../../cold_shader_cache.py)

    python3 cold_shader_cache.py /path/to/closed-qa /dev/shm/cq-closed-glsl /path/to/new-shader-manifest.jsonl
