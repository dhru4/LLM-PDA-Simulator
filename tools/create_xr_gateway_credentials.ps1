#requires -Version 7.0
param(
    [Parameter(Mandatory = $true)][string]$PrivateDirectory,
    [string]$Hostname = 'localhost',
    [int]$Port = 9443,
    [ValidateSet(1,2,3)][int]$ProtocolVersion = 1,
    [string]$Origin = 'https://localhost',
    [switch]$Cleanup
)
$ErrorActionPreference = 'Stop'
$privateRoot = [IO.Path]::GetFullPath($PrivateDirectory)
$repositoryRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
if ($privateRoot.TrimEnd('\','/') -eq [IO.Path]::GetPathRoot($privateRoot).TrimEnd('\','/')) { throw 'A filesystem root cannot be a private directory.' }
if ($privateRoot.Equals($repositoryRoot, [StringComparison]::OrdinalIgnoreCase) -or
    $privateRoot.StartsWith($repositoryRoot + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Private credentials must be outside the repository.'
}
$marker = Join-Path $privateRoot '.llmpda-xr-credentials'
if ($Cleanup) {
    $directoryItem = Get-Item -LiteralPath $privateRoot
    if ($directoryItem.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Refusing reparse target.' }
    if (!(Test-Path -LiteralPath $marker -PathType Leaf) -or
        (Get-Item -LiteralPath $marker).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Not an owned credential directory.' }
    $ownership = Get-Content -LiteralPath $marker -Raw | ConvertFrom-Json
    if ($ownership.schema -ne 'llmpda-xr-ephemeral-v1' -or $ownership.path -ne $privateRoot -or
        $ownership.owner -ne [Security.Principal.WindowsIdentity]::GetCurrent().User.Value) { throw 'Wrong directory ownership.' }
    foreach ($child in (Get-ChildItem -LiteralPath $privateRoot -Recurse -Force)) {
        if ($child.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Refusing nested reparse target.' }
    }
    # The absolute target and ownership marker have been checked above.
    Remove-Item -LiteralPath $privateRoot -Recurse -Force
    return
}
if (Test-Path -LiteralPath $privateRoot) { throw 'Use a new private directory; never overwrite credentials.' }
if ($Port -lt 1 -or $Port -gt 65535 -or $Hostname -notmatch '^[A-Za-z0-9.-]+$') { throw 'Invalid endpoint.' }
$null = New-Item -ItemType Directory -Path $privateRoot
$acl = [Security.AccessControl.DirectorySecurity]::new()
$acl.SetAccessRuleProtection($true, $false)
$sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
foreach ($identity in @($sid, [Security.Principal.SecurityIdentifier]::new('S-1-5-18'))) {
    $rule = [Security.AccessControl.FileSystemAccessRule]::new($identity, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
}
Set-Acl -LiteralPath $privateRoot -AclObject $acl
@{schema='llmpda-xr-ephemeral-v1';path=$privateRoot;owner=$sid.Value} | ConvertTo-Json | Set-Content -LiteralPath $marker
$caKey = $leafKey = $ca = $leafPublic = $leaf = $null
try {
    $caKey = [Security.Cryptography.RSA]::Create(3072)
    $leafKey = [Security.Cryptography.RSA]::Create(3072)
    $hash = [Security.Cryptography.HashAlgorithmName]::SHA256
    $padding = [Security.Cryptography.RSASignaturePadding]::Pkcs1
    $now = [DateTimeOffset]::UtcNow
    $caRequest = [Security.Cryptography.X509Certificates.CertificateRequest]::new('CN=LLMPDA ephemeral WSS test CA', $caKey, $hash, $padding)
    $caRequest.CertificateExtensions.Add([Security.Cryptography.X509Certificates.X509BasicConstraintsExtension]::new($true, $false, 0, $true))
    $caRequest.CertificateExtensions.Add([Security.Cryptography.X509Certificates.X509KeyUsageExtension]::new('KeyCertSign', $true))
    $ca = $caRequest.CreateSelfSigned($now.AddMinutes(-1), $now.AddHours(4))
    $leafRequest = [Security.Cryptography.X509Certificates.CertificateRequest]::new("CN=$Hostname", $leafKey, $hash, $padding)
    $san = [Security.Cryptography.X509Certificates.SubjectAlternativeNameBuilder]::new()
    $address = $null
    if ([Net.IPAddress]::TryParse($Hostname, [ref]$address)) { $san.AddIpAddress($address) } else { $san.AddDnsName($Hostname) }
    $leafRequest.CertificateExtensions.Add($san.Build())
    $leafRequest.CertificateExtensions.Add([Security.Cryptography.X509Certificates.X509BasicConstraintsExtension]::new($false, $false, 0, $true))
    $leafRequest.CertificateExtensions.Add([Security.Cryptography.X509Certificates.X509KeyUsageExtension]::new('DigitalSignature,KeyEncipherment', $true))
    $usages = [Security.Cryptography.OidCollection]::new()
    $null = $usages.Add([Security.Cryptography.Oid]::new('1.3.6.1.5.5.7.3.1'))
    $leafRequest.CertificateExtensions.Add([Security.Cryptography.X509Certificates.X509EnhancedKeyUsageExtension]::new($usages, $false))
    $serial = [byte[]]::new(16)
    [Security.Cryptography.RandomNumberGenerator]::Fill($serial)
    $leafPublic = $leafRequest.Create($ca, $now.AddMinutes(-1), $now.AddHours(4).AddSeconds(-1), $serial)
    $certificatePath = Join-Path $privateRoot 'server.pem'
    $keyPath = Join-Path $privateRoot 'server-key.pem'
    [IO.File]::WriteAllText((Join-Path $privateRoot 'ca.pem'), $ca.ExportCertificatePem())
    [IO.File]::WriteAllText($certificatePath, $leafPublic.ExportCertificatePem())
    [IO.File]::WriteAllText($keyPath, $leafKey.ExportPkcs8PrivateKeyPem())
    $grantBytes = [byte[]]::new(32)
    [Security.Cryptography.RandomNumberGenerator]::Fill($grantBytes)
    $grant = [Convert]::ToBase64String($grantBytes).TrimEnd('=').Replace('+','-').Replace('/','_')
    $configPath = Join-Path $privateRoot 'gateway.json'
    $config = @{address='127.0.0.1'; port=$Port; authority="${Hostname}:$Port"; origins=@($Origin);
        certificate=$certificatePath; private_key=$keyPath; client_id='xr-client'; permissions=@();
        grant=$grant; grant_expires_at=$now.AddMinutes(15).ToUnixTimeSeconds(); catalog=@(); lan_approved=$false}
    if ($ProtocolVersion -ne 1) { $config.protocol_version = $ProtocolVersion }
    [IO.File]::WriteAllText($configPath, ($config | ConvertTo-Json -Depth 10))
    $grant = $null
    [Array]::Clear($grantBytes)
    Write-Output ('CA SHA256: ' + $ca.GetCertHashString([Security.Cryptography.HashAlgorithmName]::SHA256))
    Write-Output ('Server SHA256: ' + $leafPublic.GetCertHashString([Security.Cryptography.HashAlgorithmName]::SHA256))
    Write-Output ('Private config: ' + $configPath)
} finally {
    foreach ($resource in @($leaf, $leafPublic, $ca, $leafKey, $caKey)) { if ($null -ne $resource) { $resource.Dispose() } }
}
