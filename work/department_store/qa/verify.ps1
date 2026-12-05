param([Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Run, [switch]$Art, [int]$LayoutSeed=1205)
$ErrorActionPreference = 'Stop'
$engine = (Resolve-Path "$PSScriptRoot/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64_console.exe").Path
$game = (Resolve-Path "$PSScriptRoot/../game").Path
$runPath = Join-Path $PSScriptRoot $Run
if (Test-Path -LiteralPath $runPath) { throw "Choose a fresh run directory: $runPath" }
$walk = (New-Item -ItemType Directory -Path "$runPath/walk" -Force).FullName
$views = (New-Item -ItemType Directory -Path "$runPath/views").FullName
$seedOption = "--layout-seed=$LayoutSeed"
& $engine --headless --path $game --import
if ($LASTEXITCODE) { throw 'Godot import failed' }
& $engine --headless --fixed-fps 60 --path $game --log-file "$walk/engine.log" --script "$PSScriptRoot/verify_walk.gd" -- $walk $seedOption --layout-checks
if ($LASTEXITCODE) { throw "Inspect $walk" }
& $engine --headless --fixed-fps 60 --path $game --script "$PSScriptRoot/wall_joints.gd" -- $walk $seedOption
if ($LASTEXITCODE) { throw "Inspect $walk/wall_joints.json" }
& $engine --resolution 1280x720 --disable-vsync --path $game --log-file "$views/engine.log" --script "$PSScriptRoot/views.gd" -- $views $seedOption
if ($LASTEXITCODE) { throw "Inspect $views" }
& $engine --resolution 1280x720 --disable-vsync --path $game --script "$PSScriptRoot/receiving_end.gd" -- "$runPath/wall_motion" $seedOption
if ($LASTEXITCODE) { throw "Inspect $runPath/wall_motion" }
if ($Art) {
    & $engine --resolution 1280x720 --fixed-fps 60 --disable-render-loop --path $game --script "$PSScriptRoot/verify_walk.gd" -- "$runPath/walk_views" --walk-photos $seedOption --layout-checks
    if ($LASTEXITCODE) { throw "Inspect $runPath/walk_views" }
    & $engine --resolution 1280x720 --disable-vsync --path $game --script "$PSScriptRoot/finish_review.gd" -- "$runPath/art" $seedOption
    if ($LASTEXITCODE) { throw "Inspect $runPath/art" }
}
