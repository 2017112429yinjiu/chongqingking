[CmdletBinding()]
param(
    [string]$Godot = "godot",
    [string]$OutputDirectory = "",
    [switch]$Compatibility
)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "../../../../..")).Path
$Game = Join-Path $Root "work/project/chongqing_godot_v05"
$Version = (& $Godot --version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $Version -notmatch '^4\.6\.3[.\-]') { throw "Godot 4.6.3 required. Found $Version" }
if (!$OutputDirectory) { $OutputDirectory = Join-Path $env:TEMP ("cq-dec03-" + (Get-Date -Format yyyyMMdd-HHmmss)) }
if (Test-Path $OutputDirectory) { throw "Choose a fresh output directory: $OutputDirectory" }
$null = New-Item -Type Directory -Path $OutputDirectory
$OutputDirectory = (Resolve-Path $OutputDirectory).Path
$PriorQA = $env:CQ_QA_DIR
$Results = @()
$Scene = "work/scene_r24/district_refresh/player_return22"
$Render = if ($Compatibility) { "gl_compatibility" } else { "forward_plus" }
function Invoke-Case([string]$Name, [string]$Script, [bool]$Draw, [string[]]$ExtraArgs) {
    $Dir = Join-Path $OutputDirectory $Name
    $null = New-Item -Type Directory -Path $Dir
    $env:CQ_QA_DIR = $Dir
    $View = if ($Draw) { @("--rendering-method", $Render, "--resolution", "800x500", "--disable-vsync", "--disable-render-loop") } else { @("--headless") }
    $Arguments = @($View) + @("--fixed-fps","60","--audio-driver","Dummy","--path",$Game,"--log-file",(Join-Path $Dir "engine.log"),"--script",(Join-Path $Root "$Scene/$Script"),"--","--explore-500","--day-one-test","--qa-still-frames","--qa-no-sun-shadows","--qa-dir=$Dir") + @($ExtraArgs)
    $Arguments | ConvertTo-Json | Set-Content -Encoding utf8 (Join-Path $Dir "arguments.json")
    & $Godot @Arguments 2>&1 | Out-File -Encoding utf8 (Join-Path $Dir "console.log")
    $Status = $LASTEXITCODE
    $Report = Get-ChildItem $Dir -Filter "*.json" | Where-Object { $_.Name -ne "arguments.json" }
    $script:Results += [PSCustomObject]@{ name=$Name; exit_code=$Status; renderer=$(if($Draw){$Render}else{"headless"}); reports=@($Report.Name); png=@(Get-ChildItem $Dir -Filter "*.png").Count }
    $script:Results | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $OutputDirectory "summary.json")
}
try {
    & $Godot --headless --editor --path $Game --import --log-file (Join-Path $OutputDirectory "import.log")
    if ($LASTEXITCODE) { throw "Godot resource import returned $LASTEXITCODE" }
    Invoke-Case "contacts-walks-lod" "dec03_feedback/survey.gd" $false @("--player-return=school-front")
    Invoke-Case "street-and-court" "school_court/walk.gd" $true @("--player-return=school-front")
    Invoke-Case "fixed-world-cameras" "dec03_feedback/capture.gd" $true @("--player-return=school-front")
    Invoke-Case "low-side-back" "dec03_feedback/capture.gd" $true @("--player-return=school-front","--detail-cameras")
    Invoke-Case "school-street-registered" "dec03_feedback/evidence/school-street/capture.gd" $true @("--player-return=school-front")
    $WallGuide = Join-Path $Root "$Scene/school_sidewalk/wall-rays.json"
    Invoke-Case "original-wall-pixels" "school_sidewalk/surface_probe.gd" $false @("--grid-guide=$WallGuide")
    Invoke-Case "east-foot-full" "dec03_feedback/evidence/east-foot/probe.gd" $true @("--player-return=school-front","--qa-full-detail","--expect-east-foundation")
    Invoke-Case "east-foot-paged" "dec03_feedback/evidence/east-foot/probe.gd" $true @("--player-return=school-front","--expect-east-foundation")
    Invoke-Case "r066" "matijie_r066/walk.gd" $false @("--refresh-plot=matijie-r066")
    if (@($Results | Where-Object { $_.exit_code -ne 0 -or $_.reports.Count -eq 0 }).Count) { throw "A recorded case failed. See $OutputDirectory" }
} finally {
    $env:CQ_QA_DIR = $PriorQA
}
Write-Output $OutputDirectory
