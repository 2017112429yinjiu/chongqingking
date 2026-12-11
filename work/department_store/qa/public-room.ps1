param(
    [Parameter(Mandatory)][string]$ClientArchive,
    [Parameter(Mandatory)][string]$Address,
    [Parameter(Mandatory)][string]$Evidence,
    [int]$Port=24735
)
$ErrorActionPreference='Stop'
if(Test-Path -LiteralPath $Evidence){throw 'Choose a fresh evidence directory'}
$out=(New-Item -ItemType Directory $Evidence).FullName
$tempRoot=(Get-Item -LiteralPath $env:TEMP).FullName
$stage=(New-Item -ItemType Directory (Join-Path $tempRoot ("shancheng-client-"+[guid]::NewGuid()))).FullName
$procs=@()
try {
    Expand-Archive -LiteralPath $ClientArchive -DestinationPath $stage
    foreach($i in 1..3){
        $name="guest$i"
        $start=[Diagnostics.ProcessStartInfo]::new("$stage/Godot_v4.6.3-stable_win64.exe")
        $start.UseShellExecute=$false
        $start.CreateNoWindow=$true
        foreach($arg in @('--headless','--audio-driver','Dummy','--max-fps','60','--main-pack',"$stage/DepartmentStore.pck",'--log-file',"$out/$name.log",'--script',"$PSScriptRoot/dedicated_client.gd",'--',$name,'0',$out,"$Port",$Address)){
            $start.ArgumentList.Add($arg)
        }
        $procs+=[Diagnostics.Process]::Start($start)
    }
    $failed=$false
    foreach($p in $procs){if(-not $p.WaitForExit(400000) -or $p.ExitCode){$failed=$true}}
    $checks=@(Get-ChildItem "$out/*.json" | ForEach-Object {Get-Content $_ -Raw | ConvertFrom-Json})
    $checks | Format-Table label,players,bots,seed,movement_seen,got_whistle_points,result,ok
    if($failed -or $checks.Count -ne 3 -or @($checks|Where-Object {-not $_.ok -or -not $_.movement_seen -or $_.players -ne 3}).Count -or @($checks.seed|Select-Object -Unique).Count -ne 1){throw 'Incomplete public playtest; inspect evidence'}
} finally {
    foreach($p in $procs){if(-not $p.HasExited){$p.Kill();$p.WaitForExit()}}
    $scratch=Get-Item -LiteralPath $stage
    if($scratch.Parent.FullName -eq $tempRoot -and $scratch.Name -match '^shancheng-client-[a-f0-9-]{36}$' -and -not ($scratch.Attributes -band [IO.FileAttributes]::ReparsePoint)){
        Remove-Item -LiteralPath $scratch.FullName -Recurse -Force
    }
}
