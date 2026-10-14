# Owner-authorized diagnostic only. No network/service/firewall/trust mutations.
$ErrorActionPreference = 'Stop'
$result = [ordered]@{
    schema = 'xr8_hotspot_admin_probe_v1'
    observed_at = [DateTimeOffset]::Now.ToString('o')
    administrator = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    errors = @()
    sharing_connections = @()
    private_connections = @()
    adapters = @()
    ipv4 = @()
}
function Record-Failure([string]$phase, $failure) {
    $result.errors += @{phase=$phase; hresult=('0x{0:X8}' -f $failure.Exception.HResult)}
}
$sharing = $null
try {
    $sharing = New-Object -ComObject HNetCfg.HNetShare
    $every = @($sharing.EnumEveryConnection)
    $result.every_enumeration_nonnull = ($null -ne $sharing.EnumEveryConnection)
    foreach ($connection in $every) {
        if ($null -eq $connection) { continue }
        $props = $sharing.NetConnectionProps($connection)
        $config = $sharing.INetSharingConfigurationForINetConnection($connection)
        $enabled = [bool]$config.SharingEnabled
        $kind = $null
        if ($enabled) { $kind = [int]$config.SharingConnectionType }
        $result.sharing_connections += @{guid=[string]$props.Guid; sharing_enabled=$enabled; sharing_type=$kind}
    }
} catch { Record-Failure 'sharing_every' $_ }
try {
    if ($null -eq $sharing) { throw 'Sharing manager unavailable' }
    $private = @($sharing.EnumPrivateConnections.Invoke(0))
    foreach ($connection in $private) {
        if ($null -eq $connection) { continue }
        $props = $sharing.NetConnectionProps($connection)
        $config = $sharing.INetSharingConfigurationForINetConnection($connection)
        $result.private_connections += @{guid=[string]$props.Guid; sharing_enabled=[bool]$config.SharingEnabled; sharing_type=[int]$config.SharingConnectionType}
    }
} catch { Record-Failure 'sharing_private' $_ }
try {
    [void][Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType=WindowsRuntime]
    [void][Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType=WindowsRuntime]
    $profile = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
    if ($null -eq $profile) { throw 'Internet profile unavailable' }
    $manager = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($profile)
    $result.tethering_state = $manager.TetheringOperationalState.ToString()
    $result.upstream_guid = $profile.NetworkAdapter.NetworkAdapterId.ToString()
} catch { Record-Failure 'tethering_read' $_ }
try {
    $result.adapters = @(Get-NetAdapter -IncludeHidden | ForEach-Object {
        @{guid=$_.InterfaceGuid.ToString(); index=[int]$_.ifIndex; status=$_.Status.ToString(); type=[int]$_.InterfaceType; physical_medium=[int]$_.NdisPhysicalMedium; virtual=[bool]$_.Virtual; hardware=[bool]$_.HardwareInterface}
    })
    $result.ipv4 = @(Get-NetIPAddress -AddressFamily IPv4 | ForEach-Object {
        @{index=[int]$_.InterfaceIndex; ip=$_.IPAddress; prefix=[int]$_.PrefixLength; state=$_.AddressState.ToString()}
    })
} catch { Record-Failure 'adapter_read' $_ }
if ($null -ne $sharing) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($sharing) }
$json = $result | ConvertTo-Json -Depth 8 -Compress
$outputPath = 'D:\ov\LLM-PDA-Simulator\docs\qa\evidence\TASK-0035\orchestrator\hotspot\admin_probe_result_01.json'
$bytes = [Text.UTF8Encoding]::new($false).GetBytes($json + [Environment]::NewLine)
$file = [IO.File]::Open($outputPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
try { $file.Write($bytes, 0, $bytes.Length) } finally { $file.Dispose() }
