from pathlib import Path
import json,difflib
root=Path.cwd();out=root/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1'
original=(root/'tools/qa/run_runtime_probe.ps1').read_text()
modified=original.replace("    [switch]$OfflineSelfTest", "    [string]$Mode = 'desktop',\n    [switch]$OfflineSelfTest")
modified=modified.replace("$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\\..')).Path", "$repositoryRoot = 'D:\\ov\\LLM-PDA-Simulator'")
modified=modified.replace("$probePath = Join-Path $PSScriptRoot 'kit_runtime_probe.py'", "$probePath = Join-Path $PSScriptRoot 'foundation_observer_probe.py'")
modified=modified.replace("$startedUtc = [DateTime]::UtcNow", "$startedUtc = [DateTime]::UtcNow\n$kitLogRoot = $runDirectory")
modified=modified.replace('    $Experience,\n    "--/app/exts/devPaths=$devPathsJson",','''    $Experience,
    '--ext-folder', 'D:/ov/kit-app-template/_build/windows-x86_64/release/exts',
    '--ext-folder', 'D:/ov/kit-app-template/_build/windows-x86_64/release/extscache',
    '--ext-folder', 'D:/ov/LLM-PDA-Simulator/apps',
    '--/app/extensions/registryEnabled=false',
    '--/app/settings/loadUserConfig=false',
    '--/app/settings/persistent=false',
    '--/app/extensions/generateVersionLock=false',
    '--/app/fastShutdown=false',
    '--/xr/persistence/enabled=false',
    '--/xr/profile/vr/enabled=false',
    '--/xr/profile/ar/enabled=false',
    '--/xr/profile/tabletar/enabled=false',
    "--/log/file=$runDirectory/kit_live.log",
    "--/llmPdaQa/mode=$Mode",
    "--/app/exts/devPaths=$devPathsJson",''')
modified=modified.replace('    $startInfo.UseShellExecute = $false','    $startInfo.UseShellExecute = $false\n    $startInfo.WindowStyle = [System.Diagnostics.ProcessWindowStyle]::Hidden')
monitor='''function Save-OwnedProcessSnapshot {
    param([string]$Label)
    $snapshotUtc = [DateTime]::UtcNow.ToString('o')
    $rootId = if ($null -ne $process) { $process.Id } else { 0 }
    $owned = @()
    if ($rootId -gt 0) {
        $allProcesses = @(Get-CimInstance Win32_Process)
        $ids = [System.Collections.Generic.HashSet[int]]::new()
        [void]$ids.Add($rootId)
        $changed = $true
        while ($changed) {
            $changed = $false
            foreach ($item in $allProcesses) {
                if ($ids.Contains([int]$item.ParentProcessId) -and -not $ids.Contains([int]$item.ProcessId)) {
                    [void]$ids.Add([int]$item.ProcessId)
                    $changed = $true
                }
            }
        }
        $owned = @($allProcesses | Where-Object { $ids.Contains([int]$_.ProcessId) } | ForEach-Object {
            [ordered]@{ pid = $_.ProcessId; parent_pid = $_.ParentProcessId; name = $_.Name; executable = $_.ExecutablePath; creation_date = $_.CreationDate.ToString('o') }
        })
        foreach ($item in $owned) { $ownedHistory[[string]$item.pid] = $item }
        foreach ($item in $ownedHistory.Values) { [void]$ids.Add([int]$item.pid) }
        $endpoints = @(& netstat.exe -ano | Where-Object { $_ -match '\\s(\\d+)\\s*$' -and $ids.Contains([int]$Matches[1]) })
    } else { $endpoints = @() }
    $snapshot = [ordered]@{label=$Label; timestamp_utc=$snapshotUtc; root_pid=$rootId; processes=$owned; observed_owned_history=@($ownedHistory.Values); endpoints=$endpoints}
    $networkSnapshots.Add($snapshot)
    Write-JsonAtomic -Value @($networkSnapshots) -Path (Join-Path $runDirectory 'owned_process_network_snapshots.json')
}
$networkSnapshots = [System.Collections.Generic.List[object]]::new()
$ownedHistory = @{}
'''
modified=modified.replace("$process = $null\n",monitor+"\n$process = $null\n")
modified=modified.replace("    $result.preexisting_kit_process_ids = @(","    Save-OwnedProcessSnapshot -Label 'before_launch'\n    $result.preexisting_kit_process_ids = @(")
old='''    if ($process.WaitForExit($timeoutMilliseconds)) {
        $result.wait_completed = $true'''
new='''    $deadlineUtc = [DateTime]::UtcNow.AddMilliseconds($timeoutMilliseconds)
    $finishedNaturally = $false
    while ([DateTime]::UtcNow -lt $deadlineUtc) {
        if ($process.WaitForExit(1000)) { $finishedNaturally = $true; break }
        Save-OwnedProcessSnapshot -Label 'during_run'
    }
    Save-OwnedProcessSnapshot -Label 'after_process_exit_or_timeout'
    if ($finishedNaturally) {
        $result.wait_completed = $true'''
assert old in modified
modified=modified.replace(old,new)
(out/'run_foundation_smoke.ps1').write_text(modified,encoding='utf-8')
(out/'runtime_wrapper_delta.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),modified.splitlines(True),fromfile='tools/qa/run_runtime_probe.ps1',tofile='qa_cycle_1/run_foundation_smoke.ps1')),encoding='utf-8')
print('Prepared unchanged-gate QA wrapper with guarded startup, full shutdown, owned-process/network observation')
