# Windows PowerShell 5.1+; does not need WinForms or game files.
$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'pc_custom_bindings.ps1')
$arrow=Join-Path $PSScriptRoot 'undercover_pc_keys.txt'
$wasd=Join-Path $PSScriptRoot 'undercover_pc_keys_wasd.txt'
$template=[IO.File]::ReadAllLines($arrow)
$root=Join-Path ([IO.Path]::GetTempPath()) ('uc-custom-keys-'+[Guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($root)
try {
    $path=Join-Path $root 'custom.txt'
    foreach ($source in @($arrow,$wasd)) {
        $map=Read-UcBindings $source
        Save-UcCustomKeys $path $map $arrow
        $result=Read-UcBindings $path
        foreach ($key in $map.Keys) {
            if ($map[$key] -cne $result[$key]) { throw "Round-trip mismatch: $key" }
        }
        $output=[IO.File]::ReadAllLines($path)
        $headerIndex=[Array]::IndexOf($template,'[Classic Controller]')
        if (($output[0..($headerIndex-1)] -join "\x00") -cne ($template[0..($headerIndex-1)] -join "\x00")) { throw 'Remote profile modified' }
    }
    $map=Read-UcBindings $arrow
    $map['Y']='Left Shift, Z'
    Save-UcCustomKeys $path $map $arrow
    if ((Read-UcBindings $path)['Y'] -cne 'Left Shift, Z') { throw 'Alternate key save failed' }
    $before=[IO.File]::ReadAllText($path)
    foreach ($invalid in @('Up','F10','Escape','INVALID','Space,','Space, Space')) {
        $map['Y']=$invalid
        $rejected=$false
        try { Save-UcCustomKeys $path $map $arrow } catch { $rejected=$true }
        if (-not $rejected -or [IO.File]::ReadAllText($path) -cne $before) { throw "Invalid key was accepted or prior profile overwritten: $invalid" }
    }
    $map=Read-UcBindings $arrow
    $map['A']=''
    $rejected=$false
    try { Save-UcCustomKeys $path $map $arrow } catch { $rejected=$true }
    if (-not $rejected) { throw 'Unbound accept should be rejected' }
    Write-Host 'UC_CUSTOM_BINDINGS_TEST passed presets, alias round trip, Remote preservation and invalid input rejection'
} finally { Remove-Item -LiteralPath $root -Recurse -Force }
