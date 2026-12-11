param([Parameter(Mandatory)][string]$ServerPack,[Parameter(Mandatory)][string]$ClientPack,[Parameter(Mandatory)][string]$Evidence,[int]$Port=25772,[string]$ServerEngine)
$ErrorActionPreference='Stop'
if(Test-Path -LiteralPath $Evidence){throw 'Use a fresh evidence directory'}
$out=(New-Item -ItemType Directory -Path $Evidence).FullName
$engine=(Resolve-Path "$PSScriptRoot/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64_console.exe").Path
$serverPath=(Resolve-Path -LiteralPath $ServerPack).Path
$clientPath=(Resolve-Path -LiteralPath $ClientPack).Path
function Launch([string[]]$Options,[string]$Executable=$engine){
    $pi=[Diagnostics.ProcessStartInfo]::new($Executable)
    $pi.UseShellExecute=$false
    $pi.CreateNoWindow=$true
    foreach($arg in $Options){$pi.ArgumentList.Add($arg)}
    return [Diagnostics.Process]::Start($pi)
}
$all=@()
try {
    $common=@('--headless','--audio-driver','Dummy','--time-scale','6','--max-fps','60')
    if(-not $ServerEngine){$ServerEngine=$engine}
    $server=Launch ($common+@('--main-pack',$serverPath,'--log-file',"$out/server.log",'--','--serve',"--server-port=$Port")) $ServerEngine
    $all+=$server
    $ready=$false
    for($i=0;$i -lt 40;$i++){
        if($server.HasExited){throw 'Server exited on startup'}
        if((Test-Path "$out/server.log") -and (Select-String -LiteralPath "$out/server.log" -SimpleMatch -Pattern 'server ready on UDP')){$ready=$true; break}
        Start-Sleep -Milliseconds 250
    }
    if(-not $ready){throw 'Server startup timeout'}
    # Launch a full human lobby, then reuse the same still-running server solo.
    foreach($target in 3,1){
        $clients=@()
        for($i=1;$i -le $target;$i++){
            $name="room$target-guest$i"
            $client=Launch ($common+@('--main-pack',$clientPath,'--log-file',"$out/$name.log",'--script',"$PSScriptRoot/dedicated_client.gd",'--',$name,"$(3-$target)",$out,"$Port"))
            $clients+=$client
            $all+=$client
        }
        foreach($c in $clients){if(-not $c.WaitForExit(130000) -or $c.ExitCode){throw "Client failed; see $out"}}
        $checks=Get-ChildItem "$out/room$target-*.json" | ForEach-Object {Get-Content -LiteralPath $_.FullName -Raw | ConvertFrom-Json}
        if(@($checks).Count -ne $target -or @($checks | Where-Object {-not $_.ok}).Count -or @($checks.seed | Select-Object -Unique).Count -ne 1){throw 'Client results differ'}
        Start-Sleep -Seconds 1
    }
    if($server.HasExited -or (Select-String "$out/*.log" -Pattern 'SCRIPT ERROR|ERROR:')){throw 'Inspect server and client logs'}
} finally {
    foreach($proc in $all){if(-not $proc.HasExited){$proc.Kill();$proc.WaitForExit()}}
}
