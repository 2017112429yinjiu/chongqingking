param(
    [Parameter(Mandatory)][string]$ClientArchive,
    [Parameter(Mandatory)][string]$ServerArchive,
    [Parameter(Mandatory)][string]$Destination
)
$ErrorActionPreference = 'Stop'
$target = [IO.Path]::GetFullPath($Destination)
if (Test-Path -LiteralPath $target) { throw "Archive already exists: $target" }
$stage = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("shancheng-win-" + [guid]::NewGuid()))).FullName
Add-Type -AssemblyName System.IO.Compression.FileSystem
function Extract-Entry($Archive, [string]$Name) {
    $entry = $Archive.GetEntry($Name)
    if (-not $entry) { throw "Missing package entry: $Name" }
    [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, (Join-Path $stage $Name))
}
$client = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $ClientArchive).Path)
try {
    Extract-Entry $client 'Godot_v4.6.3-stable_win64.exe'
} finally { $client.Dispose() }
$server = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $ServerArchive).Path)
try {
    Extract-Entry $server 'ShanchengServer.pck'
    foreach ($entry in $server.Entries | Where-Object { $_.Name -match 'credits\.json$|Licenses\.txt$|Font-OFL\.txt$' }) {
        Extract-Entry $server $entry.Name
    }
} finally { $server.Dispose() }
Copy-Item -LiteralPath "$PSScriptRoot/Start-Server.cmd" -Destination $stage
Compress-Archive -Path "$stage/*" -DestinationPath $target -CompressionLevel Fastest
Get-FileHash -LiteralPath $target
