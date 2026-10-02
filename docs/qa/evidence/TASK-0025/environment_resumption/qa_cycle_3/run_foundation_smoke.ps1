[CmdletBinding()]
param(
    [string]$KitExecutable = 'D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe',
    [string]$Experience = 'D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit',
    [int]$TimeoutSeconds = 300,
    [string]$EvidenceRoot,
    [string]$Mode = 'desktop',
    [switch]$OfflineSelfTest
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
    $Value | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $temporaryPath -Encoding UTF8
    Move-Item -LiteralPath $temporaryPath -Destination $Path -Force
}

function Write-WrapperCheckpoint {
    param(
        [Parameter(Mandatory = $true)][System.Collections.IDictionary]$Value,
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Name
    )

    $Value.checkpoints += [ordered]@{
        name = $Name
        timestamp_utc = [DateTime]::UtcNow.ToString('o')
    }
    Write-JsonAtomic -Value $Value -Path $Path
}

function Get-ProbeSummary {
    param(
        [Parameter(Mandatory = $true)]$ProbeEvidence,
        [Parameter(Mandatory = $true)][string[]]$RequiredChecks
    )

    $observedChecks = @($ProbeEvidence.checks)
    $missing = @(
        $RequiredChecks | Where-Object {
            $_ -notin @($observedChecks | ForEach-Object { $_.name })
        }
    )
    $failed = @(
        $observedChecks | Where-Object {
            $_.name -in $RequiredChecks -and $_.status -ne 'PASS'
        } | ForEach-Object { $_.name }
    )
    $provenance = @(
        $observedChecks | Where-Object {
            $_.name -eq 'repository_extension_selected' -and $_.status -eq 'PASS'
        }
    ).Count -eq 1
    return [ordered]@{
        status = $ProbeEvidence.status
        missing_required_checks = $missing
        failed_required_checks = $failed
        repository_provenance_pass = $provenance
        stage_close_pass = [bool](
            $null -ne $ProbeEvidence.cleanup -and
            $ProbeEvidence.cleanup.stage_close.attempted -and
            $ProbeEvidence.cleanup.stage_close.completed -and
            $ProbeEvidence.cleanup.stage_close.succeeded
        )
    }
}

function Get-LifecycleSummary {
    param(
        [Parameter(Mandatory = $true)]$LifecycleEvidence,
        [Parameter(Mandatory = $true)][string]$RunId
    )

    $identityMatches = (
        $LifecycleEvidence.schema -eq 'llm_pda_kit_runtime_lifecycle_v1' -and
        $LifecycleEvidence.run_id -eq $RunId
    )
    return [ordered]@{
        identity_matches = $identityMatches
        post_quit_observed = [bool]$LifecycleEvidence.post_quit.observed
        pre_shutdown_observed = [bool]$LifecycleEvidence.pre_shutdown.observed
        probe_finalized = [bool]$LifecycleEvidence.probe_finalized
        run_end_emitted = [bool]$LifecycleEvidence.run_end_emitted
        observer_ownership_released = [bool]$LifecycleEvidence.observer_ownership_released
        observer_count_before_release = $LifecycleEvidence.observer_count_before_release
        observer_count_after_release = $LifecycleEvidence.observer_count_after_release
        observer_release_verified = [bool](
            $LifecycleEvidence.observer_ownership_released -and
            $LifecycleEvidence.observer_count_after_release -eq 0
        )
        timeline_stop_pass = [bool]$LifecycleEvidence.timeline_stop.succeeded
        stage_close_pass = [bool](
            $LifecycleEvidence.stage_close.attempted -and
            $LifecycleEvidence.stage_close.completed -and
            $LifecycleEvidence.stage_close.succeeded
        )
    }
}

function Open-KitLogSharedRead {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [int]$AcquisitionTimeoutMilliseconds = 5000,
        [int]$AcquisitionRetryMilliseconds = 50
    )

    $result = [ordered]@{
        stream = $null
        succeeded = $false
        attempts = 0
        elapsed_ms = 0
        deadline_exceeded = $false
        error = $null
    }
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($null -eq $result.stream) {
        $result.attempts++
        try {
            $result.stream = [IO.FileStream]::new(
                $Path,
                [IO.FileMode]::Open,
                [IO.FileAccess]::Read,
                ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete),
                65536,
                [IO.FileOptions]::SequentialScan
            )
        }
        catch [IO.IOException] {
            $result.error = $_.Exception.Message
            if ($timer.ElapsedMilliseconds -ge $AcquisitionTimeoutMilliseconds) {
                $result.deadline_exceeded = $true
                break
            }
            [Threading.Thread]::Sleep([Math]::Max(1, $AcquisitionRetryMilliseconds))
        }
    }
    $timer.Stop()
    $result.elapsed_ms = $timer.ElapsedMilliseconds
    $result.succeeded = $null -ne $result.stream
    return $result
}

function Read-KitLogEvidence {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$RunMarker,
        [Parameter(Mandatory = $true)][string]$EndMarker,
        [Parameter(Mandatory = $true)][string]$ExpectedErrorMarker,
        [Parameter(Mandatory = $true)][string]$PostQuitMarker,
        [Parameter(Mandatory = $true)][string]$PreShutdownMarker,
        [long]$MaxBytes = 134217728,
        [int]$MaxUnexpectedErrorSamples = 100,
        [int]$MaxSampleCharacters = 4096,
        [int]$AcquisitionTimeoutMilliseconds = 5000,
        [int]$AcquisitionRetryMilliseconds = 50
    )

    $file = Get-Item -LiteralPath $Path -ErrorAction Stop
    $scan = [ordered]@{
        path = $file.FullName
        file_bytes = $file.Length
        max_bytes = $MaxBytes
        scan_limit_exceeded = $false
        acquisition_succeeded = $false
        acquisition_attempts = 0
        acquisition_elapsed_ms = 0
        acquisition_deadline_exceeded = $false
        acquisition_error = $null
        line_count = 0
        run_start_marker_detected = $false
        run_end_marker_count = 0
        run_end_status = $null
        expected_error_marker_detected = $false
        lifecycle_post_quit_marker_detected = $false
        lifecycle_pre_shutdown_marker_detected = $false
        unexpected_error_count = 0
        unexpected_error_samples = @()
        unexpected_error_samples_truncated = $false
    }
    if ($file.Length -gt $MaxBytes) {
        $scan.scan_limit_exceeded = $true
        return $scan
    }

    $errorPattern = [Regex]::new(
        '(\[error\]|\[fatal\]|traceback \(most recent call last\)|unhandled python exception)',
        [Text.RegularExpressions.RegexOptions]::IgnoreCase -bor
        [Text.RegularExpressions.RegexOptions]::CultureInvariant
    )
    $acquisition = Open-KitLogSharedRead `
        -Path $file.FullName `
        -AcquisitionTimeoutMilliseconds $AcquisitionTimeoutMilliseconds `
        -AcquisitionRetryMilliseconds $AcquisitionRetryMilliseconds
    $scan.acquisition_succeeded = $acquisition.succeeded
    $scan.acquisition_attempts = $acquisition.attempts
    $scan.acquisition_elapsed_ms = $acquisition.elapsed_ms
    $scan.acquisition_deadline_exceeded = $acquisition.deadline_exceeded
    $scan.acquisition_error = $acquisition.error
    if (-not $acquisition.succeeded) {
        return $scan
    }

    $stream = $acquisition.stream
    $reader = $null
    $inRun = $false
    try {
        $reader = [IO.StreamReader]::new(
            $stream,
            [Text.Encoding]::UTF8,
            $true,
            65536,
            $false
        )
        while ($null -ne ($line = $reader.ReadLine())) {
            if ($stream.Position -gt $MaxBytes) {
                $scan.scan_limit_exceeded = $true
                break
            }
            $scan.line_count++
            if (-not $inRun) {
                if ($line.Contains($RunMarker)) {
                    $inRun = $true
                    $scan.run_start_marker_detected = $true
                }
                else {
                    continue
                }
            }

            if ($line.Contains($EndMarker)) {
                $scan.run_end_marker_count++
                if ($line -match 'status=(PASS|FAIL)') {
                    $scan.run_end_status = $Matches[1]
                }
            }
            if ($line.Contains($ExpectedErrorMarker)) {
                $scan.expected_error_marker_detected = $true
            }
            if ($line.Contains($PostQuitMarker)) {
                $scan.lifecycle_post_quit_marker_detected = $true
            }
            if ($line.Contains($PreShutdownMarker)) {
                $scan.lifecycle_pre_shutdown_marker_detected = $true
            }
            if ($errorPattern.IsMatch($line) -and -not $line.Contains('LLM_PDA_QA_EXPECTED_ERROR')) {
                $scan.unexpected_error_count++
                if ($scan.unexpected_error_samples.Count -lt $MaxUnexpectedErrorSamples) {
                    $sampleLength = [Math]::Min($line.Length, $MaxSampleCharacters)
                    $scan.unexpected_error_samples += $line.Substring(0, $sampleLength)
                }
                else {
                    $scan.unexpected_error_samples_truncated = $true
                }
            }
        }
    }
    finally {
        if ($null -ne $reader) {
            $reader.Dispose()
        }
        else {
            $stream.Dispose()
        }
    }
    return $scan
}

function Copy-KitLogShared {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination,
        [long]$MaxBytes = 134217728,
        [int]$AcquisitionTimeoutMilliseconds = 5000,
        [int]$AcquisitionRetryMilliseconds = 50
    )

    $copy = [ordered]@{
        succeeded = $false
        bytes_copied = 0
        scan_limit_exceeded = $false
        acquisition_succeeded = $false
        acquisition_attempts = 0
        acquisition_elapsed_ms = 0
        acquisition_deadline_exceeded = $false
        acquisition_error = $null
    }
    $sourceFile = Get-Item -LiteralPath $Source -ErrorAction Stop
    if ($sourceFile.Length -gt $MaxBytes) {
        $copy.scan_limit_exceeded = $true
        return $copy
    }
    $acquisition = Open-KitLogSharedRead `
        -Path $sourceFile.FullName `
        -AcquisitionTimeoutMilliseconds $AcquisitionTimeoutMilliseconds `
        -AcquisitionRetryMilliseconds $AcquisitionRetryMilliseconds
    $copy.acquisition_succeeded = $acquisition.succeeded
    $copy.acquisition_attempts = $acquisition.attempts
    $copy.acquisition_elapsed_ms = $acquisition.elapsed_ms
    $copy.acquisition_deadline_exceeded = $acquisition.deadline_exceeded
    $copy.acquisition_error = $acquisition.error
    if (-not $acquisition.succeeded) {
        return $copy
    }

    $temporaryDestination = "$Destination.tmp"
    $inputStream = $acquisition.stream
    $outputStream = $null
    try {
        $outputStream = [IO.FileStream]::new(
            $temporaryDestination,
            [IO.FileMode]::Create,
            [IO.FileAccess]::Write,
            [IO.FileShare]::None
        )
        $buffer = [byte[]]::new(65536)
        while (0 -lt ($bytesRead = $inputStream.Read($buffer, 0, $buffer.Length))) {
            if (($copy.bytes_copied + $bytesRead) -gt $MaxBytes) {
                $copy.scan_limit_exceeded = $true
                break
            }
            $outputStream.Write($buffer, 0, $bytesRead)
            $copy.bytes_copied += $bytesRead
        }
    }
    finally {
        if ($null -ne $outputStream) {
            $outputStream.Dispose()
        }
        $inputStream.Dispose()
    }
    if ($copy.scan_limit_exceeded) {
        Remove-Item -LiteralPath $temporaryDestination -Force -ErrorAction SilentlyContinue
        return $copy
    }
    Move-Item -LiteralPath $temporaryDestination -Destination $Destination -Force
    $copy.succeeded = $true
    return $copy
}

function Set-WrapperTerminalState {
    param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Value)

    $Value.finished_utc = [DateTime]::UtcNow.ToString('o')
    $Value.finalized = $true
    $lifecycle = $Value.lifecycle
    $Value.pass_gates = [ordered]@{
        finalized_wrapper_evidence = $Value.finalized
        no_wrapper_exception = $null -eq $Value.wrapper_exception
        bounded_log_scan_completed = (
            $Value.log_scan_completed -and -not $Value.log_scan_limit_exceeded
        )
        log_acquisition_succeeded = -not $Value.log_acquisition_failed
        run_log_copy_succeeded = $Value.log_copy_succeeded
        run_log_snapshot_stable = -not $Value.log_snapshot_changed
        probe_pass = $Value.probe_evidence_present -and $Value.probe_status -eq 'PASS'
        repository_provenance_pass = $Value.repository_provenance_pass
        all_required_checks_pass = (
            $Value.missing_required_checks.Count -eq 0 -and
            $Value.failed_required_checks.Count -eq 0
        )
        stage_close_pass = (
            $Value.probe_stage_close_pass -and
            $null -ne $lifecycle -and
            $lifecycle.stage_close_pass
        )
        lifecycle_finalized = (
            $Value.lifecycle_evidence_present -and
            $null -ne $lifecycle -and
            $lifecycle.identity_matches -and
            $lifecycle.probe_finalized -and
            $lifecycle.run_end_emitted -and
            $lifecycle.observer_release_verified
        )
        post_quit_observed = (
            $null -ne $lifecycle -and
            $lifecycle.post_quit_observed -and
            $Value.lifecycle_post_quit_marker_detected
        )
        pre_shutdown_observed = (
            $null -ne $lifecycle -and
            $lifecycle.pre_shutdown_observed -and
            $Value.lifecycle_pre_shutdown_marker_detected
        )
        natural_zero_exit = (
            $Value.wait_completed -and
            $Value.termination_kind -eq 'NATURAL' -and
            $Value.has_exited -eq $true -and
            $Value.process_exit_code -eq 0
        )
        no_timeout_or_forced_termination = (
            -not $Value.timed_out -and
            -not $Value.forced_termination_attempted -and
            -not $Value.forced_termination
        )
        run_markers_observed = (
            $Value.run_start_marker_detected -and
            $Value.run_end_marker_detected -and
            $Value.run_end_status -eq 'PASS'
        )
        expected_error_marker_observed = $Value.expected_error_marker_detected
        no_unexpected_python_or_kit_errors = $Value.unexpected_error_count -eq 0
    }
    $success = @($Value.pass_gates.Values | Where-Object { -not $_ }).Count -eq 0
    if ($success) {
        $Value.status = 'PASS'
        $Value.failure = $null
    }
    else {
        $Value.status = 'FAIL'
        if ($null -eq $Value.failure) {
            $Value.failure = 'Runtime probe did not satisfy all approved wrapper PASS gates.'
        }
    }
    return $success
}

function Invoke-OfflineSelfTest {
    $checks = [ordered]@{}
    $checks.simple_argument = (ConvertTo-NativeArgument -Value 'plain') -eq 'plain'
    $checks.space_argument = (ConvertTo-NativeArgument -Value 'two words') -eq '"two words"'
    $checks.trailing_slash_argument = (
        ConvertTo-NativeArgument -Value 'C:\QA Path\'
    ) -eq '"C:\QA Path\\"'
    $devPath = 'C:\QA Path\llm_pda.simulator'
    $devPathsJson = ConvertTo-Json -Compress -InputObject @($devPath)
    $checks.one_element_dev_paths = $devPathsJson -eq '["C:\\QA Path\\llm_pda.simulator"]'

    $required = @('repository_extension_selected')
    $probeFixture = [pscustomobject]@{
        status = 'PASS'
        checks = @([pscustomobject]@{ name = 'repository_extension_selected'; status = 'PASS' })
        cleanup = [pscustomobject]@{
            stage_close = [pscustomobject]@{ attempted = $true; completed = $true; succeeded = $true }
        }
    }
    $probeSummary = Get-ProbeSummary -ProbeEvidence $probeFixture -RequiredChecks $required
    $checks.probe_parser = (
        $probeSummary.repository_provenance_pass -and
        $probeSummary.stage_close_pass -and
        $probeSummary.missing_required_checks.Count -eq 0
    )

    $lifecycleFixture = [pscustomobject]@{
        schema = 'llm_pda_kit_runtime_lifecycle_v1'
        run_id = 'offline-test'
        post_quit = [pscustomobject]@{ observed = $true }
        pre_shutdown = [pscustomobject]@{ observed = $true }
        probe_finalized = $true
        run_end_emitted = $true
        observer_ownership_released = $true
        observer_count_before_release = 2
        observer_count_after_release = 0
        timeline_stop = [pscustomobject]@{ succeeded = $true }
        stage_close = [pscustomobject]@{ attempted = $true; completed = $true; succeeded = $true }
    }
    $lifecycleSummary = Get-LifecycleSummary -LifecycleEvidence $lifecycleFixture -RunId 'offline-test'
    $checks.lifecycle_parser = (
        $lifecycleSummary.identity_matches -and
        $lifecycleSummary.post_quit_observed -and
        $lifecycleSummary.pre_shutdown_observed -and
        $lifecycleSummary.probe_finalized -and
        $lifecycleSummary.run_end_emitted -and
        $lifecycleSummary.observer_release_verified -and
        $lifecycleSummary.timeline_stop_pass -and
        $lifecycleSummary.stage_close_pass
    )

    $selfTestRoot = Join-Path ([IO.Path]::GetTempPath()) ('llm-pda-wrapper-selftest-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $selfTestRoot | Out-Null
    try {
        $checkpointPath = Join-Path $selfTestRoot 'wrapper_evidence.json'
        $checkpointFixture = [ordered]@{ finalized = $false; checkpoints = @() }
        Write-WrapperCheckpoint -Value $checkpointFixture -Path $checkpointPath -Name 'initialized'
        $initial = Get-Content -Raw -LiteralPath $checkpointPath | ConvertFrom-Json
        $checkpointFixture.finalized = $true
        Write-WrapperCheckpoint -Value $checkpointFixture -Path $checkpointPath -Name 'finalized'
        $final = Get-Content -Raw -LiteralPath $checkpointPath | ConvertFrom-Json
        $checks.atomic_checkpoints = (
            -not $initial.finalized -and
            $initial.checkpoints[0].name -eq 'initialized' -and
            $final.finalized -and
            $final.checkpoints[-1].name -eq 'finalized'
        )

        $syntheticLogPath = Join-Path $selfTestRoot 'synthetic_kit.log'
        $writer = [IO.StreamWriter]::new($syntheticLogPath, $false, [Text.UTF8Encoding]::new($false))
        try {
            for ($index = 0; $index -lt 25000; $index++) {
                $writer.WriteLine("unrelated startup line $index")
            }
            $writer.WriteLine('LLM_PDA_QA RUN_START run_id=offline-test')
            $writer.WriteLine('[Error] LLM_PDA_QA_EXPECTED_ERROR run_id=offline-test')
            $writer.WriteLine('LLM_PDA_QA RUN_END run_id=offline-test status=PASS')
            $writer.WriteLine('LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=offline-test')
            $writer.WriteLine('LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=offline-test')
            $writer.WriteLine('[Error] bounded scanner regression fixture')
        }
        finally {
            $writer.Dispose()
        }
        $scan = Read-KitLogEvidence `
            -Path $syntheticLogPath `
            -RunMarker 'LLM_PDA_QA RUN_START run_id=offline-test' `
            -EndMarker 'LLM_PDA_QA RUN_END run_id=offline-test' `
            -ExpectedErrorMarker 'LLM_PDA_QA_EXPECTED_ERROR run_id=offline-test' `
            -PostQuitMarker 'LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=offline-test' `
            -PreShutdownMarker 'LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=offline-test'
        $checks.streaming_log_scanner = (
            $scan.line_count -eq 25006 -and
            $scan.acquisition_succeeded -and
            $scan.run_start_marker_detected -and
            $scan.run_end_marker_count -eq 1 -and
            $scan.run_end_status -eq 'PASS' -and
            $scan.expected_error_marker_detected -and
            $scan.lifecycle_post_quit_marker_detected -and
            $scan.lifecycle_pre_shutdown_marker_detected -and
            $scan.unexpected_error_count -eq 1 -and
            $scan.unexpected_error_samples.Count -eq 1
        )
        $limitedScan = Read-KitLogEvidence `
            -Path $syntheticLogPath `
            -RunMarker 'LLM_PDA_QA RUN_START run_id=offline-test' `
            -EndMarker 'LLM_PDA_QA RUN_END run_id=offline-test' `
            -ExpectedErrorMarker 'LLM_PDA_QA_EXPECTED_ERROR run_id=offline-test' `
            -PostQuitMarker 'LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=offline-test' `
            -PreShutdownMarker 'LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=offline-test' `
            -MaxBytes 1
        $checks.log_size_limit_fails_closed = (
            $limitedScan.scan_limit_exceeded -and -not $limitedScan.run_start_marker_detected
        )

        $sharedLogPath = Join-Path $selfTestRoot 'shared_writer_kit.log'
        $sharedWriterStream = [IO.FileStream]::new(
            $sharedLogPath,
            [IO.FileMode]::Create,
            [IO.FileAccess]::Write,
            ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)
        )
        $sharedWriter = [IO.StreamWriter]::new(
            $sharedWriterStream,
            [Text.UTF8Encoding]::new($false),
            1024,
            $true
        )
        try {
            $sharedWriter.WriteLine('LLM_PDA_QA RUN_START run_id=shared-test')
            $sharedWriter.WriteLine('[Error] LLM_PDA_QA_EXPECTED_ERROR run_id=shared-test')
            $sharedWriter.WriteLine('LLM_PDA_QA RUN_END run_id=shared-test status=PASS')
            $sharedWriter.WriteLine('LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=shared-test')
            $sharedWriter.WriteLine('LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=shared-test')
            $sharedWriter.Flush()
            $sharedWriterStream.Flush()
            $sharedScan = Read-KitLogEvidence `
                -Path $sharedLogPath `
                -RunMarker 'LLM_PDA_QA RUN_START run_id=shared-test' `
                -EndMarker 'LLM_PDA_QA RUN_END run_id=shared-test' `
                -ExpectedErrorMarker 'LLM_PDA_QA_EXPECTED_ERROR run_id=shared-test' `
                -PostQuitMarker 'LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=shared-test' `
                -PreShutdownMarker 'LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=shared-test'
            $checks.shared_writer_acquisition = (
                $sharedScan.acquisition_succeeded -and
                $sharedScan.acquisition_attempts -eq 1 -and
                $sharedScan.run_start_marker_detected -and
                $sharedScan.run_end_marker_count -eq 1
            )
            $sharedCopyPath = Join-Path $selfTestRoot 'shared_writer_copy.log'
            $sharedCopy = Copy-KitLogShared -Source $sharedLogPath -Destination $sharedCopyPath
            $checks.shared_writer_copy = (
                $sharedCopy.succeeded -and
                $sharedCopy.acquisition_succeeded -and
                $sharedCopy.bytes_copied -gt 0 -and
                (Get-Item -LiteralPath $sharedCopyPath).Length -eq $sharedCopy.bytes_copied
            )
        }
        finally {
            $sharedWriter.Dispose()
            $sharedWriterStream.Dispose()
        }

        $exclusiveLogPath = Join-Path $selfTestRoot 'exclusive_writer_kit.log'
        [IO.File]::WriteAllText($exclusiveLogPath, 'exclusive fixture')
        $exclusiveStream = [IO.FileStream]::new(
            $exclusiveLogPath,
            [IO.FileMode]::Open,
            [IO.FileAccess]::ReadWrite,
            [IO.FileShare]::None
        )
        try {
            $deadlineScan = Read-KitLogEvidence `
                -Path $exclusiveLogPath `
                -RunMarker 'LLM_PDA_QA RUN_START run_id=deadline-test' `
                -EndMarker 'LLM_PDA_QA RUN_END run_id=deadline-test' `
                -ExpectedErrorMarker 'LLM_PDA_QA_EXPECTED_ERROR run_id=deadline-test' `
                -PostQuitMarker 'LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=deadline-test' `
                -PreShutdownMarker 'LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=deadline-test' `
                -AcquisitionTimeoutMilliseconds 100 `
                -AcquisitionRetryMilliseconds 10
            $checks.acquisition_deadline_fails_closed = (
                -not $deadlineScan.acquisition_succeeded -and
                $deadlineScan.acquisition_deadline_exceeded -and
                $deadlineScan.acquisition_attempts -gt 1 -and
                $null -ne $deadlineScan.acquisition_error
            )
        }
        finally {
            $exclusiveStream.Dispose()
        }

        $terminalFixture = [ordered]@{
            status = 'RUNNING'
            finalized = $false
            finished_utc = $null
            failure = $null
            wrapper_exception = $null
            log_scan_completed = $true
            log_scan_limit_exceeded = $false
            log_acquisition_failed = $false
            log_copy_succeeded = $true
            log_snapshot_changed = $false
            probe_evidence_present = $true
            probe_status = 'PASS'
            repository_provenance_pass = $true
            missing_required_checks = @()
            failed_required_checks = @()
            probe_stage_close_pass = $true
            lifecycle_evidence_present = $true
            lifecycle = $lifecycleSummary
            lifecycle_post_quit_marker_detected = $true
            lifecycle_pre_shutdown_marker_detected = $true
            wait_completed = $true
            termination_kind = 'NATURAL'
            has_exited = $true
            process_exit_code = 0
            timed_out = $false
            forced_termination_attempted = $false
            forced_termination = $false
            run_start_marker_detected = $true
            run_end_marker_detected = $true
            run_end_status = 'PASS'
            expected_error_marker_detected = $true
            unexpected_error_count = 0
            pass_gates = $null
        }
        $naturalPass = Set-WrapperTerminalState -Value $terminalFixture
        $checks.natural_terminal_finalization = (
            $naturalPass -and $terminalFixture.finalized -and $terminalFixture.status -eq 'PASS'
        )
        $terminalFixture.status = 'RUNNING'
        $terminalFixture.finalized = $false
        $terminalFixture.finished_utc = $null
        $terminalFixture.pass_gates = $null
        $terminalFixture.failure = $null
        $terminalFixture.termination_kind = 'FORCED'
        $terminalFixture.process_exit_code = -1
        $terminalFixture.timed_out = $true
        $terminalFixture.forced_termination_attempted = $true
        $terminalFixture.forced_termination = $true
        $forcedPass = Set-WrapperTerminalState -Value $terminalFixture
        $checks.forced_terminal_finalization = (
            -not $forcedPass -and $terminalFixture.finalized -and $terminalFixture.status -eq 'FAIL'
        )
        $terminalFixture.status = 'RUNNING'
        $terminalFixture.finalized = $false
        $terminalFixture.finished_utc = $null
        $terminalFixture.pass_gates = $null
        $terminalFixture.failure = $null
        $terminalFixture.termination_kind = 'NATURAL'
        $terminalFixture.process_exit_code = 0
        $terminalFixture.timed_out = $false
        $terminalFixture.forced_termination_attempted = $false
        $terminalFixture.forced_termination = $false
        $terminalFixture.log_acquisition_failed = $true
        $terminalFixture.log_copy_succeeded = $false
        $deadlineTerminalPass = Set-WrapperTerminalState -Value $terminalFixture
        $checks.acquisition_deadline_terminal_failure = (
            -not $deadlineTerminalPass -and
            $terminalFixture.finalized -and
            $terminalFixture.status -eq 'FAIL' -and
            -not $terminalFixture.pass_gates.log_acquisition_succeeded
        )
    }
    finally {
        Remove-Item -LiteralPath $selfTestRoot -Recurse -Force
    }

    $passed = @($checks.Values | Where-Object { -not $_ }).Count -eq 0
    [ordered]@{ passed = $passed; checks = $checks } | ConvertTo-Json -Depth 5 -Compress
    if (-not $passed) {
        exit 1
    }
}

if ($OfflineSelfTest) {
    Invoke-OfflineSelfTest
    exit 0
}

$repositoryRoot = 'D:\ov\LLM-PDA-Simulator'
$scenePath = Join-Path $repositoryRoot 'scenes\highway_v4_physics.usda'
$extensionRoot = Join-Path $repositoryRoot 'extension\llm_pda.simulator'
$extensionId = 'llm_pda.simulator-0.8.0'
$probePath = Join-Path $PSScriptRoot 'foundation_observer_probe.py'
$kitLogRoot = Join-Path $env:USERPROFILE '.nvidia-omniverse\logs\Kit\llmpda.sim\0.1'
if (-not $EvidenceRoot) {
    $EvidenceRoot = Join-Path $repositoryRoot 'docs\qa\evidence\TASK-0001'
}

$runId = '{0}-{1}' -f ([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')), ([Guid]::NewGuid().ToString('N'))
$runDirectory = Join-Path $EvidenceRoot $runId
New-Item -ItemType Directory -Path $runDirectory | Out-Null
$probeEvidencePath = Join-Path $runDirectory 'kit_probe_evidence.json'
$lifecycleEvidencePath = Join-Path $runDirectory 'kit_lifecycle_evidence.json'
$wrapperEvidencePath = Join-Path $runDirectory 'wrapper_evidence.json'
$copiedLogPath = Join-Path $runDirectory 'kit_run.log'
$startedUtc = [DateTime]::UtcNow
$kitLogRoot = $runDirectory
$devPathsJson = ConvertTo-Json -Compress -InputObject @($extensionRoot)
$arguments = @(
    $Experience,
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
    "--/app/exts/devPaths=$devPathsJson",
    '--enable',
    $extensionId,
    "--/llmPdaQa/runId=$runId",
    "--/llmPdaQa/evidencePath=$probeEvidencePath",
    "--/llmPdaQa/lifecyclePath=$lifecycleEvidencePath",
    "--/llmPdaQa/scenePath=$scenePath",
    "--/llmPdaQa/extensionRoot=$extensionRoot",
    '--exec',
    $probePath
)
$nativeArguments = ($arguments | ForEach-Object { ConvertTo-NativeArgument -Value $_ }) -join ' '
$completeCommand = (ConvertTo-NativeArgument -Value $KitExecutable) + ' ' + $nativeArguments

$result = [ordered]@{
    schema = 'llm_pda_runtime_probe_wrapper_v2'
    run_id = $runId
    status = 'RUNNING'
    finalized = $false
    started_utc = $startedUtc.ToString('o')
    finished_utc = $null
    checkpoints = @()
    command = $completeCommand
    command_arguments = $arguments
    configured_dev_paths = @($extensionRoot)
    requested_extension_id = $extensionId
    kit_executable = $KitExecutable
    experience = $Experience
    scene = $scenePath
    extension_root = $extensionRoot
    probe = $probePath
    evidence_directory = $runDirectory
    kit_log_root = $kitLogRoot
    pre_run_kit_logs = @()
    preexisting_kit_process_ids = @()
    launched_process_id = $null
    wait_completed = $false
    timed_out = $false
    forced_termination_attempted = $false
    forced_termination = $false
    forced_termination_wait_timed_out = $false
    termination_kind = 'NOT_STARTED'
    has_exited = $null
    process_exit_code = $null
    run_start_marker_detected = $false
    run_end_marker_detected = $false
    run_end_status = $null
    expected_error_marker_detected = $false
    lifecycle_post_quit_marker_detected = $false
    lifecycle_pre_shutdown_marker_detected = $false
    log_scan_completed = $false
    log_scan_limit_exceeded = $false
    log_acquisition_failed = $false
    log_acquisition_attempts = 0
    log_acquisition_elapsed_ms = 0
    log_acquisition_error = $null
    log_copy_succeeded = $false
    log_copy_bytes = 0
    log_copy_acquisition_attempts = 0
    log_copy_acquisition_elapsed_ms = 0
    log_snapshot_changed = $false
    log_scan_candidate_count = 0
    log_scan_file_bytes = $null
    log_scan_line_count = 0
    unexpected_error_count = 0
    unexpected_error_lines = @()
    selected_kit_log = $null
    copied_kit_log = $null
    probe_evidence_present = $false
    probe_status = $null
    missing_required_checks = @()
    failed_required_checks = @()
    repository_provenance_pass = $false
    probe_stage_close_pass = $false
    lifecycle_evidence_present = $false
    lifecycle = $null
    pass_gates = $null
    wrapper_exception = $null
    failure = $null
}

function Save-OwnedProcessSnapshot {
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
        $endpoints = @(& netstat.exe -ano | Where-Object { $_ -match '\s(\d+)\s*$' -and $ids.Contains([int]$Matches[1]) })
    } else { $endpoints = @() }
    $snapshot = [ordered]@{label=$Label; timestamp_utc=$snapshotUtc; root_pid=$rootId; processes=$owned; observed_owned_history=@($ownedHistory.Values); endpoints=$endpoints}
    $networkSnapshots.Add($snapshot)
    Write-JsonAtomic -Value @($networkSnapshots) -Path (Join-Path $runDirectory 'owned_process_network_snapshots.json')
}
$networkSnapshots = [System.Collections.Generic.List[object]]::new()
$ownedHistory = @{}

$process = $null
$exitCode = 1
$finalWriteSucceeded = $false
Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'initialized_before_launch'

try {
    foreach ($requiredPath in @($KitExecutable, $Experience, $scenePath, $extensionRoot, $probePath)) {
        if (-not (Test-Path -LiteralPath $requiredPath)) {
            throw "Required runtime-probe path does not exist: $requiredPath"
        }
    }
    $result.kit_executable = (Resolve-Path -LiteralPath $KitExecutable).Path
    $result.experience = (Resolve-Path -LiteralPath $Experience).Path
    $result.scene = (Resolve-Path -LiteralPath $scenePath).Path
    $result.extension_root = (Resolve-Path -LiteralPath $extensionRoot).Path
    $result.probe = (Resolve-Path -LiteralPath $probePath).Path
    if (Test-Path -LiteralPath $kitLogRoot) {
        $result.pre_run_kit_logs = @(
            Get-ChildItem -LiteralPath $kitLogRoot -File -Filter '*.log' | ForEach-Object {
                [ordered]@{
                    path = $_.FullName
                    length = $_.Length
                    last_write_utc = $_.LastWriteTimeUtc.ToString('o')
                }
            }
        )
    }
    Save-OwnedProcessSnapshot -Label 'before_launch'
    $result.preexisting_kit_process_ids = @(
        Get-Process -Name 'kit' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id
    )
    Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'prelaunch_validated'

    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $KitExecutable
    $startInfo.Arguments = $nativeArguments
    $startInfo.WorkingDirectory = $repositoryRoot
    $startInfo.UseShellExecute = $false
    $startInfo.WindowStyle = [System.Diagnostics.ProcessWindowStyle]::Hidden
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $startInfo
    if (-not $process.Start()) {
        throw 'System.Diagnostics.Process.Start returned false.'
    }
    $result.launched_process_id = $process.Id
    Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'process_launched'

    $timeoutMilliseconds = [Math]::Max(1, $TimeoutSeconds) * 1000
    $deadlineUtc = [DateTime]::UtcNow.AddMilliseconds($timeoutMilliseconds)
    $finishedNaturally = $false
    while ([DateTime]::UtcNow -lt $deadlineUtc) {
        if ($process.WaitForExit(1000)) { $finishedNaturally = $true; break }
        Save-OwnedProcessSnapshot -Label 'during_run'
    }
    Save-OwnedProcessSnapshot -Label 'after_process_exit_or_timeout'
    if ($finishedNaturally) {
        $result.wait_completed = $true
        $result.termination_kind = 'NATURAL'
    }
    else {
        $result.timed_out = $true
        $result.forced_termination_attempted = $true
        $result.termination_kind = 'FORCED'
        # Contain only the process created above; never enumerate or terminate other Kit processes.
        $process.Kill()
        $result.forced_termination = $true
        if ($process.WaitForExit(30000)) {
            $result.wait_completed = $true
        }
        else {
            $result.forced_termination_wait_timed_out = $true
            $result.wait_completed = $false
            $result.termination_kind = 'FORCE_FAILED'
        }
    }
    $process.Refresh()
    $result.has_exited = $process.HasExited
    if ($process.HasExited) {
        $result.process_exit_code = $process.ExitCode
    }
    Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'process_wait_complete'

    $runMarker = "LLM_PDA_QA RUN_START run_id=$runId"
    $endMarker = "LLM_PDA_QA RUN_END run_id=$runId"
    $expectedErrorMarker = "LLM_PDA_QA_EXPECTED_ERROR run_id=$runId"
    $postQuitMarker = "LLM_PDA_QA LIFECYCLE_POST_QUIT run_id=$runId"
    $preShutdownMarker = "LLM_PDA_QA LIFECYCLE_PRE_SHUTDOWN run_id=$runId"
    $candidateLogs = @()
    if (Test-Path -LiteralPath $kitLogRoot) {
        $candidateLogs = @(
            Get-ChildItem -LiteralPath $kitLogRoot -File -Filter '*.log' |
                Where-Object { $_.LastWriteTimeUtc -ge $startedUtc.AddSeconds(-2) } |
                Sort-Object LastWriteTimeUtc -Descending
        )
    }

    $result.log_scan_candidate_count = $candidateLogs.Count
    $maxCandidateLogs = 16
    if ($candidateLogs.Count -gt $maxCandidateLogs) {
        $result.log_scan_limit_exceeded = $true
    }
    $selectedLog = $null
    $selectedScan = $null
    foreach ($candidateLog in @($candidateLogs | Select-Object -First $maxCandidateLogs)) {
        $candidateScan = Read-KitLogEvidence `
            -Path $candidateLog.FullName `
            -RunMarker $runMarker `
            -EndMarker $endMarker `
            -ExpectedErrorMarker $expectedErrorMarker `
            -PostQuitMarker $postQuitMarker `
            -PreShutdownMarker $preShutdownMarker
        if ($candidateScan.scan_limit_exceeded) {
            $result.log_scan_limit_exceeded = $true
            continue
        }
        $result.log_acquisition_attempts += $candidateScan.acquisition_attempts
        $result.log_acquisition_elapsed_ms += $candidateScan.acquisition_elapsed_ms
        if (-not $candidateScan.acquisition_succeeded) {
            $result.log_acquisition_failed = $true
            $result.log_acquisition_error = $candidateScan.acquisition_error
            continue
        }
        if ($candidateScan.run_start_marker_detected) {
            $selectedLog = $candidateLog
            $selectedScan = $candidateScan
            break
        }
    }
    $result.log_scan_completed = $true
    if ($null -ne $selectedLog) {
        $result.run_start_marker_detected = $selectedScan.run_start_marker_detected
        $result.run_end_marker_detected = $selectedScan.run_end_marker_count -eq 1
        $result.run_end_status = $selectedScan.run_end_status
        $result.expected_error_marker_detected = $selectedScan.expected_error_marker_detected
        $result.lifecycle_post_quit_marker_detected = (
            $selectedScan.lifecycle_post_quit_marker_detected
        )
        $result.lifecycle_pre_shutdown_marker_detected = (
            $selectedScan.lifecycle_pre_shutdown_marker_detected
        )
        $result.log_scan_file_bytes = $selectedScan.file_bytes
        $result.log_scan_line_count = $selectedScan.line_count
        $result.unexpected_error_count = $selectedScan.unexpected_error_count
        $result.unexpected_error_lines = $selectedScan.unexpected_error_samples
        $result.selected_kit_log = $selectedLog.FullName
        $copyResult = Copy-KitLogShared `
            -Source $selectedLog.FullName `
            -Destination $copiedLogPath
        $result.log_copy_succeeded = $copyResult.succeeded
        $result.log_copy_bytes = $copyResult.bytes_copied
        $result.log_copy_acquisition_attempts = $copyResult.acquisition_attempts
        $result.log_copy_acquisition_elapsed_ms = $copyResult.acquisition_elapsed_ms
        if ($copyResult.scan_limit_exceeded) {
            $result.log_scan_limit_exceeded = $true
        }
        if (-not $copyResult.acquisition_succeeded) {
            $result.log_acquisition_failed = $true
            $result.log_acquisition_error = $copyResult.acquisition_error
        }
        if ($copyResult.succeeded) {
            $result.copied_kit_log = $copiedLogPath
            $result.log_snapshot_changed = (
                $copyResult.bytes_copied -ne $selectedScan.file_bytes
            )
        }
    }
    Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'kit_log_parsed'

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
    $result.probe_evidence_present = Test-Path -LiteralPath $probeEvidencePath
    if ($result.probe_evidence_present) {
        $probeEvidence = Get-Content -Raw -LiteralPath $probeEvidencePath | ConvertFrom-Json
        $probeSummary = Get-ProbeSummary -ProbeEvidence $probeEvidence -RequiredChecks $requiredChecks
        $result.probe_status = $probeSummary.status
        $result.missing_required_checks = $probeSummary.missing_required_checks
        $result.failed_required_checks = $probeSummary.failed_required_checks
        $result.repository_provenance_pass = $probeSummary.repository_provenance_pass
        $result.probe_stage_close_pass = $probeSummary.stage_close_pass
    }

    $result.lifecycle_evidence_present = Test-Path -LiteralPath $lifecycleEvidencePath
    if ($result.lifecycle_evidence_present) {
        $lifecycleEvidence = Get-Content -Raw -LiteralPath $lifecycleEvidencePath | ConvertFrom-Json
        $result.lifecycle = Get-LifecycleSummary -LifecycleEvidence $lifecycleEvidence -RunId $runId
    }
    Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'probe_and_lifecycle_parsed'
}
catch {
    $result.wrapper_exception = $_.Exception.ToString()
    $result.failure = 'Wrapper exception prevented completion of one or more PASS gates.'
    try {
        Write-WrapperCheckpoint -Value $result -Path $wrapperEvidencePath -Name 'wrapper_exception'
    }
    catch {
        # The outermost final write remains the authoritative attempt.
    }
}
finally {
    if ($null -ne $process) {
        try {
            $process.Refresh()
            $result.has_exited = $process.HasExited
            if ($process.HasExited) {
                $result.process_exit_code = $process.ExitCode
            }
        }
        catch {
            if ($null -eq $result.wrapper_exception) {
                $result.wrapper_exception = $_.Exception.ToString()
            }
        }
    }

    try {
        $result.lifecycle_evidence_present = Test-Path -LiteralPath $lifecycleEvidencePath
        if ($result.lifecycle_evidence_present) {
            $lifecycleEvidence = Get-Content -Raw -LiteralPath $lifecycleEvidencePath | ConvertFrom-Json
            $result.lifecycle = Get-LifecycleSummary -LifecycleEvidence $lifecycleEvidence -RunId $runId
        }
    }
    catch {
        if ($null -eq $result.wrapper_exception) {
            $result.wrapper_exception = $_.Exception.ToString()
        }
    }

    if (Set-WrapperTerminalState -Value $result) {
        $exitCode = 0
    }
    else {
        $exitCode = 1
    }
    $result.checkpoints += [ordered]@{
        name = 'outermost_finalized'
        timestamp_utc = [DateTime]::UtcNow.ToString('o')
    }
    try {
        Write-JsonAtomic -Value $result -Path $wrapperEvidencePath
        $finalWriteSucceeded = $true
    }
    finally {
        if ($null -ne $process) {
            $process.Dispose()
        }
    }
    Write-Output "Runtime probe evidence: $runDirectory"
}

if (-not $finalWriteSucceeded) {
    exit 1
}
exit $exitCode
