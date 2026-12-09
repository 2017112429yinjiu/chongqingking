param([Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Run,[string]$PackageDir)
$ErrorActionPreference='Stop'
$qa=(Resolve-Path $PSScriptRoot).Path
$out=Join-Path $qa $Run
if(Test-Path -LiteralPath $out){throw 'Choose a fresh run name'}
$null=New-Item -ItemType Directory -Path $out
$engine=(Resolve-Path "$qa/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64.exe").Path
$source=@('--path',(Resolve-Path "$qa/../game").Path)
if($PackageDir){
    $engine=(Resolve-Path "$PackageDir/Godot_v4.6.3-stable_win64.exe").Path
    $source=@('--main-pack',(Resolve-Path "$PackageDir/DepartmentStore.pck").Path)
}
$pi=[Diagnostics.ProcessStartInfo]::new($engine)
$pi.UseShellExecute=$false
$pi.CreateNoWindow=$true
foreach($arg in ($source+@('--resolution','1080x620','--fixed-fps','60','--quit-after','1800','--log-file',"$out/engine.log",'--script',"$qa/roles20.gd",'--',$out,'--photos'))){
    $pi.ArgumentList.Add($arg)
}
$process=[Diagnostics.Process]::Start($pi)
if(-not $process.WaitForExit(90000)){
    $process.Kill()
    throw "Role check timed out in $out"
}
$checks=Get-Content -Encoding UTF8 -Raw "$out/roles.json" | ConvertFrom-Json
if($process.ExitCode -or ($checks | Where-Object {-not $_.ok}) -or $checks[-1].check -ne 'cat capture plays shop bell' -or (Select-String -LiteralPath "$out/engine.log" -Pattern 'ERROR:')){
    throw "Inspect the checks and engine log in $out"
}
Write-Output "$($checks.Count) role checks passed in $out"
