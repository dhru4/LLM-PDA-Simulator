# Offline Windows speech authoring. Requires exact explicit settings and manual review.
param(
    [Parameter(Mandatory=$true)][string]$Text,
    [Parameter(Mandatory=$true)][string]$Voice,
    [Parameter(Mandatory=$true)][ValidateRange(-10,10)][int]$Rate,
    [Parameter(Mandatory=$true)][ValidateRange(0,100)][int]$Volume,
    [Parameter(Mandatory=$true)][string]$Output
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$target = [System.IO.Path]::GetFullPath($Output)
if ([System.IO.File]::Exists($target)) { throw 'Refusing to overwrite an existing waveform.' }
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $synth.SelectVoice($Voice)
    if ($synth.Voice.Name -cne $Voice) { throw "Selected voice differs from requested exact voice: $($synth.Voice.Name)" }
    $synth.Rate = $Rate
    $synth.Volume = $Volume
    $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(
        [System.Speech.AudioFormat.EncodingFormat]::Pcm, 16000, 16, 1, 32000, 2, [byte[]]@())
    $synth.SetOutputToWaveFile($target, $format)
    $synth.Speak($Text)
    $synth.SetOutputToNull()
    Write-Output "voice=$($synth.Voice.Name) rate=$Rate volume=$Volume"
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = [System.IO.File]::ReadAllBytes($target)
        ([System.BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-', '').ToLowerInvariant()
    } finally {
        $sha.Dispose()
    }
} finally {
    $synth.Dispose()
}
