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
Copy-Item -LiteralPath "$PSScriptRoot/../assets_incoming/r20_noto/LICENSE.txt" -Destination "$stage/Font-OFL.txt"
@'
@echo off
start "" "%~dp0Godot_v4.6.3-stable_win64.exe" --main-pack "%~dp0DepartmentStore.pck"
'@ | Set-Content -LiteralPath "$stage/开始游戏.cmd" -Encoding ascii
@'
@echo off
start "" "%~dp0Godot_v4.6.3-stable_win64.exe" --main-pack "%~dp0DepartmentStore.pck" res://walk.tscn
'@ | Set-Content -LiteralPath "$stage/单人漫游.cmd" -Encoding ascii
@'
山城百货 · 局域网试玩
完整解压后双击「开始游戏.cmd」。点「单人练习 · 与 AI 对局」直接与两名 AI 开始。想指定首轮身份，点「创建房间」→「用 AI 补到 3 人」，选择「我来抓」或「我来躲」后开始对局。多人局每场四轮，每轮重抽身份和职业。
和朋友一起玩时，大家使用同一版试玩包，其余人点「加入房间」，输入房主界面的局域网 IPv4 地址，再点「连接房间」。房主可以在大厅添加或移除 AI，真人和 AI 合计 3 至 16 人。游戏端口为 UDP 24735。自由漫游时按 Esc 可返回主菜单。
双击「单人漫游」可以用 WASD 行走，鼠标环顾。按 1 看一楼「开柜展销」和二楼「分桌品茶」，按 2 看一楼「集中补货」和二楼「拼桌茶叙」。主楼梯上三楼先到渝州钟表行，后勤楼梯上来是旅行箱包部。山城书社和文化用品部隔走廊相望。四家店都有侧门，可从店内绕回楼梯。停在同一处切换可以对照两套陈设，联机每轮另抽满柜、疏摆和空位。
藏方每轮从三张货品卡中选一件。点击卡上的物品名或按 1 / 2 / 3 确认，每格可单独重抽一次。选物占用 35 秒准备期的头 10 秒，到时自动选当前第一格。卡面显示实物和适合的货区。靠近同款货品，转好朝向，按 E 落位。
落位后按 Q 灵魂出窍。WASD 飞行，空格 / Ctrl 升降，Shift 加速，Tab 依次查看在场玩家。再按 Q 回到本体，本体受击也会立即回身。
抽到伪装师后，按 F 变成原身高五分之一的小人。小人落位时按 P 画身体，可以改底色、画色带或价签框、撤销一笔。身体绘画是伪装师专属能力。
WASD 移动，按住 Shift 奔跑，鼠标环顾。躲藏者按 R 转向、空格跳、E 落位或起身、F 发动职业技能。抓捕者用鼠标左键贴标。命中一枪抓获，空击扣 5 生命。最后 30 秒按住左键以双倍射速无限连发，空击免扣。Esc 打开菜单。
主菜单和房间大厅循环播放《Department Store Hunt》。每轮 35 秒躲藏准备播放《Door Almost Open》，开门搜捕时切换到《Silent Step》。最后 30 秒的「火力全开」会轮换两版《Final Four-Note Dash》。躲藏方获胜时播放《Victory Wink》，抓捕方获胜时播放《Victory Shop Motif》。
本包使用随附的 Godot 4.6.3 官方 Windows x64 程序运行已导入的游戏包。纹理及字体来源见随附署名文件。
'@ | Set-Content -LiteralPath "$stage/试玩说明.txt" -Encoding utf8BOM
# Exercise the Windows game's audio driver even when the smoke run has no window.
& $engine --headless --audio-driver WASAPI --main-pack "$stage/DepartmentStore.pck" --max-fps 60 --quit-after 120 --log-file "$stage/smoke.log"
if($LASTEXITCODE -or (Select-String -Path "$stage/smoke.log" -Pattern 'ERROR')){throw "Inspect $stage/smoke.log"}
$files=Get-ChildItem -LiteralPath $stage -File | Where-Object Name -ne 'smoke.log'
Compress-Archive -LiteralPath $files.FullName -DestinationPath $archive -CompressionLevel Fastest
Get-FileHash -LiteralPath $archive
