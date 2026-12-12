param([Parameter(Mandatory)][string]$Destination)
$ErrorActionPreference='Stop'
$archive=[IO.Path]::GetFullPath($Destination)
if(Test-Path -LiteralPath $archive){throw 'Choose a new archive name'}
$null=[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($archive))
$stage=New-Item -Type Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ("store-lan-"+[guid]::NewGuid().ToString('N')))
$toolDir=(Resolve-Path "$PSScriptRoot/../tools/godot-4.6.3").Path
$engine=Join-Path $toolDir 'Godot_v4.6.3-stable_win64_console.exe'
$game=(Resolve-Path "$PSScriptRoot/game").Path
& $engine --headless --path $game --import
if($LASTEXITCODE){throw 'Import failed'}
& $engine --headless --path $game --export-pack 'Windows LAN' "$stage/DepartmentStore.pck"
if($LASTEXITCODE -or !(Test-Path "$stage/DepartmentStore.pck")){throw 'PCK export failed'}
Copy-Item -LiteralPath "$toolDir/Godot_v4.6.3-stable_win64.exe" -Destination $stage
& $engine --headless --path $game --script "$PSScriptRoot/source/engine_credits.gd" -- "$stage/Godot-Licenses.txt"
if($LASTEXITCODE){throw 'Engine credits export failed'}
Copy-Item -LiteralPath "$PSScriptRoot/source/finishes/sources.json" -Destination "$stage/Surface-credits.json"
Copy-Item -LiteralPath "$PSScriptRoot/source/finishes/shop_art_sources.json" -Destination "$stage/Shop-art-credits.json"
Copy-Item -LiteralPath "$PSScriptRoot/source/music_credits.json" -Destination "$stage/Music-credits.json"
Copy-Item -LiteralPath "$PSScriptRoot/source/sfx_credits.json" -Destination "$stage/Sound-credits.json"
Copy-Item -LiteralPath "$PSScriptRoot/source/cat22/credits.json" -Destination "$stage/Cat-credits.json"
Copy-Item -LiteralPath "$PSScriptRoot/../assets_incoming/r20_noto/LICENSE.txt" -Destination "$stage/Font-OFL.txt"
@'
@echo off
start "" "%~dp0Godot_v4.6.3-stable_win64.exe" --main-pack "%~dp0DepartmentStore.pck"
'@ | Set-Content -LiteralPath "$stage/开始游戏.cmd" -Encoding ascii
@'
@echo off
start "" "%~dp0Godot_v4.6.3-stable_win64.exe" --main-pack "%~dp0DepartmentStore.pck" res://walk.tscn
'@ | Set-Content -LiteralPath "$stage/单人漫游.cmd" -Encoding ascii
$nearby=Get-Content -LiteralPath "$game/nearby_score.json" -Raw | ConvertFrom-Json
$nearbyRule="与存活敌方相距 $($nearby.radius_m) 米以内、高差不超过 $($nearby.max_height_difference_m) 米且无遮挡时，水平移动每满 $($nearby.meters_per_point) 米得 1 分。"
$guide=@'
山城百货 · 联机试玩
完整解压后双击「开始游戏.cmd」。和朋友一起玩时，每个人在主菜单点「进入上海服」即可，昵称选填。首位玩家加入后最多等 30 秒，三人到齐可提前开局，人数不足时由 AI 补齐。多人局每场四轮，每轮重抽身份和职业。
独自试玩可点「单人练习 · 与 AI 对局」。想指定首轮身份，点「创建局域网房间」→「用 AI 补到 3 人」，可选「我来抓」「我来躲」或直接选一个职业，再开始对局。
在同一局域网自建房时，朋友点「加入局域网房间」，输入房主界面显示的 IPv4 地址，再点「连接房间」。房主可在大厅添加或移除 AI，真人和 AI 合计 3 至 16 人。游戏端口为 UDP 24735。自由漫游时按 Esc 可返回主菜单。
双击「单人漫游」可以用 WASD 行走，鼠标环顾。按 1 看一楼「开柜展销」和二楼「分桌品茶」，按 2 看一楼「集中补货」和二楼「拼桌茶叙」。主楼梯上三楼先到渝州钟表行，后勤楼梯上来是旅行箱包部。山城书社和文化用品部隔走廊相望。四家店都有侧门，可从店内绕回楼梯。停在同一处切换可以对照两套陈设，联机每轮另抽满柜、疏摆和空位。
除躲猫猫专家外，藏方每轮从三张货品卡中选一件。点击卡上的物品名或按 1 / 2 / 3 确认，每格可单独重抽一次。选物占用 45 秒准备期的头 10 秒，到时自动选当前第一格。卡面显示实物和适合的货区。靠近同款货品，转好朝向，按 E 落位。
落位后按 Q 灵魂出窍。WASD 飞行，空格 / Ctrl 升降，Shift 加速，V 依次查看在场玩家。再按 Q 回到本体，本体受击也会立即回身。
抽到伪装师后，按 F 变成原身高五分之一的小人。小人按 P 会在当前位置定身并打开画板，也可以先按 E 落位。左键直接画在身体上，空格或 Alt 加单击从现场吸色，采样写入当前色格。调色簿有三组自命名配色，每组六格，可用 Ctrl+1 至 6 换色。可调覆盖率、金属、粗糙与自发光，点保存可在下次进店复用。C 收起调色簿，右键拖动环看，滚轮缩放。可铺底色、换三种笔宽、撤销或清空。1 / 2 / 3 选站、蹲、卧，R 或 Shift+R 转动本体，V 退远试藏，再按 P 收笔。身体绘画是伪装师专属能力。
躲猫猫专家全轮是一只橘白猫，可以多挨一枪。站定转动视角时，眼睛先看向一侧，头和耳朵会跟过去。复制专家按 F 在原地留下同款货，每轮两次。模型专家按 F 随机换成另一件能放下的货，每轮一次。验货员按住 F 抽检 6 米内同一柜台的 2–4 件同款货，稳住 1.5 秒即可查看整组结果，12 秒后可再用。火力大师按 F 立即从备弹补满弹匣，冷却 18 秒。平时射速翻倍，在剩余 45 秒进入个人火力全开。
双方用 WASD 移动、Shift 奔跑、空格跳跃，再按一次空格可二段跳。躲藏者用 R 转向、E 落位或起身、F 发动职业技能。开门后按 T 吹口哨，可连续吹响。每名玩家首次吹响加 5 分，之后距离上次得分满 5 秒再吹才能再次得分。正式搜捕共 4 分钟。抓捕者左键发射霰弹，每匣 6 发，另有 30 发备弹。R 换弹需 2 秒，空匣自动换，36 发全用完后自动换拳。每发 8 丸，命中部位和丸数决定伤害，空击不扣血。最后 30 秒自动恢复无限弹，可按住左键双倍射速连发。Esc 打开菜单。躲藏者跳起时按 E 悬停，再按 E 下落。按住 Tab 查全场排名，H 重看职业图解。搜捕剩 2 分钟时货品重新变形。{{nearby_rule}}
主菜单和房间大厅循环播放《Department Store Hunt》。每轮 45 秒躲藏准备播放《Door Almost Open》，开门搜捕时切换到《Silent Step》。火力大师在倒数 45 秒先听到《Final Four-Note Dash》，其余人在倒数 30 秒加入。原版从 0:22、副版从 1:20 起播，火力大师在 0:30 继续播放本轮曲目。躲藏方获胜时播放《Victory Wink》，抓捕方获胜时播放《Victory Shop Motif》。
本包使用随附的 Godot 4.6.3 官方 Windows x64 程序运行已导入的游戏包。纹理及字体来源见随附署名文件。
'@
$guide.Replace('{{nearby_rule}}',$nearbyRule) | Set-Content -LiteralPath "$stage/试玩说明.txt" -Encoding utf8BOM
# Exercise the Windows game's audio driver even when the smoke run has no window.
& $engine --headless --audio-driver WASAPI --main-pack "$stage/DepartmentStore.pck" --max-fps 60 --quit-after 120 --log-file "$stage/smoke.log"
if($LASTEXITCODE -or (Select-String -Path "$stage/smoke.log" -Pattern 'ERROR')){throw "Inspect $stage/smoke.log"}
$files=Get-ChildItem -LiteralPath $stage -File | Where-Object Name -ne 'smoke.log'
Compress-Archive -LiteralPath $files.FullName -DestinationPath $archive -CompressionLevel Fastest
Get-FileHash -LiteralPath $archive
