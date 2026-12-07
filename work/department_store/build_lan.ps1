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
解压整个文件夹，双击「开始游戏」。一人创建房间，其余人填写房主界面的局域网 IPv4 地址加入。房主满三人可开局。游戏端口为 UDP 24735。
双击「单人漫游」可以用 WASD 行走，鼠标环顾。按 1 看一楼「开柜展销」和二楼「分桌品茶」，按 2 看一楼「集中补货」和二楼「拼桌茶叙」。两座室内楼梯都能上三楼钟表、书刊和旅行用品部。停在同一处切换可以对照两套陈设，联机每轮另抽满柜、疏摆和空位。
藏方每轮随机变成 15 种百货物件之一。三楼可在箱包展台、书刊矮台和伞架混入同款旅行箱、画报或晴雨伞，空位每轮改变。准备时屏幕会提示这种物品通常摆在哪里。货架上留有能跳进去的空格，玻璃柜的备货踏板可以垫脚。靠近同款，转好方向，按 E 落位。
WASD 移动，鼠标环顾。躲藏者按 R 转向、空格跳、E 落位或起身、P 补画、F 发动职业技能；抓捕者用鼠标左键贴标。Esc 打开菜单。
本包使用随附的 Godot 4.6.3 官方 Windows x64 程序运行已导入的游戏包。纹理及字体来源见随附署名文件。
'@ | Set-Content -LiteralPath "$stage/试玩说明.txt" -Encoding utf8BOM
& $engine --headless --main-pack "$stage/DepartmentStore.pck" --quit-after 12 --log-file "$stage/smoke.log"
if($LASTEXITCODE -or (Select-String -Path "$stage/smoke.log" -Pattern 'ERROR')){throw "Inspect $stage/smoke.log"}
$files=Get-ChildItem -LiteralPath $stage -File | Where-Object Name -ne 'smoke.log'
Compress-Archive -LiteralPath $files.FullName -DestinationPath $archive -CompressionLevel Fastest
Get-FileHash -LiteralPath $archive
