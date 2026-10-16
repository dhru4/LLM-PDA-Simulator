param([Parameter(Mandatory=$true)][string]$RunPath,[ValidateSet('delayed_cleanup.json','postfail_final_absence.json')][string]$EvidenceName='delayed_cleanup.json')
$ErrorActionPreference='Stop'
$runDirectory=(Resolve-Path -LiteralPath $RunPath).Path
$allowedDirectory=(Resolve-Path -LiteralPath 'D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/desktop_smoke').Path
if (-not $runDirectory.StartsWith($allowedDirectory+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) { throw 'Outside Task3 QA evidence' }
$wrapper=Get-Content -LiteralPath (Join-Path $runDirectory 'wrapper.json') -Raw | ConvertFrom-Json
$identities=@($wrapper.process_history)
$remaining=@()
$examined=@()
foreach ($identity in $identities) {
    $current=Get-CimInstance Win32_Process -Filter "ProcessId=$($identity.ProcessId)"
    $matched=$false
    if ($null -ne $current) {
        $matched=([DateTimeOffset]$current.CreationDate).UtcDateTime -eq ([DateTimeOffset]$identity.CreationDate).UtcDateTime -and $current.ExecutablePath -eq $identity.ExecutablePath
        if ($matched) {$remaining+=$identity}
    }
    $examined+=[ordered]@{identity=$identity;same_birth_executable_present=$matched;current_birth=if($current){$current.CreationDate.ToString('o')}else{$null}}
}
$ids=@($remaining | ForEach-Object {$_.ProcessId})
$connections=@(foreach ($ownedId in $ids) { Get-NetTCPConnection -OwningProcess $ownedId -ErrorAction SilentlyContinue })
$endpoints=@($connections | Select-Object LocalAddress,LocalPort,RemoteAddress,RemotePort,State,OwningProcess)
$meta=Get-CimInstance Win32_Process -Filter 'ProcessId=3308' | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,@{N='CreationDate';E={$_.CreationDate.ToString('o')}}
$registry=Get-ItemProperty -LiteralPath 'HKLM:/SOFTWARE/Khronos/OpenXR/1'
$result=[ordered]@{utc=[DateTime]::UtcNow.ToString('o');run_id=$wrapper.run_id;examined_count=$examined.Count;examined=$examined;remaining_owned=$remaining;owned_endpoints=$endpoints;owner_meta=$meta;active_runtime=$registry.ActiveRuntime;previous_active_runtime=$registry.PreviousActiveRuntime;forced_cleanup=$false}
$result | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath (Join-Path $runDirectory $EvidenceName) -Encoding utf8
[ordered]@{remaining=$remaining.Count;endpoints=$endpoints.Count;examined=$examined.Count;owner_meta=$meta;active_runtime=$registry.ActiveRuntime} | ConvertTo-Json -Depth 6

