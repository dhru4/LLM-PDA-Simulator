$ErrorActionPreference = 'Stop'
$taskHosts = 'C:\Windows\System32\drivers\etc\hosts'
$taskEvidence = 'D:\ov\LLM-PDA-Simulator\docs\qa\evidence\TASK-0032\orchestrator'
$taskReceipt = Join-Path $taskEvidence 'hosts-setup-result-20261007.json'
try {
    $taskBefore = [IO.File]::ReadAllBytes($taskHosts)
    $taskText = [Text.Encoding]::UTF8.GetString($taskBefore)
    $taskMatches = @($taskText -split "`r?`n" | Where-Object {
        ($_ -replace '#.*$', '') -match '(^|\s)xr-demo\.test(\s|$)'
    })
    if ($taskMatches.Count) {
        if ($taskMatches.Count -ne 1 -or ($taskMatches[0] -replace '#.*$', '').Trim() -ne '127.0.0.1 xr-demo.test') {
            throw 'Conflicting hostname entry; no hosts change made.'
        }
        $taskChanged = $false
    } else {
        $taskBackup = Join-Path $taskEvidence 'hosts-before-task7-20261007.bin'
        if (Test-Path -LiteralPath $taskBackup) { throw 'Backup already exists; inspect before any change.' }
        [IO.File]::WriteAllBytes($taskBackup, $taskBefore)
        $taskAppend = [Text.Encoding]::ASCII.GetBytes("`r`n127.0.0.1 xr-demo.test`r`n")
        $taskHandle = [IO.File]::Open($taskHosts, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::Read)
        try {
            $taskActual = New-Object byte[] $taskHandle.Length
            if ($taskHandle.Read($taskActual, 0, $taskActual.Length) -ne $taskBefore.Length -or
                [Convert]::ToBase64String($taskActual) -ne [Convert]::ToBase64String($taskBefore)) {
                throw 'Hosts changed concurrently; no append performed.'
            }
            $null = $taskHandle.Seek(0, [IO.SeekOrigin]::End)
            $taskHandle.Write($taskAppend, 0, $taskAppend.Length)
            $taskHandle.Flush($true)
        } finally { $taskHandle.Dispose() }
        $taskChanged = $true
    }
    @{success=$true;changed=$taskChanged;hostname='xr-demo.test';address='127.0.0.1';after_sha256=(Get-FileHash -LiteralPath $taskHosts -Algorithm SHA256).Hash} |
        ConvertTo-Json | Set-Content -LiteralPath $taskReceipt -Encoding UTF8
} catch {
    @{success=$false;error=$_.Exception.Message} | ConvertTo-Json | Set-Content -LiteralPath $taskReceipt -Encoding UTF8
    exit 1
}
