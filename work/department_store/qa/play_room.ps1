param([Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Run,[int]$Port=24735,
      [ValidateSet('short','full','drop','patrol','articles','music','roles','cat','hunt23')][string]$Mode='short',[int]$Speed=1,[switch]$Graphics,[string]$PackageDir,[switch]$Audio,[switch]$RemotePainter)
$ErrorActionPreference='Stop'
$path=Join-Path $PSScriptRoot $Run
if (Test-Path -LiteralPath $path) {throw 'Choose a fresh run name'}
$out=(New-Item -ItemType Directory -Path $path).FullName
$engine=(Resolve-Path "$PSScriptRoot/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64.exe").Path
$game=(Resolve-Path "$PSScriptRoot/../game").Path
$source=@('--path',$game)
if($PackageDir) {
    $engine=(Resolve-Path "$PackageDir/Godot_v4.6.3-stable_win64.exe").Path
    $source=@('--main-pack',(Resolve-Path "$PackageDir/DepartmentStore.pck").Path)
}
$runner=if($Mode -eq 'hunt23'){'hunt23_lan.gd'}elseif($Mode -eq 'cat'){'cat_network.gd'}elseif($Mode -eq 'roles'){'roles20_lan.gd'}elseif($Mode -eq 'music'){'round_music.gd'}elseif($Mode -in 'patrol','articles'){'hunter_patrol.gd'}else{'play_room.gd'}
$deadline=if($Mode -eq 'hunt23'){[int](310/$Speed)+35}elseif($Mode -eq 'full'){[int](1180/$Speed)+50}elseif($Mode -in 'patrol','articles'){[int](540/$Speed)+45}else{[int](95/$Speed)+30}
$children=@()
try {
    foreach ($name in 'host','two','three') {
        $pi=[Diagnostics.ProcessStartInfo]::new($engine)
        $pi.UseShellExecute=$false
        $pi.CreateNoWindow=$true
        [string[]]$opts=if($Graphics -and $Mode -eq 'articles'){@('--resolution','1280x720','--disable-vsync','--max-fps','40')}elseif($Graphics){@('--resolution','960x600','--disable-vsync','--max-fps','40')}else{@('--headless')}
        if($Mode -eq 'music' -or $Audio){ $opts+=@('--audio-driver','WASAPI') }
        $testArgs=@('--time-scale',"$Speed",'--log-file',"$out/$name.log",
                   '--script',"$PSScriptRoot/$runner",'--',$out,$name,"$Port",$Mode,"$deadline")
        if($RemotePainter){$testArgs+="--remote-painter"}
        foreach ($s in ($opts+$source+$testArgs)) {$pi.ArgumentList.Add($s)}
        $children+=[Diagnostics.Process]::Start($pi)
        if($name -eq 'host'){Start-Sleep -Seconds 3}
    }
    foreach($p in $children){if(-not $p.WaitForExit(($deadline+12)*1000) -or $p.ExitCode){throw "Inspect $out"}}
    if($Mode -eq 'hunt23'){
        $hashes=foreach($name in 'host','two','three'){
            (Get-Content -LiteralPath "$out/$name.json" -Raw | ConvertFrom-Json).layout_sha256
        }
        if(($hashes | Select-Object -Unique).Count -ne 1){throw "Layout mismatch in $out"}
    }
} finally {
    foreach($p in $children){if(-not $p.HasExited){$p.Kill()}}
}
