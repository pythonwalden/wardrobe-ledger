$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Work = Join-Path $Root 'work'
$LogDir = Join-Path $Work 'logs'
$PidFile = Join-Path $Work 'student-clothing-manager.pid'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

function Stop-ManagedProcess([int]$ProcessId) {
    $process = Get-CimInstance Win32_Process -Filter "ProcessId=$ProcessId" -ErrorAction SilentlyContinue
    if (-not $process -or $process.CommandLine -notlike "*app.py*--data-dir*data*--port*8765*") { return $false }
    Stop-Process -Id $ProcessId -Force -ErrorAction SilentlyContinue
    return $true
}

$stopped = $false
if (Test-Path $PidFile) {
    $stopped = Stop-ManagedProcess ([int](Get-Content $PidFile -Raw).Trim())
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
}
if (-not $stopped) {
    $escapedRoot = [regex]::Escape($Root)
    $candidates = Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^python(\.exe)?$' -and $_.CommandLine -match "$escapedRoot.*app\.py.*--data-dir\s+data.*--port\s+8765"
    }
    foreach ($candidate in $candidates) {
        Stop-Process -Id $candidate.ProcessId -Force -ErrorAction SilentlyContinue
        $stopped = $true
    }
}
if (-not $stopped) { Write-Output 'Student Clothing Manager is not running.' } else { Write-Output 'Student Clothing Manager stopped.' }
