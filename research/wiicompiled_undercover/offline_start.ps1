# Windows PowerShell 5.1. Installed owner-local launcher; no network operations.
param([switch]$PlayNow, [switch]$ImportOnly)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
$root = $PSScriptRoot
$disc = Join-Path $root 'disc'
$helper = Join-Path $root 'uc-disc-import.exe'
try {
    if (-not [IO.File]::Exists($helper)) { throw 'Offline disc importer is missing. Reinstall the package.' }
    if (-not (Test-Path -LiteralPath $disc)) {
        $choice = [Windows.Forms.MessageBox]::Show(
            'Import your own matching North American Wii Undercover game. Yes: disc image (ISO/RVZ/WBFS). No: extracted DATA folder. Cancel: exit.',
            'Undercover game data','YesNoCancel','Question')
        if ($choice -eq [Windows.Forms.DialogResult]::Cancel) { return }
        if ($choice -eq [Windows.Forms.DialogResult]::Yes) {
            $picker = New-Object Windows.Forms.OpenFileDialog
            $picker.Filter = 'Wii game images (*.iso;*.rvz;*.wbfs)|*.iso;*.rvz;*.wbfs'
            try {
                if ($picker.ShowDialog() -ne [Windows.Forms.DialogResult]::OK) { return }
                $source = $picker.FileName
            } finally { $picker.Dispose() }
        } else {
            $picker = New-Object Windows.Forms.FolderBrowserDialog
            $picker.Description = 'Select the original extracted DATA directory containing sys, files, ticket.bin and tmd.bin.'
            try {
                if ($picker.ShowDialog() -ne [Windows.Forms.DialogResult]::OK) { return }
                $source = $picker.SelectedPath
            } finally { $picker.Dispose() }
        }
        Write-Host 'Importing and checking original game files. Keep this window open.'
        & $helper $source $disc
        if ($LASTEXITCODE -ne 0) { throw 'Import failed. See the console output. No existing game data has been replaced.' }
        $PlayNow = $false
    } else {
        & $helper --validate-only $disc
        if ($LASTEXITCODE -ne 0) { throw 'Existing disc data failed validation. Back it up or rename it before importing again.' }
    }
    if ($ImportOnly) { return }
    $nand = Join-Path $root 'nand-integrated'
    if (-not (Test-Path -LiteralPath $nand)) { [void][IO.Directory]::CreateDirectory($nand) }
    $launcher = Join-Path $root 'port\research\wiicompiled_undercover\undercover_launcher.ps1'
    & $launcher -Root $root -RuntimeBin (Join-Path $root 'build-integrated') -PlayNow:$PlayNow
} catch {
    [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Undercover','OK','Error')
    exit 1
}
