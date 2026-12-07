param([Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9_-]+$')][string]$Run,
      [int]$Port=24745,[string]$PackageDir,[switch]$Graphics)
$ErrorActionPreference='Stop'
$directory=Join-Path $PSScriptRoot $Run
if(Test-Path -LiteralPath $directory){throw 'Choose a fresh run name'}
$out=(New-Item -ItemType Directory -Path $directory).FullName
$engine=(Resolve-Path "$PSScriptRoot/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64.exe").Path
$source=@('--path',(Resolve-Path "$PSScriptRoot/../game").Path)
if($PackageDir){
    $engine=(Resolve-Path "$PackageDir/Godot_v4.6.3-stable_win64.exe").Path
    $source=@('--main-pack',(Resolve-Path "$PackageDir/DepartmentStore.pck").Path)
}
function Start-Practice([string]$Mode,[string[]]$Options){
    $info=[Diagnostics.ProcessStartInfo]::new($engine)
    $info.UseShellExecute=$false
    $info.CreateNoWindow=$true
    foreach($arg in ($Options+$source+@('--log-file',"$out/$Mode.log",'--script',"$PSScriptRoot/practice_room.gd",'--',$out,$Mode,"$Port"))){
        $info.ArgumentList.Add($arg)
    }
    return [Diagnostics.Process]::Start($info)
}
function Assert-Finished($Process,[string]$Mode){
    if(!$Process.WaitForExit(220000)){
        $Process.Kill()
        throw "$Mode timed out"
    }
    if($Process.ExitCode -or (Select-String -LiteralPath "$out/$Mode.log" -Pattern 'ERROR:')){
        throw "Inspect $out/$Mode.log"
    }
}
if($Graphics){Assert-Finished (Start-Practice 'menu' @('--resolution','1280x720')) 'menu'}
foreach($mode in 'hunt','hide','full'){
    Assert-Finished (Start-Practice $mode @('--headless','--fixed-fps','60')) $mode
}
$live=@('--headless','--time-scale','3')
$server=Start-Practice 'mixed' $live
try{
    Start-Sleep -Seconds 3
    $client=Start-Practice 'guest' $live
    try{
        Assert-Finished $client 'guest'
        Assert-Finished $server 'mixed'
    }finally{if(!$client.HasExited){$client.Kill()}}
}finally{if(!$server.HasExited){$server.Kill()}}
$hostRound=@(Get-Content "$out/mixed.json" -Raw -Encoding UTF8 | ConvertFrom-Json)[0]
$guestRound=@(Get-Content "$out/guest.json" -Raw -Encoding UTF8 | ConvertFrom-Json)[0]
if($hostRound.layout -ne $guestRound.layout -or !$guestRound.guest_bot_frames -or
   (ConvertTo-Json $hostRound.scores -Compress) -ne (ConvertTo-Json $guestRound.scores -Compress)){
    throw "Mixed-room layout, bot frame or result mismatch in $out"
}
Write-Output "Practice room checks passed: $out"
