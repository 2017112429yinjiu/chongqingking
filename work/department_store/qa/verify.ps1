param([Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Run)
$ErrorActionPreference = 'Stop'
$engine = (Resolve-Path "$PSScriptRoot/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64_console.exe").Path
$game = (Resolve-Path "$PSScriptRoot/../game").Path
$runPath = Join-Path $PSScriptRoot $Run
if (Test-Path -LiteralPath $runPath) { throw "Choose a fresh run directory: $runPath" }
$walk = (New-Item -ItemType Directory -Path "$runPath/walk" -Force).FullName
$views = (New-Item -ItemType Directory -Path "$runPath/views").FullName
& $engine --headless --path $game --import
if ($LASTEXITCODE) { throw 'Godot import failed' }
& $engine --headless --fixed-fps 60 --path $game --log-file "$walk/engine.log" --script "$PSScriptRoot/verify_walk.gd" -- $walk
if ($LASTEXITCODE) { throw "Inspect $walk" }
& $engine --headless --fixed-fps 60 --path $game --script "$PSScriptRoot/wall_joints.gd" -- $walk
if ($LASTEXITCODE) { throw "Inspect $walk/wall_joints.json" }
& $engine --resolution 1280x720 --disable-vsync --path $game --log-file "$views/engine.log" --script "$PSScriptRoot/views.gd" -- $views
if ($LASTEXITCODE) { throw "Inspect $views" }
