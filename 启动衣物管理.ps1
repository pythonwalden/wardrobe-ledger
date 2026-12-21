$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Work = Join-Path $Root 'work'
$LogDir = Join-Path $Work 'logs'
$PidFile = Join-Path $Work 'student-clothing-manager.pid'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

function Get-ManagedProcess([int]$ProcessId) {
    if (-not $ProcessId) { return $null }
    $process = Get-CimInstance Win32_Process -Filter "ProcessId=$ProcessId" -ErrorAction SilentlyContinue
    if ($process -and $process.CommandLine -like "*app.py*--data-dir*data*--port*8765*") { return $process }
    return $null
}

if (Test-Path $PidFile) {
    $existingId = [int](Get-Content $PidFile -Raw).Trim()
    if (Get-ManagedProcess $existingId) {
        Start-Process 'http://127.0.0.1:8765'
        exit 0
    }
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
}

$python = Get-Command python.exe -ErrorAction SilentlyContinue
$pythonArgs = @('app.py', '--data-dir', 'data', '--host', '127.0.0.1', '--port', '8765')
if (-not $python) {
    $python = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($python) { $pythonArgs = @('-3') + $pythonArgs }
}
if (-not $python) { throw 'Python 3.11 or newer was not found.' }

$outLog = Join-Path $LogDir 'student-clothing-manager.out.log'
$errLog = Join-Path $LogDir 'student-clothing-manager.err.log'
$process = Start-Process -FilePath $python.Source -ArgumentList $pythonArgs -WorkingDirectory $Root -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru
Set-Content -Path $PidFile -Value $process.Id -Encoding ascii

for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 500
    $listening = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
    if ($listening) {
        Start-Process 'http://127.0.0.1:8765'
        exit 0
    }
    if ($process.HasExited) { throw "Service failed to start. See $errLog" }
}
throw "Service startup timed out. See $errLog"
