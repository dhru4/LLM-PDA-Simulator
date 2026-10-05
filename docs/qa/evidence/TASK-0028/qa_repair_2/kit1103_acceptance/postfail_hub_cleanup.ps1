$ErrorActionPreference='Stop'
$run=Get-Content 'D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/qa_repair_2/kit1103_acceptance/current_native_run.json' -Raw | ConvertFrom-Json
$recordPath=Join-Path $run.out 'postfail_hub_cleanup.json'
$expectedBirth=[DateTimeOffset]'2026-10-03T12:57:25.81714-07:00'
$expectedExe='C:\Users\Dhru\AppData\Local\ov\pkg\hub-2.3.0\target\release\hub.exe'
$hub=Get-CimInstance Win32_Process -Filter 'ProcessId=14520'
$otherKit=@(Get-CimInstance Win32_Process -Filter "Name='kit.exe'")
$children=@(Get-CimInstance Win32_Process -Filter 'ParentProcessId=14520')
$endpoints=@(Get-NetTCPConnection -OwningProcess 14520 -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,RemoteAddress,RemotePort,State,OwningProcess)
$before=[ordered]@{pid=14520;birth=if($hub){$hub.CreationDate.ToString('o')}else{$null};parent=if($hub){$hub.ParentProcessId}else{$null};exe=if($hub){$hub.ExecutablePath}else{$null};endpoints=$endpoints;other_kit_count=$otherKit.Count;child_count=$children.Count}
$allowed=$null -ne $hub -and ([DateTimeOffset]$hub.CreationDate).UtcDateTime -eq $expectedBirth.UtcDateTime -and $hub.ParentProcessId -eq 27392 -and $hub.ExecutablePath -eq $expectedExe -and $otherKit.Count -eq 0 -and $children.Count -eq 0 -and @($endpoints | Where-Object {$_.State -ne 'Listen'}).Count -eq 0
$result=[ordered]@{authority='Root exact post-FAIL Hub14520 housekeeping';utc=[DateTime]::UtcNow.ToString('o');before=$before;identity_allowed=$allowed;forced_cleanup=$false;original_cleanup_verdict='FAIL remains; beyond30s residual Hub';natural_pass=$false}
if (-not $allowed) {$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $recordPath -Encoding utf8;throw 'Abort: Hub identity/ownership/client absence not established'}
$verify=Get-CimInstance Win32_Process -Filter 'ProcessId=14520'
if ($null -eq $verify -or ([DateTimeOffset]$verify.CreationDate).UtcDateTime -ne $expectedBirth.UtcDateTime -or $verify.ExecutablePath -ne $expectedExe -or $verify.ParentProcessId -ne 27392) {throw 'Final Hub identity recheck failed'}
Stop-Process -Id 14520
$result.forced_cleanup=$true
for ($attempt=0;$attempt -lt 10;$attempt++) {if ($null -eq (Get-CimInstance Win32_Process -Filter 'ProcessId=14520')) {break};Start-Sleep -Milliseconds 100}
$after=Get-CimInstance Win32_Process -Filter 'ProcessId=14520'
$result.after_same_identity_present=$null -ne $after -and ([DateTimeOffset]$after.CreationDate).UtcDateTime -eq $expectedBirth.UtcDateTime -and $after.ExecutablePath -eq $expectedExe
$result.after_endpoints=@(Get-NetTCPConnection -OwningProcess 14520 -ErrorAction SilentlyContinue | Select-Object LocalAddress,LocalPort,State,OwningProcess)
$result.owner_meta=Get-CimInstance Win32_Process -Filter 'ProcessId=3308' | Select-Object ProcessId,ParentProcessId,ExecutablePath,@{N='CreationDate';E={$_.CreationDate.ToString('o')}}
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $recordPath -Encoding utf8
$result | ConvertTo-Json -Depth 6
