[CmdletBinding()]
param([Parameter(Mandatory = $true)][ValidateSet(3,4)][int]$Tier, [int]$TimeoutSeconds = 600)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Quote-Native([string]$Value) {
    if ($Value.Length -gt 0 -and $Value -notmatch '[\s"]') { return $Value }
    return '"' + ($Value -replace '(\\*)"', '$1$1\"' -replace '(\\+)$', '$1$1') + '"'
}

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\..\..\..')).Path
$kit = 'D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe'
$experience = 'D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit'
$scene = Join-Path $repo 'scenes\highway_v4_physics.usda'
$extensionRoot = Join-Path $repo 'extension\llm_pda.simulator'
$probe = Join-Path $PSScriptRoot 'task_0016_kit_probe.py'
$task15Probe = Join-Path $repo 'docs\qa\evidence\TASK-0015\qa_cycle_2\task_0015_kit_probe.py'
$baselineHelper = Join-Path $repo 'docs\qa\evidence\TASK-0014\qa_cycle_4\f4_regression_helper.py'
$tierRoot = Join-Path $PSScriptRoot ("tier{0}_kit" -f $Tier)
$runId = '{0}-{1}' -f ([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')), ([Guid]::NewGuid().ToString('N'))
$runDir = Join-Path $tierRoot $runId
New-Item -ItemType Directory -Path $runDir -Force | Out-Null
$evidencePath = Join-Path $runDir 'task_0016_evidence.json'
$wrapperPath = Join-Path $runDir 'wrapper_evidence.json'
$logCopy = Join-Path $runDir 'kit_run.log'
$logRoot = Join-Path $env:USERPROFILE '.nvidia-omniverse\logs\Kit\llmpda.sim\0.1'
$started = [DateTime]::UtcNow
$beforeLogs = @(Get-ChildItem -LiteralPath $logRoot -File -Filter '*.log' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName)
$preexisting = @(Get-Process -Name kit -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$devPathsJson = ConvertTo-Json -Compress -InputObject @($extensionRoot)
$arguments = @(
    $experience,
    "--/app/exts/devPaths=$devPathsJson",
    '--enable', 'llm_pda.simulator-0.8.0',
    "--/llmPdaTask16/runId=$runId",
    "--/llmPdaTask16/evidencePath=$evidencePath",
    "--/llmPdaTask16/scenePath=$scene",
    "--/llmPdaTask16/repoRoot=$repo",
    "--/llmPdaTask16/extensionRoot=$extensionRoot",
    "--/llmPdaTask16/baselineHelperPath=$baselineHelper",
    "--/llmPdaTask16/task15ProbePath=$task15Probe",
    "--/llmPdaTask16/taskTier=$Tier",
    "--/llmPdaTask15/runId=$runId",
    '--exec', $probe
)
$nativeArgs = ($arguments | ForEach-Object { Quote-Native $_ }) -join ' '
$process = $null
$timedOut = $false
$forced = $false
$exception = $null
try {
    foreach ($path in @($kit, $experience, $scene, $extensionRoot, $probe, $task15Probe, $baselineHelper)) {
        if (-not (Test-Path -LiteralPath $path)) { throw "Missing required path: $path" }
    }
    $start = [System.Diagnostics.ProcessStartInfo]::new()
    $start.FileName = $kit
    $start.Arguments = $nativeArgs
    $start.WorkingDirectory = $repo
    $start.UseShellExecute = $false
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $start
    if (-not $process.Start()) { throw 'Kit process did not start.' }
    if (-not $process.WaitForExit([Math]::Max(1, $TimeoutSeconds) * 1000)) {
        $timedOut = $true
        $process.Kill()
        $forced = $true
        [void]$process.WaitForExit(30000)
    }
}
catch {
    $exception = $_.Exception.ToString()
}
$finished = [DateTime]::UtcNow
$newLogs = @(Get-ChildItem -LiteralPath $logRoot -File -Filter '*.log' -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notin $beforeLogs -and $_.LastWriteTimeUtc -ge $started.AddSeconds(-2) } | Sort-Object LastWriteTimeUtc)
$selected = if ($newLogs.Count -gt 0) { $newLogs[-1] } else { $null }
$logText = ''
if ($null -ne $selected) {
    Copy-Item -LiteralPath $selected.FullName -Destination $logCopy
    $logText = Get-Content -LiteralPath $logCopy -Raw
}
$probeEvidence = if (Test-Path -LiteralPath $evidencePath) { Get-Content -LiteralPath $evidencePath -Raw | ConvertFrom-Json } else { $null }
$errorLines = @()
if ($logText) {
    $errorLines = @($logText -split "`r?`n" | Where-Object { $_ -match '\[(Error|Fatal)\]' -or $_ -match 'Traceback \(most recent call last\)' -or $_ -match 'Assertion.*failed' } | Select-Object -First 50)
}
$runStart = $logText -match ([regex]::Escape("LLM_PDA_TASK0016 RUN_START run_id=$runId tier=$Tier"))
$runEnd = $logText -match ([regex]::Escape("LLM_PDA_TASK0016 RUN_END run_id=$runId tier=$Tier status=PASS"))
$exitCode = if ($null -ne $process -and $process.HasExited) { $process.ExitCode } else { $null }
$activeKit = @(Get-Process -Name kit -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)
$unexpectedActive = @($activeKit | Where-Object { $_ -notin $preexisting })
$pass = ($null -eq $exception -and -not $timedOut -and -not $forced -and $exitCode -eq 0 -and $null -ne $probeEvidence -and $probeEvidence.status -eq 'PASS' -and $runStart -and $runEnd -and $errorLines.Count -eq 0 -and $unexpectedActive.Count -eq 0)
$wrapper = [ordered]@{
    schema = 'llm_pda_task_0016_probe_wrapper_v1'
    run_id = $runId
    tier = $Tier
    status = if ($pass) { 'PASS' } else { 'FAIL' }
    started_utc = $started.ToString('o')
    finished_utc = $finished.ToString('o')
    command = (Quote-Native $kit) + ' ' + $nativeArgs
    command_arguments = $arguments
    preexisting_kit_process_ids = $preexisting
    launched_process_id = if ($null -ne $process) { $process.Id } else { $null }
    timed_out = $timedOut
    forced_termination = $forced
    process_exit_code = $exitCode
    probe_evidence_present = $null -ne $probeEvidence
    probe_status = if ($null -ne $probeEvidence) { $probeEvidence.status } else { $null }
    probe_check_count = if ($null -ne $probeEvidence) { @($probeEvidence.checks).Count } else { 0 }
    selected_kit_log = if ($null -ne $selected) { $selected.FullName } else { $null }
    copied_kit_log = if (Test-Path -LiteralPath $logCopy) { $logCopy } else { $null }
    run_start_marker = $runStart
    run_end_pass_marker = $runEnd
    unexpected_error_count = $errorLines.Count
    unexpected_error_lines = $errorLines
    unexpected_active_kit_process_ids_after = $unexpectedActive
    wrapper_exception = $exception
}
$wrapper | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $wrapperPath -Encoding UTF8
Write-Output "TASK-0016 Tier $Tier probe: $($wrapper.status)"
Write-Output "Evidence: $runDir"
if (-not $pass) { exit 1 }
