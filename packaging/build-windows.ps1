$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
python packaging/freeze.py
if ($LASTEXITCODE) { throw "Native Windows freeze failed: $LASTEXITCODE" }
$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
$compiler = if ($iscc) { $iscc.Source } else {
    Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
}
$version = (Get-Content VERSION -Raw).Trim()
& $compiler "/DProductVersion=$version" packaging/windows.iss
if ($LASTEXITCODE) { throw "Inno Setup failed: $LASTEXITCODE" }
Get-FileHash -Algorithm SHA256 releases/Farahat-Pattern-Digitizer-Setup-x64.exe
