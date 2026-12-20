param([string]$BaselineInstaller, [string]$BaselineVersion = '1.3.2')
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$version = (Get-Content VERSION -Raw).Trim()
$setup = (Resolve-Path 'releases/Farahat-Pattern-Digitizer-Setup-x64.exe').Path
$testRoot = Join-Path ([IO.Path]::GetTempPath()) ("Farahat-smoke-" + [guid]::NewGuid())
$target = Join-Path $testRoot 'installed'
$log = Join-Path $testRoot 'setup.log'
New-Item -ItemType Directory -Path $testRoot | Out-Null
$env:LOCALAPPDATA = Join-Path $testRoot 'AppData'
New-Item -ItemType Directory -Path $env:LOCALAPPDATA | Out-Null
$process = $null
try {
    $install = Start-Process -FilePath $setup -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=`"$target`" /LOG=`"$log`"" -PassThru -Wait
    if ($install.ExitCode) { throw "Installation failed with exit code $($install.ExitCode)" }
    $exe = Join-Path $target 'FarahatPatternDigitizer.exe'
    if (!(Test-Path $exe)) { throw 'Installed application executable missing' }
    if (!(Get-ChildItem $target -Recurse -Filter python312.dll)) { throw 'Bundled Python DLL missing' }
    $process = Start-Process -FilePath $exe -ArgumentList '--serve-only' -WorkingDirectory $testRoot -PassThru
    $url = 'http://127.0.0.1:8731'
    $ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        if ($process.HasExited) { throw "Installed app exited early with $($process.ExitCode)" }
        try {
            $info = Invoke-RestMethod "$url/desktop-info" -TimeoutSec 2
            if ($info.version -eq $version) { $ready = $true; break }
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (!$ready) { throw 'Installed loopback application failed to start' }
    $sample = Join-Path $testRoot 'sample.png'
    Invoke-WebRequest "$url/sample" -OutFile $sample -TimeoutSec 10
    $digest = (Get-FileHash $sample -Algorithm SHA256).Hash.ToLowerInvariant()
    $headers = @{ 'X-Farahat' = '1'; 'X-Digest' = $digest }
    $job = (Invoke-RestMethod "$url/upload" -Method Post -InFile $sample -ContentType 'image/png' -Headers $headers -TimeoutSec 20).job
    for ($i = 0; $i -lt 90; $i++) {
        $status = (Invoke-RestMethod "$url/jobs" -TimeoutSec 5).$job
        if ($status.state -in 'done', 'error') { break }
        Start-Sleep -Milliseconds 500
    }
    if ($status.state -ne 'done' -or $status.ids.Count -ne 5) {
        throw "Synthetic processing failed: $($status | ConvertTo-Json -Compress)"
    }
    $board = Invoke-RestMethod "$url/board/json" -TimeoutSec 10
    if ($board.width -ne 1500 -or $board.height -ne 1500) { throw 'Unexpected packaged calibration board' }
    $data = Join-Path $env:LOCALAPPDATA 'Farahat Pattern Digitizer\library\library.db'
    if (!(Test-Path $data)) { throw 'Library was not created under the per-user data path' }
    Stop-Process -Id $process.Id
    $process.WaitForExit()
    $uninstaller = Join-Path $target 'unins000.exe'
    $uninstall = Start-Process -FilePath $uninstaller -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -PassThru -Wait
    if ($uninstall.ExitCode -or (Test-Path $exe) -or !(Test-Path $data)) {
        throw 'Uninstallation failed or the per-user database was not preserved'
    }
    Write-Output 'PASS Windows x64 installation, bundled runtime, loopback startup, sample processing, 1500 mm board, uninstallation and library retention'
    if ($BaselineInstaller) {
        # Reuse the isolated application directory, but build a fresh baseline library.
        $env:LOCALAPPDATA = Join-Path $testRoot 'UpgradeAppData'
        New-Item -ItemType Directory -Path $env:LOCALAPPDATA | Out-Null
        $arg = "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /DIR=`"$target`""
        $baseline = Start-Process -FilePath (Resolve-Path $BaselineInstaller).Path -ArgumentList $arg -PassThru -Wait
        if ($baseline.ExitCode) { throw "Baseline $BaselineVersion install failed" }
        function Wait-Version($expected) {
            for ($i = 0; $i -lt 40; $i++) {
                try {
                    if ((Invoke-RestMethod "$url/desktop-info" -TimeoutSec 2).version -eq $expected) { return }
                } catch {}
                Start-Sleep -Milliseconds 400
            }
            throw "Version $expected did not start"
        }
        $process = Start-Process -FilePath $exe -ArgumentList '--serve-only' -WorkingDirectory $testRoot -PassThru
        Wait-Version $BaselineVersion
        $job = (Invoke-RestMethod "$url/upload" -Method Post -InFile $sample -ContentType 'image/png' -Headers $headers -TimeoutSec 20).job
        for ($i = 0; $i -lt 90; $i++) {
            $old = (Invoke-RestMethod "$url/jobs" -TimeoutSec 5).$job
            if ($old.state -in 'done', 'error') { break }
            Start-Sleep -Milliseconds 500
        }
        if ($old.state -ne 'done' -or $old.ids.Count -ne 5) { throw 'Baseline sample did not produce five patterns' }
        $oldId = $old.ids[0]
        $apiHeaders = @{'X-Farahat'='1'}
        $settings = Invoke-RestMethod "$url/api/settings" -Method Post -Headers $apiHeaders -ContentType 'application/json' -Body '{}'
        $settings.threshold = 153
        $null = Invoke-RestMethod "$url/api/settings" -Method Post -Headers $apiHeaders -ContentType 'application/json' -Body ($settings | ConvertTo-Json -Depth 50)
        $original = Invoke-RestMethod "$url/api/get" -Method Post -Headers $apiHeaders -ContentType 'application/json' -Body (@{id=$oldId} | ConvertTo-Json)

        Stop-Process -Id $process.Id
        $process.WaitForExit()
        $oldDb = Join-Path $env:LOCALAPPDATA 'Farahat Pattern Digitizer\library\library.db'
        $before = (Get-FileHash $oldDb -Algorithm SHA256).Hash
        $photo = Join-Path (Split-Path $oldDb) $original.source
        $photoHash = (Get-FileHash $photo -Algorithm SHA256).Hash
        $upgrade = Start-Process -FilePath $setup -ArgumentList $arg -PassThru -Wait
        if ($upgrade.ExitCode -or (Get-FileHash $oldDb -Algorithm SHA256).Hash -ne $before) {
            throw 'Upgrade failed or changed the existing database'
        }
        $process = Start-Process -FilePath $exe -ArgumentList '--serve-only' -WorkingDirectory $testRoot -PassThru
        Wait-Version $version
        $item = Invoke-RestMethod "$url/api/get" -Method Post -Headers @{'X-Farahat'='1'} -ContentType 'application/json' -Body (@{id=$oldId} | ConvertTo-Json)
        if ($item.id -ne $oldId -or $item.version -ne 1 -or !$item.source) { throw 'Existing source pattern did not reopen after upgrade' }
        $savedSettings = Invoke-RestMethod "$url/api/settings" -Method Post -Headers $apiHeaders -ContentType 'application/json' -Body '{}'
        if ($savedSettings.threshold -ne 153 -or (Get-FileHash $photo -Algorithm SHA256).Hash -ne $photoHash) {
            throw 'Upgrade did not preserve settings or original photo'
        }
        Write-Output "PASS Windows x64 V$BaselineVersion upgrade preserved the populated database, original photo and settings and reopened the pattern"
        Stop-Process -Id $process.Id
        $process.WaitForExit()
        $uninstall = Start-Process -FilePath $uninstaller -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -PassThru -Wait
        if ($uninstall.ExitCode -or (Test-Path $exe) -or !(Test-Path $oldDb)) { throw 'Upgrade uninstall did not preserve the old library' }
    }
} finally {
    if ($process -and !$process.HasExited) { Stop-Process -Id $process.Id }
    if (Test-Path $log) { Get-Content $log }
    $startup = Join-Path $env:LOCALAPPDATA 'Farahat Pattern Digitizer\startup.log'
    if (Test-Path $startup) { Get-Content $startup }
}
