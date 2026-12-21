$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$LogDir = Join-Path (Join-Path $Root 'work') 'logs'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$desktopExe = Join-Path (Join-Path $Root 'windows_app') '学生衣物管理.exe'
if (Test-Path $desktopExe) {
    $appRoot = Split-Path -Parent $desktopExe
    Start-Process -FilePath $desktopExe -WorkingDirectory $appRoot
    exit 0
}

$python = Get-Command python.exe -ErrorAction SilentlyContinue
$pythonArgs = @('desktop_app.py')
if (-not $python) {
    $python = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($python) { $pythonArgs = @('-3') + $pythonArgs }
}
if (-not $python) { throw 'Python 3.11 or newer was not found.' }

$outLog = Join-Path $LogDir 'student-clothing-manager.out.log'
$errLog = Join-Path $LogDir 'student-clothing-manager.err.log'
Start-Process -FilePath $python.Source -ArgumentList $pythonArgs -WorkingDirectory $Root -RedirectStandardOutput $outLog -RedirectStandardError $errLog
