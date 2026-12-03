[CmdletBinding()]
param([string]$Godot="godot", [string]$OutputDirectory="", [switch]$Compatibility)
$ErrorActionPreference="Stop"
$Repo=(Resolve-Path (Join-Path $PSScriptRoot "../../../../..")).Path
$Game=Join-Path $Repo "work/project/chongqing_godot_v05"
$Version=(& $Godot --version | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or $Version -notmatch '^4\.6\.3[.\-]') { throw "Godot 4.6.3 required. Found $Version" }
if (!$OutputDirectory) { $OutputDirectory=Join-Path ([IO.Path]::GetTempPath()) ("cq-school-street-side-"+(Get-Date -Format "yyyyMMdd-HHmmss")) }
if (Test-Path $OutputDirectory) { throw "Choose a fresh output directory: $OutputDirectory" }
$null=New-Item -Type Directory -Path $OutputDirectory
$Root=(Resolve-Path $OutputDirectory).Path
$Renderer=if ($Compatibility) {"gl_compatibility"} else {"forward_plus"}
$Previous=$env:CQ_QA_DIR
$Summary=@()
function Invoke-Run([string]$Name,[string]$Script,[bool]$Draw,[string[]]$Flags) {
    $Dir=Join-Path $Root $Name
    $null=New-Item -Type Directory -Path $Dir
    $env:CQ_QA_DIR=$Dir
    $Render=if ($Draw) {@("--rendering-method",$Renderer,"--resolution","800x500","--disable-vsync","--disable-render-loop")} else {@("--headless")}
    $ArgsList=@($Render)+@("--fixed-fps","60","--audio-driver","Dummy","--path",$Game,"--log-file",(Join-Path $Dir "engine.log"),"--script",(Join-Path $PSScriptRoot $Script),"--","--explore-500","--day-one-test","--qa-still-frames","--qa-no-sun-shadows","--qa-dir=$Dir") + $Flags
    $ArgsList | ConvertTo-Json | Set-Content (Join-Path $Dir "arguments.json") -Encoding utf8
    & $Godot @ArgsList 2>&1 | Out-File (Join-Path $Dir "console.log") -Encoding utf8
    $Code=$LASTEXITCODE
    $script:Summary += [PSCustomObject]@{name=$Name;exit_code=$Code}
    $script:Summary | ConvertTo-Json | Set-Content (Join-Path $Root "summary.json") -Encoding utf8
    if ($Code -ne 0) { throw "Godot returned $Code for $Name" }
}
try {
    & $Godot --headless --editor --path $Game --import --log-file (Join-Path $Root "import.log")
    if ($LASTEXITCODE -ne 0) { throw "Editor import failed" }
    Invoke-Run "street-paged" "views.gd" $true @("--player-return=school-front")
    Invoke-Run "street-full" "views.gd" $true @("--player-return=school-front","--qa-full-detail")
    foreach ($Name in @("street-paged","street-full")) {
        & python (Join-Path $PSScriptRoot "measure_views.py") (Join-Path $Root $Name) --expect-readable
        if ($LASTEXITCODE -ne 0) { throw "Visible-area check failed for $Name" }
    }
    Invoke-Run "gate-to-lower-court" "walk.gd" $false @("--player-return=school-front")
    Invoke-Run "street-shoulder-to-court" "walk.gd" $false @("--player-return=school-street-side","--from-street-side")
    Invoke-Run "upper-court-return" "../school_court/walk.gd" $false @("--player-return=school-front")
} finally { $env:CQ_QA_DIR=$Previous }
Write-Output $Root
