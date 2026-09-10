[CmdletBinding()]
param(
    [string]$KitExecutable = 'D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe',
    [string]$Experience = 'D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit',
    [int]$TimeoutSeconds = 300,
    [string]$EvidenceRoot
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function ConvertTo-NativeArgument {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Value)

    if ($Value.Length -gt 0 -and $Value -notmatch '[\s"]') {
        return $Value
    }
    $quoted = '"'
    $slashes = 0
    foreach ($character in $Value.ToCharArray()) {
        if ($character -eq '\') {
            $slashes++
            continue
        }
        if ($character -eq '"') {
            $quoted += ('\' * (($slashes * 2) + 1)) + '"'
        }
        else {
            $quoted += ('\' * $slashes) + $character
        }
        $slashes = 0
    }
    $quoted += ('\' * ($slashes * 2)) + '"'
    return $quoted
}

function Write-JsonAtomic {
    param(
        [Parameter(Mandatory = $true)]$Value,
        [Parameter(Mandatory = $true)][string]$Path
    )

    $temporaryPath = "$Path.tmp"
    $Value | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $temporaryPath -Encoding UTF8
    Move-Item -LiteralPath $temporaryPath -Destination $Path -Force
}

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$scenePath = Join-Path $repositoryRoot 'scenes\highway_v4_physics.usda'
$extensionParent = Join-Path $repositoryRoot 'extension'
$extensionRoot = Join-Path $extensionParent 'llm_pda.simulator'
$probePath = Join-Path $PSScriptRoot 'kit_runtime_probe.py'
$kitLogRoot = Join-Path $env:USERPROFILE '.nvidia-omniverse\logs\Kit\llmpda.sim\0.1'
if (-not $EvidenceRoot) {
    $EvidenceRoot = Join-Path $repositoryRoot 'docs\qa\evidence\TASK-0001'
}

foreach ($requiredPath in @($KitExecutable, $Experience, $scenePath, $extensionRoot, $probePath)) {
    if (-not (Test-Path -LiteralPath $requiredPath)) {
        throw "Required runtime-probe path does not exist: $requiredPath"
    }
}

$runId = '{0}-{1}' -f ([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')), ([Guid]::NewGuid().ToString('N'))
$runDirectory = Join-Path $EvidenceRoot $runId
New-Item -ItemType Directory -Path $runDirectory | Out-Null
$probeEvidencePath = Join-Path $runDirectory 'kit_probe_evidence.json'
$wrapperEvidencePath = Join-Path $runDirectory 'wrapper_evidence.json'
$copiedLogPath = Join-Path $runDirectory 'kit_run.log'
$preRunKitLogs = @()
if (Test-Path -LiteralPath $kitLogRoot) {
    $preRunKitLogs = @(
        Get-ChildItem -LiteralPath $kitLogRoot -File -Filter '*.log' | ForEach-Object {
            [ordered]@{
                path = $_.FullName
                length = $_.Length
                last_write_utc = $_.LastWriteTimeUtc.ToString('o')
            }
        }
    )
}
$startedUtc = [DateTime]::UtcNow
$preexistingKitPids = @(Get-Process -Name 'kit' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id)

$arguments = @(
    $Experience,
    '--ext-folder',
    $extensionParent,
    "--/llmPdaQa/runId=$runId",
    "--/llmPdaQa/evidencePath=$probeEvidencePath",
    "--/llmPdaQa/scenePath=$scenePath",
    "--/llmPdaQa/extensionRoot=$extensionRoot",
    '--exec',
    $probePath
)
$nativeArguments = ($arguments | ForEach-Object { ConvertTo-NativeArgument -Value $_ }) -join ' '
$completeCommand = (ConvertTo-NativeArgument -Value $KitExecutable) + ' ' + $nativeArguments

$result = [ordered]@{
    schema = 'llm_pda_runtime_probe_wrapper_v1'
    run_id = $runId
    status = 'RUNNING'
    started_utc = $startedUtc.ToString('o')
    finished_utc = $null
    command = $completeCommand
    kit_executable = (Resolve-Path -LiteralPath $KitExecutable).Path
    experience = (Resolve-Path -LiteralPath $Experience).Path
    scene = (Resolve-Path -LiteralPath $scenePath).Path
    extension_root = (Resolve-Path -LiteralPath $extensionRoot).Path
    probe = (Resolve-Path -LiteralPath $probePath).Path
    evidence_directory = $runDirectory
    kit_log_root = $kitLogRoot
    pre_run_kit_logs = $preRunKitLogs
    preexisting_kit_process_ids = $preexistingKitPids
    launched_process_id = $null
    process_exit_code = $null
    timed_out = $false
    launched_process_running_after_wait = $null
    expected_error_marker_detected = $false
    run_start_marker_detected = $false
    run_end_marker_detected = $false
    unexpected_error_lines = @()
    selected_kit_log = $null
    copied_kit_log = $null
    probe_evidence_present = $false
    probe_status = $null
    missing_required_checks = @()
    failed_required_checks = @()
    failure = $null
}

$process = $null
$exitCode = 1
try {
    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $KitExecutable
    $startInfo.Arguments = $nativeArguments
    $startInfo.WorkingDirectory = $repositoryRoot
    $startInfo.UseShellExecute = $false
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    if (-not $process.Start()) {
        throw 'System.Diagnostics.Process.Start returned false.'
    }
    $result.launched_process_id = $process.Id

    $timeoutMilliseconds = [Math]::Max(1, $TimeoutSeconds) * 1000
    if (-not $process.WaitForExit($timeoutMilliseconds)) {
        $result.timed_out = $true
        # Contain only the process created above; never enumerate or terminate other Kit processes.
        $process.Kill()
        $process.WaitForExit()
    }
    $result.process_exit_code = $process.ExitCode
    $result.launched_process_running_after_wait = -not $process.HasExited
    Start-Sleep -Seconds 2

    $runMarker = "LLM_PDA_QA RUN_START run_id=$runId"
    $endMarker = "LLM_PDA_QA RUN_END run_id=$runId"
    $expectedErrorMarker = "LLM_PDA_QA_EXPECTED_ERROR run_id=$runId"
    $candidateLogs = @()
    if (Test-Path -LiteralPath $kitLogRoot) {
        $candidateLogs = @(
            Get-ChildItem -LiteralPath $kitLogRoot -File -Filter '*.log' |
                Where-Object { $_.LastWriteTimeUtc -ge $startedUtc.AddSeconds(-2) } |
                Sort-Object LastWriteTimeUtc -Descending
        )
    }

    $selectedLog = $null
    $selectedLines = @()
    foreach ($candidateLog in $candidateLogs) {
        $lines = @(Get-Content -LiteralPath $candidateLog.FullName -ErrorAction Stop)
        if ($lines -match [Regex]::Escape($runMarker)) {
            $selectedLog = $candidateLog
            $selectedLines = $lines
            break
        }
    }
    if ($null -ne $selectedLog) {
        $result.run_start_marker_detected = $true
        $result.selected_kit_log = $selectedLog.FullName
        Copy-Item -LiteralPath $selectedLog.FullName -Destination $copiedLogPath
        $result.copied_kit_log = $copiedLogPath

        $markerIndex = -1
        $endMarkerIndex = -1
        for ($index = 0; $index -lt $selectedLines.Count; $index++) {
            if ($selectedLines[$index] -match [Regex]::Escape($runMarker)) {
                $markerIndex = $index
                break
            }
        }
        if ($markerIndex -ge 0) {
            for ($index = $markerIndex; $index -lt $selectedLines.Count; $index++) {
                if ($selectedLines[$index] -match [Regex]::Escape($endMarker)) {
                    $endMarkerIndex = $index
                    break
                }
            }
        }
        if ($endMarkerIndex -ge $markerIndex -and $markerIndex -ge 0) {
            $result.run_end_marker_detected = $true
            $runLines = @($selectedLines[$markerIndex..$endMarkerIndex])
            $result.expected_error_marker_detected = [bool](
                $runLines -match [Regex]::Escape($expectedErrorMarker)
            )
            $errorPattern = '(?i)(\[error\]|\[fatal\]|traceback \(most recent call last\)|unhandled python exception)'
            $result.unexpected_error_lines = @(
                $runLines | Where-Object {
                    $_ -match $errorPattern -and
                    $_ -notmatch [Regex]::Escape('LLM_PDA_QA_EXPECTED_ERROR')
                }
            )
        }
    }

    $result.probe_evidence_present = Test-Path -LiteralPath $probeEvidencePath
    if ($result.probe_evidence_present) {
        $probeEvidence = Get-Content -Raw -LiteralPath $probeEvidencePath | ConvertFrom-Json
        $result.probe_status = $probeEvidence.status
        $requiredChecks = @(
            'application_identity',
            'scene_open',
            'stage_identifier',
            'required_prims',
            'extension_enabled',
            'repository_extension_selected',
            'simulation_play',
            'simulation_stop',
            'scene_reopen_reset',
            'post_reset_state'
        )
        $observedChecks = @($probeEvidence.checks)
        $result.missing_required_checks = @(
            $requiredChecks | Where-Object {
                $_ -notin @($observedChecks | ForEach-Object { $_.name })
            }
        )
        $result.failed_required_checks = @(
            $observedChecks | Where-Object {
                $_.name -in $requiredChecks -and $_.status -ne 'PASS'
            } | ForEach-Object { $_.name }
        )
    }

    $success = (
        -not $result.timed_out -and
        $result.process_exit_code -eq 0 -and
        $result.launched_process_running_after_wait -eq $false -and
        $result.run_start_marker_detected -and
        $result.run_end_marker_detected -and
        $result.expected_error_marker_detected -and
        $result.unexpected_error_lines.Count -eq 0 -and
        $result.probe_evidence_present -and
        $result.probe_status -eq 'PASS' -and
        $result.missing_required_checks.Count -eq 0 -and
        $result.failed_required_checks.Count -eq 0
    )
    if (-not $success) {
        throw 'Runtime probe did not satisfy all wrapper evidence checks.'
    }
    $result.status = 'PASS'
    $exitCode = 0
}
catch {
    $result.status = 'FAIL'
    $result.failure = $_.Exception.ToString()
}
finally {
    if ($null -ne $process) {
        $process.Dispose()
    }
    $result.finished_utc = [DateTime]::UtcNow.ToString('o')
    Write-JsonAtomic -Value $result -Path $wrapperEvidencePath
    Write-Output "Runtime probe evidence: $runDirectory"
}

exit $exitCode
