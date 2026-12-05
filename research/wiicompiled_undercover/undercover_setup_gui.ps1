# Windows PowerShell 5.1 / WinForms. Alpha setup candidate.
# The same script runs the wizard or its isolated installation worker.
param([string]$WorkerRequest = '')
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$PortRevision = '7acd82524c86eb6c621022aab2cc721fb749e2fd'
$WiiKitRevision = 'a60fb598e1e1482be8e674187b088bc5a81cd4f4'
$MsysUrl = 'https://github.com/msys2/msys2-installer/releases/download/2026-11-20/msys2-x86_64-20261120.exe'
$MsysSha = '8b715fa9e2a667f5c21b34a02d75185eead325370b9a7e5851cf56ae09160370'
$Packages = 'git mingw-w64-clang-x86_64-python mingw-w64-clang-x86_64-python-pycryptodome mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-cmake mingw-w64-clang-x86_64-ninja mingw-w64-clang-x86_64-sdl3 mingw-w64-clang-x86_64-headers mingw-w64-clang-x86_64-llvm'
$Utf8 = New-Object Text.UTF8Encoding($false)
function Validate-Request($root,$image,$jobs) {
    $root = [IO.Path]::GetFullPath($root).TrimEnd('\')
    $image = [IO.Path]::GetFullPath($image)
    if ($root -notmatch '^[A-Za-z]:\\[A-Za-z0-9._\\-]+$' -or $root.Length -gt 90) {
        throw 'Choose a short local installation path with no spaces or non-ASCII characters, e.g. C:\UC-alpha-gui.'
    }
    if ($jobs -lt 1 -or $jobs -gt 16) { throw 'Choose 1 to 16 build jobs.' }
    if (-not [IO.File]::Exists($image) -or [IO.Path]::GetExtension($image) -notin @('.iso','.wbfs','.rvz')) {
        throw 'Select your own original Wii ISO, WBFS or RVZ image.'
    }
    if ($image.StartsWith($root + '\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Keep your original image outside the install folder.' }
    if ([IO.File]::Exists($root)) { throw 'Installation destination is a file.' }
    if ([IO.Directory]::Exists($root)) {
        if ((Get-Item -LiteralPath $root).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Choose a non-redirected installation directory.' }
        if ([IO.Directory]::GetFileSystemEntries($root).Length -ne 0) { throw 'Choose a new or empty installation directory. Existing installations are not overwritten.' }
    }
    return @{root=$root;image=$image;jobs=[int]$jobs}
}
function Stage($message) {
    [IO.File]::AppendAllText($statusFile,($message + [Environment]::NewLine),$Utf8)
}
function Run-Process($name,$file,$arguments,$allowFailure=$false) {
    Stage $name
    $logBase = Join-Path $logDir ('{0:D2}' -f $script:stageNumber)
    $script:stageNumber++
    $proc = Start-Process -FilePath $file -ArgumentList $arguments -WorkingDirectory $root -RedirectStandardOutput ($logBase+'.out.private.log') -RedirectStandardError ($logBase+'.err.private.log') -WindowStyle Hidden -PassThru -Wait
    if ($proc.ExitCode -ne 0 -and -not $allowFailure) { throw "$name failed (exit $($proc.ExitCode)). See setup-logs." }
    return $proc.ExitCode
}
function Run-Bash($name,$command,$allowFailure=$false) {
    # Commands are fixed strings, never constructed from the image filename.
    # User paths travel as environment variables instead of shell syntax.
    return (Run-Process $name $bash ('--login -c "' + $command.Replace('"','\"') + '"') $allowFailure)
}
if ($WorkerRequest) {
    $script:stageNumber=0
    $statusFile = $null
    try {
        $request = [IO.File]::ReadAllText($WorkerRequest) | ConvertFrom-Json
        $root = [IO.Path]::GetFullPath([string]$request.root)
        $image = [IO.Path]::GetFullPath([string]$request.image)
        $jobs = [int]$request.jobs
        # The GUI has reserved the root by creating only the request file.
        if ($root -notmatch '^[A-Za-z]:\\[A-Za-z0-9._\\-]+$' -or $root.Length -gt 90 -or
            $jobs -lt 1 -or $jobs -gt 16 -or -not [IO.File]::Exists($image) -or
            [IO.Path]::GetExtension($image) -notin @('.iso','.wbfs','.rvz') -or
            $image.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase) -or
            ((Get-Item -LiteralPath $root).Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Invalid worker request.' }
        if ([IO.Path]::GetFullPath($WorkerRequest) -ne (Join-Path $root 'setup-request.json') -or
            [IO.Directory]::GetFileSystemEntries($root).Length -ne 1) { throw 'Installation folder is not reserved exclusively for this setup.' }
        $logDir = Join-Path $root 'setup-logs'
        [void][IO.Directory]::CreateDirectory($logDir)
        $statusFile = Join-Path $logDir 'status.txt'
        $msys = Join-Path $root 'toolchain'
        $installer = Join-Path $root 'msys2-setup.exe'
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Stage 'Downloading pinned MSYS2 installer (about 85 MB)...'
        Invoke-WebRequest -UseBasicParsing -Uri $MsysUrl -OutFile $installer
        if ((Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash -ine $MsysSha) { throw 'MSYS2 installer checksum mismatch.' }
        [void](Run-Process 'Installing isolated MSYS2 toolchain...' $installer ('in --confirm-command --accept-messages --root "' + $msys.Replace('\','/') + '"'))
        $bash = Join-Path $msys 'usr\bin\bash.exe'
        if (-not [IO.File]::Exists($bash)) { throw 'MSYS2 installation did not produce bash.exe.' }
        # Limit the build environment to this installation; no global PATH edits.
        $env:MSYSTEM = 'CLANG64'
        $env:MSYS2_PATH_TYPE = 'strict'
        $env:CHERE_INVOKING = '1'
        $env:UC_SETUP_ROOT = $root.Replace('\','/')
        $env:UC_SETUP_IMAGE = $image
        $env:UC_SETUP_JOBS = [string]$jobs
        $env:MSYS2_ENV_CONV_EXCL = 'UC_SETUP_ROOT;UC_SETUP_IMAGE'
        # MSYS2 core upgrades may terminate the first shell; reopen it.
        [void](Run-Bash 'Updating MSYS2 core packages...' 'pacman --noconfirm -Syuu' $true)
        [void](Run-Bash 'Completing MSYS2 package update...' 'pacman --noconfirm -Syuu')
        [void](Run-Bash 'Downloading compiler and dependencies...' ('pacman -S --needed --noconfirm ' + $Packages))
        [void](Run-Bash 'Downloading pinned port source and bundled artwork...' ('git init port && git -C port remote add origin https://github.com/JakX2/nfs-undercover-ps2-to-pc.git && git -C port fetch --depth 1 origin ' + $PortRevision + ' && git -C port -c core.autocrlf=false checkout --detach FETCH_HEAD'))
        [void](Run-Bash 'Downloading pinned WiiKit disc extractor...' ('mkdir setup-extractor && git -c core.autocrlf=false clone --no-checkout https://github.com/vs-sr-dev/wiikit.git setup-extractor/wiikit && git -C setup-extractor/wiikit -c core.autocrlf=false checkout --detach ' + $WiiKitRevision))
        [void](Run-Bash 'Extracting and validating the original game...' 'PYTHONPATH="$UC_SETUP_ROOT/setup-extractor" PYTHONNOUSERSITE=1 MSYS2_ARG_CONV_EXCL="*" python port/research/wiicompiled_undercover/alpha_extract.py --image "$UC_SETUP_IMAGE" --out "$UC_SETUP_ROOT/disc"')
        [void](Run-Bash 'Recompiling game and audio, building native Windows executable (can take a while)...' 'MSYS2_ARG_CONV_EXCL="*" python port/research/wiicompiled_undercover/alpha_setup.py --root "$UC_SETUP_ROOT" --jobs "$UC_SETUP_JOBS"')
        $play = Join-Path $root 'Play Undercover.cmd'
        if (-not [IO.File]::Exists($play) -or -not [IO.File]::Exists((Join-Path $root 'alpha-install.txt'))) { throw 'Build did not create an installation receipt and launcher.' }
        if ($request.shortcut) {
            $desktop = [Environment]::GetFolderPath('DesktopDirectory')
            if ($desktop) {
                try {
                    $shortcutPath = Join-Path $desktop 'Undercover PC.lnk'
                    if ([IO.File]::Exists($shortcutPath)) { $shortcutPath = Join-Path $desktop 'Undercover PC Alpha.lnk' }
                    if ([IO.File]::Exists($shortcutPath)) { throw 'Existing shortcut' }
                    $shell = New-Object -ComObject WScript.Shell
                    $shortcut = $shell.CreateShortcut($shortcutPath)
                    $shortcut.TargetPath = $play
                    $shortcut.WorkingDirectory = $root
                    $shortcut.Save()
                } catch { Stage 'Desktop shortcut could not be created; use Play Undercover.cmd.' }
            }
        }
        Stage 'Installation complete. Native linkcheck passed; launch the game to test gameplay.'
        exit 0
    } catch {
        if ($statusFile) { Stage ('FAILED: ' + $_.Exception.Message) }
        Write-Error $_.Exception.Message
        exit 1
    }
}

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()
$form = New-Object Windows.Forms.Form
$form.Text = 'Need for Speed: Undercover PC - Alpha Setup'
$form.ClientSize = New-Object Drawing.Size(640,450)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
function Add-Label($text,$x,$y,$w,$h) {
    $label = New-Object Windows.Forms.Label
    $label.Text = $text
    $label.Location = New-Object Drawing.Point($x,$y)
    $label.Size = New-Object Drawing.Size($w,$h)
    $form.Controls.Add($label)
    return $label
}
$header = Add-Label 'UNDERCOVER PC' 20 18 600 34
$header.Font = New-Object Drawing.Font('Segoe UI',20,[Drawing.FontStyle]::Bold)
[void](Add-Label 'Alpha 0.1 - Native Wii recompilation | Windows x64' 22 58 596 24)
[void](Add-Label 'Original Wii game image (NTSC-U RX9E69, ISO, WBFS or RVZ)' 22 96 596 20)
$imageBox = New-Object Windows.Forms.TextBox
$imageBox.Location = New-Object Drawing.Point(22,120)
$imageBox.Size = New-Object Drawing.Size(492,24)
$form.Controls.Add($imageBox)
$imageBrowse = New-Object Windows.Forms.Button
$imageBrowse.Text = 'Browse...'
$imageBrowse.Location = New-Object Drawing.Point(522,118)
$imageBrowse.Size = New-Object Drawing.Size(94,28)
$imageBrowse.Add_Click({
    $dialog = New-Object Windows.Forms.OpenFileDialog
    $dialog.Filter = 'Wii game images (*.iso;*.wbfs;*.rvz)|*.iso;*.wbfs;*.rvz'
    if ($dialog.ShowDialog() -eq 'OK') { $imageBox.Text = $dialog.FileName }
    $dialog.Dispose()
})
$form.Controls.Add($imageBrowse)
[void](Add-Label 'Installation folder (new or empty, short ASCII path)' 22 164 596 20)
$rootBox = New-Object Windows.Forms.TextBox
$rootBox.Text = 'C:\UC-alpha-gui'
$rootBox.Location = New-Object Drawing.Point(22,188)
$rootBox.Size = New-Object Drawing.Size(492,24)
$form.Controls.Add($rootBox)
$rootBrowse = New-Object Windows.Forms.Button
$rootBrowse.Text = 'Browse...'
$rootBrowse.Location = New-Object Drawing.Point(522,186)
$rootBrowse.Size = New-Object Drawing.Size(94,28)
$rootBrowse.Add_Click({
    $dialog = New-Object Windows.Forms.FolderBrowserDialog
    if ($dialog.ShowDialog() -eq 'OK') { $rootBox.Text = $dialog.SelectedPath }
    $dialog.Dispose()
})
$form.Controls.Add($rootBrowse)
[void](Add-Label 'Parallel build jobs:' 22 230 145 24)
$jobsBox = New-Object Windows.Forms.NumericUpDown
$jobsBox.Minimum = 1
$jobsBox.Maximum = 16
$jobsBox.Value = 4
$jobsBox.Location = New-Object Drawing.Point(172,228)
$jobsBox.Size = New-Object Drawing.Size(65,24)
$form.Controls.Add($jobsBox)
$desktopBox = New-Object Windows.Forms.CheckBox
$desktopBox.Text = 'Create desktop shortcut'
$desktopBox.Checked = $true
$desktopBox.Location = New-Object Drawing.Point(300,228)
$desktopBox.Size = New-Object Drawing.Size(310,26)
$form.Controls.Add($desktopBox)
[void](Add-Label 'Downloads signed toolchain packages and pinned source; builds locally. No game files are downloaded. Close other MSYS2 sessions first. Existing installs are not replaced.' 22 266 594 50)
$status = Add-Label 'Ready to install.' 22 322 594 42
$bar = New-Object Windows.Forms.ProgressBar
$bar.Location = New-Object Drawing.Point(22,370)
$bar.Size = New-Object Drawing.Size(594,16)
$form.Controls.Add($bar)
$install = New-Object Windows.Forms.Button
$install.Text = 'Install'
$install.Location = New-Object Drawing.Point(392,400)
$install.Size = New-Object Drawing.Size(108,34)
$form.Controls.Add($install)
$finish = New-Object Windows.Forms.Button
$finish.Text = 'Close'
$finish.Location = New-Object Drawing.Point(508,400)
$finish.Size = New-Object Drawing.Size(108,34)
$form.Controls.Add($finish)
$script:setupScript = $PSCommandPath
$script:worker = $null
$script:installedRoot = $null
$script:completed = $false
$timer = New-Object Windows.Forms.Timer
$timer.Interval = 700
$timer.Add_Tick({
    if ($null -eq $script:worker) { return }
    $log = Join-Path $script:installedRoot 'setup-logs\status.txt'
    if ([IO.File]::Exists($log)) {
        try {
            $lines = [IO.File]::ReadAllLines($log)
            if ($lines.Length) { $status.Text = $lines[-1] }
        } catch { }
    }
    if ($script:worker.HasExited) {
        $timer.Stop()
        $bar.Style = 'Blocks'
        $finish.Enabled = $true
        if ($script:worker.ExitCode -eq 0) {
            $bar.Value = 100
            $script:completed = $true
            $finish.Text = 'Play game'
        } else {
            if ($status.Text -notlike 'FAILED:*') { $status.Text = 'Setup failed. Inspect the private setup-logs folder.' }
            [void][Windows.Forms.MessageBox]::Show("Installation stopped. Existing installations are untouched. Logs: $script:installedRoot\setup-logs",'Setup failed')
        }
    }
})
$install.Add_Click({
    try {
        if (-not [Environment]::Is64BitOperatingSystem -or -not [Environment]::Is64BitProcess) { throw '64-bit Windows PowerShell is required.' }
        $request = Validate-Request $rootBox.Text $imageBox.Text ([int]$jobsBox.Value)
        $request.shortcut = $desktopBox.Checked
        $script:installedRoot = $request.root
        [void][IO.Directory]::CreateDirectory($request.root)
        $req = Join-Path $request.root 'setup-request.json'
        $bytes = $Utf8.GetBytes(($request | ConvertTo-Json -Compress))
        $stream = [IO.File]::Open($req,[IO.FileMode]::CreateNew)
        try { $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
        $powershell = Join-Path $PSHOME 'powershell.exe'
        $script:worker = Start-Process -FilePath $powershell -ArgumentList ('-NoProfile -STA -ExecutionPolicy Bypass -File "' + $script:setupScript + '" -WorkerRequest "' + $req + '"') -WindowStyle Hidden -PassThru
        foreach ($control in @($imageBox,$imageBrowse,$rootBox,$rootBrowse,$jobsBox,$desktopBox,$install,$finish)) { $control.Enabled = $false }
        $status.Text = 'Preparing installation...'
        $bar.Style = 'Marquee'
        $timer.Start()
    } catch { [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Setup error') }
})
$finish.Add_Click({
    if ($script:completed) { Start-Process -FilePath (Join-Path $script:installedRoot 'Play Undercover.cmd') }
    $form.Close()
})
$form.Add_FormClosing({
    param($sender,$eventArgs)
    if ($null -ne $script:worker -and -not $script:worker.HasExited) {
        $eventArgs.Cancel = $true
        [void][Windows.Forms.MessageBox]::Show('Installation is running. Close is disabled to avoid leaving compiler child processes.','Setup')
    }
})
[void]$form.ShowDialog()
$timer.Dispose()
$form.Dispose()
