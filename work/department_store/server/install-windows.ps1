# Run in an elevated Windows PowerShell session on the playtest server.
param(
    [Parameter(Mandatory)][string]$Archive,
    [Parameter(Mandatory)][ValidatePattern('^[0-9a-fA-F]{64}$')][string]$Sha256
)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:ProgramFiles 'ShanchengPlaytest\27'
$logs = Join-Path $env:ProgramData 'ShanchengPlaytest\logs'
$task = 'ShanchengPlaytest27'
$rule = 'ShanchengPlaytest27-UDP'
$exe = Join-Path $root 'Godot_v4.6.3-stable_win64.exe'
$pack = Join-Path $root 'ShanchengServer.pck'
$log = Join-Path $logs 'server.log'
if ((Get-FileHash -LiteralPath $Archive).Hash -ne $Sha256) { throw 'Server archive checksum mismatch' }
$old = Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
if ($old -and ($old.Actions.Count -ne 1 -or $old.Actions[0].Execute -ne $exe)) { throw "Task name already used: $task" }
$listener = @(Get-NetUDPEndpoint -LocalPort 24735 -ErrorAction SilentlyContinue)
$running = $false
if ($listener.Count -gt 0) {
    $owners = @($listener.OwningProcess | Select-Object -Unique)
    $running = $owners.Count -eq 1 -and $old -and $old.State -eq 'Running' -and (Get-Process -Id $owners[0]).Path -eq $exe
    if (-not $running) { throw "UDP 24735 already in use by PID $($owners -join ',')" }
}
New-Item -Type Directory -Path $root,$logs -Force | Out-Null
if (-not $running) { Expand-Archive -LiteralPath $Archive -DestinationPath $root -Force }
if (!(Test-Path -LiteralPath $exe) -or !(Test-Path -LiteralPath $pack)) { throw 'Required files missing' }
& icacls.exe $logs /grant '*S-1-5-19:(OI)(CI)(M)' | Out-Null
if ($LASTEXITCODE) { throw 'Unable to grant log access' }
$account = ([Security.Principal.SecurityIdentifier]'S-1-5-19').Translate([Security.Principal.NTAccount]).Value
$principal = New-ScheduledTaskPrincipal -UserId $account -LogonType ServiceAccount -RunLevel Limited
$arguments = '--headless --audio-driver Dummy --max-fps 60 --main-pack "{0}" --log-file "{1}" -- --serve' -f $pack,$log
$action = New-ScheduledTaskAction -Execute $exe -Argument $arguments -WorkingDirectory $root
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 5 -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $task -Trigger (New-ScheduledTaskTrigger -AtStartup) -Action $action -Principal $principal -Settings $settings -Force | Out-Null
$existingRule = Get-NetFirewallRule -Name $rule -ErrorAction SilentlyContinue
$localIPv4 = @((Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway }).IPv4Address.IPAddress | Where-Object { $_ } | Select-Object -Unique)
if ($localIPv4.Count -eq 0) { throw 'No IPv4 address on a routed interface' }
if ($existingRule) {
    $port = $existingRule | Get-NetFirewallPortFilter
    $app = $existingRule | Get-NetFirewallApplicationFilter
    if ($existingRule.Action -ne 'Allow' -or $existingRule.Direction -ne 'Inbound' -or $port.Protocol -ne 'UDP' -or $port.LocalPort -ne '24735' -or $app.Program -ne $exe) { throw "Review existing firewall rule $rule" }
    Set-NetFirewallRule -Name $rule -LocalAddress $localIPv4 -RemoteAddress Any -Enabled True | Out-Null
} else {
    New-NetFirewallRule -Name $rule -DisplayName 'Shancheng 27 UDP 24735' -Direction Inbound -Action Allow -Protocol UDP -LocalPort 24735 -LocalAddress $localIPv4 -RemoteAddress Any -Program $exe -Profile Any | Out-Null
}
if (-not $running) { Start-ScheduledTask -TaskName $task }
for ($i=0; $i -lt 45; $i++) {
    $endpoint = Get-NetUDPEndpoint -LocalPort 24735 -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($endpoint -and (Get-Process -Id $endpoint.OwningProcess).Path -eq $exe) {
        Write-Output "Playtest ready: UDP 24735, PID $($endpoint.OwningProcess), task $task"
        if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Tail 3 }
        return
    }
    Start-Sleep -Seconds 1
}
Get-ScheduledTaskInfo -TaskName $task
if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Tail 12 }
throw 'Playtest did not open UDP 24735'
