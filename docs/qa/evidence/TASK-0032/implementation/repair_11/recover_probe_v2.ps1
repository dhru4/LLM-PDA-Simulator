$ErrorActionPreference='Stop'
$probeOut=Join-Path $PSScriptRoot 'execution_v2'
$recipe=Get-Content (Join-Path $PSScriptRoot 'probe-v2-launch-recipe.json') -Raw | ConvertFrom-Json
$before=Get-Content (Join-Path $probeOut 'before.json') -Raw | ConvertFrom-Json
$created=[DateTimeOffset]::Parse('2026-10-09T00:14:12.3947370Z')
$deadline=$created.AddSeconds(240)
$owned=@{}
$root=Get-CimInstance Win32_Process -Filter 'ProcessId=8792'
if ($null -ne $root) {
    if ($root.CreationDate.ToUniversalTime().ToString('o') -ne $created.UtcDateTime.ToString('o') -or $root.CommandLine -cne ($recipe.argv -join ' ')) { throw 'root_identity_mismatch' }
    if ((Get-FileHash -LiteralPath $root.ExecutablePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $before.executable_sha256) { throw 'root_hash_mismatch' }
    $owned[8792]=$root
    $rootProcess=Get-Process -Id 8792
    $null=$rootProcess.Handle
}
$priorChildren=@(Get-Content (Join-Path $probeOut 'owned-children-recovery.json') -Raw | ConvertFrom-Json)
foreach ($row in $priorChildren) {
    $current=Get-CimInstance Win32_Process -Filter "ProcessId=$($row.ProcessId)"
    if ($null -ne $current -and $current.ParentProcessId -eq 8792 -and $current.CreationDate.ToUniversalTime() -eq ([DateTimeOffset]::Parse($row.CreationDate)).UtcDateTime -and $current.ExecutablePath -eq $row.ExecutablePath) { $owned[[int]$current.ProcessId]=$current }
}
$identities=@()
foreach ($row in $owned.Values) {
    $identities += [pscustomobject]@{pid=$row.ProcessId;parent=$row.ParentProcessId;created=$row.CreationDate.ToUniversalTime().ToString('o');exe=$row.ExecutablePath;exe_sha256=(Get-FileHash -LiteralPath $row.ExecutablePath -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$identities | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $probeOut 'recovered-identities.json')
$timedOut=$false
if ($null -ne $rootProcess) {
    while (-not $rootProcess.WaitForExit(1000)) {
        if ([DateTimeOffset]::UtcNow -ge $deadline) {$timedOut=$true;break}
    }
}
$rootExit=$null
if ($null -ne $rootProcess -and $rootProcess.HasExited) {$rootExit=$rootProcess.ExitCode}
$cleanup=@()
foreach ($row in $identities | Sort-Object -Property @{Expression={if($_.pid -eq 8792){1}else{0}}}) {
    $current=Get-CimInstance Win32_Process -Filter "ProcessId=$($row.pid)"
    if ($null -eq $current) {$cleanup += [pscustomobject]@{pid=$row.pid;action='already_exited'};continue}
    $handle=Get-Process -Id $row.pid
    $null=$handle.Handle
    $current=Get-CimInstance Win32_Process -Filter "ProcessId=$($row.pid)"
    if ($null -eq $current -or $current.CreationDate.ToUniversalTime().ToString('o') -ne $row.created -or $current.ExecutablePath -ne $row.exe -or (Get-FileHash -LiteralPath $current.ExecutablePath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $row.exe_sha256) {throw 'cleanup_identity_mismatch'}
    $handle.Kill()
    $exited=$handle.WaitForExit(10000)
    $cleanup += [pscustomobject]@{pid=$row.pid;action='owned_terminated';exited=$exited;exit_code=$handle.ExitCode}
}
$remaining=@($identities | Where-Object {Get-CimInstance Win32_Process -Filter "ProcessId=$($_.pid)"})
[pscustomobject]@{original_deadline_utc=$deadline.ToString('o');root_natural_exit_code=$rootExit;timed_out=$timedOut;root_absent_at_recovery=($null -eq $rootProcess);cleanup=$cleanup;remaining_owned=$remaining.Count;second_launch=$false;recovery_helper_sha256=(Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()} | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $probeOut 'recovery-receipt.json')
Get-Content (Join-Path $probeOut 'recovery-receipt.json')
