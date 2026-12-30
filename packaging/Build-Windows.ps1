# Run from any directory on Windows. Installs PyInstaller into the current project venv.
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
function Run-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program failed with exit code $LASTEXITCODE" }
}
$Python = Join-Path $Root '.venv\Scripts\python.exe'
if (!(Test-Path $Python)) {
    Run-Checked 'python' @('-m','venv','.venv')
    Run-Checked $Python @('-m','pip','install','-r','requirements.txt')
}
Run-Checked $Python @('-m','pip','install','pyinstaller')
Push-Location (Join-Path $Root 'frontend')
try {
    Run-Checked 'npm.cmd' @('ci')
    Run-Checked 'npm.cmd' @('run','build')
} finally { Pop-Location }

# Build a self-contained directory first; Inno Setup bundles it in one installer.
Run-Checked $Python @('-m','PyInstaller','--noconfirm','--clean','--onedir','--console',
    '--name','FixMateAI','--add-data','frontend/dist;frontend/dist',
    '--collect-submodules','uvicorn','--collect-all','sklearn',
    '--hidden-import','pandas','--hidden-import','joblib',
    'launch_fixmate.py')
if (!(Test-Path (Join-Path $Root 'dist\FixMateAI\FixMateAI.exe'))) {
    throw 'Application executable not found.'
}
$ISCC = (Get-Command ISCC.exe -ErrorAction SilentlyContinue).Source
if (!$ISCC) {
    $Candidates = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
        "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
    )
    $ISCC = $Candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
}
if (!$ISCC) {
    throw 'Inno Setup 6 is required. Install from https://jrsoftware.org/isinfo.php and rerun this script.'
}
Run-Checked $ISCC @((Join-Path $PSScriptRoot 'FixMateAI.iss'))
Write-Host "Installer: $Root\dist\installer\FixMate-AI-Setup.exe"
