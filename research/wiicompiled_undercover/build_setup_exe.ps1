# Windows PowerShell 5.1. Uses Windows' .NET Framework C# compiler, not MSYS2.
param([string]$Output = (Join-Path $PSScriptRoot 'dist\Undercover-PC-Setup.exe'))
$ErrorActionPreference = 'Stop'
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $csc -PathType Leaf)) { throw '64-bit .NET Framework compiler not found.' }
$Output = [IO.Path]::GetFullPath($Output)
[void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($Output))
$gui = Join-Path $PSScriptRoot 'undercover_setup_gui.ps1'
$source = Join-Path $PSScriptRoot 'UndercoverSetup.cs'
& $csc /nologo /target:winexe /platform:x64 /optimize+ /r:System.Windows.Forms.dll "/resource:$gui,UndercoverSetup.ps1" "/out:$Output" $source
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $Output -PathType Leaf)) { throw 'Setup EXE compilation failed.' }
Get-FileHash -LiteralPath $Output -Algorithm SHA256
Write-Host "Built $Output (unsigned release candidate)."
