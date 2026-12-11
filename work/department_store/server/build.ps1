param([Parameter(Mandatory)][string]$Destination,[Parameter(Mandatory)][string]$ClientArchive)
$ErrorActionPreference='Stop'
$zip=[IO.Path]::GetFullPath($Destination)
if(Test-Path -LiteralPath $zip){throw 'Choose a fresh server archive'}
$stage=(New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("shancheng-arm-"+[guid]::NewGuid().ToString('N')))).FullName
$game=(Resolve-Path "$PSScriptRoot/../game").Path
$editor=(Resolve-Path "$PSScriptRoot/../../tools/godot-4.6.3/Godot_v4.6.3-stable_win64_console.exe").Path
$release='Godot_v4.6.3-stable_linux.arm64'
$engineArchive=Join-Path $env:TEMP "$release.zip"
$expected='90c70382eee1542904bf507b9bdc6e62a230ac73fd214bf3887a9e0a4d85aeed'
if(!(Test-Path -LiteralPath $engineArchive) -or (Get-FileHash -LiteralPath $engineArchive).Hash -ne $expected){
    $part=Join-Path $stage 'engine.download'
    & curl.exe -fLsS --retry 2 "https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/$release.zip" -o $part
    if($LASTEXITCODE -or (Get-FileHash -LiteralPath $part).Hash -ne $expected){throw 'Official Godot archive checksum failed'}
    Copy-Item -LiteralPath $part -Destination $engineArchive -Force
}
$binaryZip=[IO.Compression.ZipFile]::OpenRead($engineArchive)
try{[IO.Compression.ZipFileExtensions]::ExtractToFile($binaryZip.GetEntry($release),"$stage/godot")}finally{$binaryZip.Dispose()}
$clientZip=[IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $ClientArchive).Path)
try{
    foreach($entry in $clientZip.Entries | Where-Object {$_.Name -match 'credits\.json$|Licenses\.txt$|Font-OFL\.txt$'}){
        [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,(Join-Path $stage $entry.Name))
    }
}finally{$clientZip.Dispose()}
& $editor --headless --path $game --import *> "$stage/import.log"
if($LASTEXITCODE -or (Select-String -Path "$stage/import.log" -Pattern 'ERROR:')){throw "Inspect $stage/import.log"}
& $editor --headless --path $game --export-pack 'Linux Server' "$stage/ShanchengServer.pck" *> "$stage/export.log"
if($LASTEXITCODE -or (Select-String -Path "$stage/export.log" -Pattern 'ERROR:')){throw "Inspect $stage/export.log"}
Copy-Item -LiteralPath "$PSScriptRoot/shancheng.service","$PSScriptRoot/install.sh" -Destination $stage
$items=Get-ChildItem -LiteralPath $stage -File | Where-Object {$_.Name -notin 'engine.download','import.log','export.log'}
$lines=foreach($item in $items){"$((Get-FileHash -LiteralPath $item.FullName).Hash.ToLowerInvariant())  $($item.Name)"}
[IO.File]::WriteAllText("$stage/SHA256SUMS",(($lines -join "`n")+"`n"),[Text.UTF8Encoding]::new($false))
$files=@($items.FullName)+@("$stage/SHA256SUMS")
Compress-Archive -LiteralPath $files -DestinationPath $zip -CompressionLevel Fastest
Get-FileHash -LiteralPath $zip
