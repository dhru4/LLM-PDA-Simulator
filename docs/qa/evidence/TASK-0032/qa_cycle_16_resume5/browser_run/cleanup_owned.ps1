$ErrorActionPreference='Stop'
$run=$PSScriptRoot
$owned=Get-Content -Raw -LiteralPath (Join-Path $run 'ownership.json') | ConvertFrom-Json
$prior=Get-Content -Raw -LiteralPath (Join-Path $run 'processes_before.json') | ConvertFrom-Json
$after=Get-Content -Raw -LiteralPath (Join-Path $run 'processes_after.json') | ConvertFrom-Json
$targets=@($after | Where-Object {$_.ParentProcessId -eq $owned.pid -and $_.ProcessId -notin $prior.ProcessId})
$actions=@()
foreach($target in $targets){
    $current=Get-CimInstance Win32_Process -Filter "ProcessId=$($target.ProcessId)"
    if($null -eq $current){$actions+=@{pid=$target.ProcessId;result='already_exited'};continue}
    $birth='/Date('+([DateTimeOffset]$current.CreationDate).ToUnixTimeMilliseconds()+')/'
    if($current.ParentProcessId -ne $owned.pid -or $birth -ne $target.CreationDate -or $current.ExecutablePath -ne $target.ExecutablePath -or $current.Name -notin @('omni.telemetry.transmitter.exe','nvngx_update.exe')){throw 'Owned helper identity mismatch; no termination'}
    Stop-Process -Id $current.ProcessId -Force
    $actions+=@{pid=$target.ProcessId;name=$target.Name;birth=$birth;path=$target.ExecutablePath;result='owned_helper_terminated_after_native_exit';identity_verified=$true}
}
$remaining=@(Get-CimInstance Win32_Process | Where-Object {$_.ProcessId -eq $owned.pid -or ($_.ProcessId -in $targets.ProcessId -and $_.ParentProcessId -eq $owned.pid)} | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,CreationDate)
$listeners=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in @(19443,19444,49100)} | Select-Object LocalAddress,LocalPort,OwningProcess)
$result=@{kit_pid=$owned.pid;kit_natural_exit=(Get-Content -Raw -LiteralPath (Join-Path $run 'exit.json') | ConvertFrom-Json).code;actions=$actions;remaining_owned=$remaining;relevant_listeners=$listeners;owner_processes_touched=$false}
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $run 'final_owned_cleanup.json') -Encoding utf8
if($remaining.Count -gt 0 -or $listeners.Count -gt 0){throw 'Owned cleanup or listener remained'}
