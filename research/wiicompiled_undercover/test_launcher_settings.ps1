# Windows PowerShell 5.1+; exercises the actual launcher Save-Config without WinForms.
$ErrorActionPreference = 'Stop'
$tokens = $null
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'undercover_launcher.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw ($errors | Out-String) }
$fn = $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq 'Save-Config'}, $true)
if ($fn.Count -ne 1) { throw 'Save-Config not uniquely found' }
. ([scriptblock]::Create($fn[0].Extent.Text))
foreach ($name in @('Get-EfbScaleLabel','Get-EfbScaleToken','Get-ControlDeviceLabel','Get-ControlDeviceToken','Get-GraphicsPreset','Get-CurrentGraphicsPreset','Set-GraphicsPreset','Set-LauncherEfbCompact')) {
    $def = $ast.FindAll({param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name}, $true)
    if ($def.Count -ne 1) { throw "Missing or duplicate preset function: $name" }
    . ([scriptblock]::Create($def[0].Extent.Text))
}

$root = Join-Path ([IO.Path]::GetTempPath()) ('uc-launcher-test-' + [Guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($root)
try {
    $config = Join-Path $root 'undercover_pc.ini'
    $selections = @{
        window='1600x900'; fullscreen='off'; scale=(Get-EfbScaleLabel '3'); vsync='on'; aspect='16:9'; anisotropy='16'; antialiasing='fxaa'; texture_filtering='trilinear'; brightness='120'; control_device='Keyboard';
        frames_ahead='2'; motion_blur='on'; speedbreaker_tint='off'; hud_position='edge';
        keyboard_preset='arrows'; vehicle_detail='High Quality';
        porsche_livery='Original Wii (red/blue)'; scenery_distance='2'; traffic_spawn_distance='1.5'; efb_compact='off'
    }
    $launcherVignettePattern = '^\s*#\s*launcher_vignette\s*=\s*(.*?)\s*$'
    $launcherEfbCompactPattern = '^\s*#\s*launcher_efb_compact\s*=\s*(.*?)\s*$'
    $selections['vignette'] = 'off'
    $controls = @{}
    foreach ($key in $selections.Keys) {
        $controls[$key] = [pscustomobject]@{SelectedItem=$selections[$key]}
    }
    function Assert-Saved($scenery,$traffic,$af,$aa,$tf,$compact='off') {
        $saved = [IO.File]::ReadAllLines($config)
        foreach ($expected in @("scenery_distance = $scenery","traffic_spawn_distance = $traffic","anisotropy = $af","antialiasing = $aa","texture_filtering = $tf","# launcher_efb_compact = $compact",'# keep comment','input = auto','gamepad = classic','control_device = keyboard','brightness = 120')) {
            if (@($saved | Where-Object { $_ -ceq $expected }).Count -ne 1) { throw "Missing or duplicate: $expected" }
        }
        foreach ($key in @('scenery_distance','traffic_spawn_distance','anisotropy','antialiasing','texture_filtering','brightness','gamepad','control_device')) {
            if (@($saved | Where-Object { $_ -match "^\s*$key\s*=" }).Count -ne 1) { throw "Duplicate $key" }
        }
        if (@($saved | Where-Object { $_ -match '^\s*efb_compact\s*=' }).Count -ne 0) { throw 'Launcher-only EFB compact setting leaked into native INI keys' }
        if (@($saved | Where-Object { $_ -match '^\s*#\s*launcher_efb_compact\s*=' }).Count -ne 1) { throw 'Missing or duplicate EFB compact launcher preference' }
    }
    # Reproduce the reported failure: pre-distance INI.
    $script:lines = @('# keep comment','input = auto','gamepad = classic','scale = 2')
    [IO.File]::WriteAllLines($config,$script:lines)
    Save-Config
    Assert-Saved '2' '1.5' '16' 'fxaa' 'trilinear'
    $script:lines = [IO.File]::ReadAllLines($config)
    $controls['antialiasing'].SelectedItem = 'smaa'
    Save-Config
    Assert-Saved '2' '1.5' '16' 'smaa' 'trilinear'
    # Reopen saved configuration, change choices and save again.
    $script:lines = [IO.File]::ReadAllLines($config)
    $controls['scenery_distance'].SelectedItem = '1.5'
    $controls['traffic_spawn_distance'].SelectedItem = '2'
    $controls['anisotropy'].SelectedItem = 'original'
    $controls['antialiasing'].SelectedItem = 'off'
    $controls['texture_filtering'].SelectedItem = 'original'
    Save-Config
    Assert-Saved '1.5' '2' 'original' 'off' 'original'
    # Verify both compact-EFB choices persist as launcher comments, not native keys.
    $controls['efb_compact'].SelectedItem = 'on'
    Save-Config
    Assert-Saved '1.5' '2' 'original' 'off' 'original' 'on'
    $controls['efb_compact'].SelectedItem = 'off'
    Save-Config
    Assert-Saved '1.5' '2' 'original' 'off' 'original' 'off'
    # The same operation must be idempotent.
    Save-Config
    Assert-Saved '1.5' '2' 'original' 'off' 'original'
    # Exercise the actual preset functions without requiring WinForms.
    $choices = @{
        scale=@(@('auto','1','2','3','4') | ForEach-Object { Get-EfbScaleLabel $_ }); anisotropy=@('original','2','4','8','16');
        texture_filtering=@('original','trilinear'); antialiasing=@('off','fxaa','smaa');
        vehicle_detail=@('Default','High Quality'); scenery_distance=@('1','1.5','2');
        traffic_spawn_distance=@('1','1.25','1.5','2'); motion_blur=@('on','off')
    }
    foreach ($key in $choices.Keys) {
        $items = New-Object System.Collections.ArrayList
        foreach ($value in $choices[$key]) { [void]$items.Add($value) }
        $controls[$key] | Add-Member NoteProperty Items $items
    }
    if ((Get-CurrentGraphicsPreset $controls) -cne 'Custom') { throw 'Existing custom settings misidentified' }
    foreach ($name in @('Original','Performance','Recommended','High Quality')) {
        Set-GraphicsPreset $controls $name
        if ((Get-CurrentGraphicsPreset $controls) -cne $name) { throw "Preset round trip failed: $name" }
        if ($controls.window.SelectedItem -cne '1600x900' -or
            $controls.keyboard_preset.SelectedItem -cne 'arrows' -or
            $controls.hud_position.SelectedItem -cne 'edge' -or
            $controls.vsync.SelectedItem -cne 'on' -or
            $controls.porsche_livery.SelectedItem -cne 'Original Wii (red/blue)') { throw 'Preset changed unrelated settings' }
    }
    Save-Config
    Assert-Saved '2' '2' '16' 'smaa' 'trilinear'
    $controls['antialiasing'].SelectedItem = 'fxaa'
    if ((Get-CurrentGraphicsPreset $controls) -cne 'Custom') { throw 'Manual AA selection not detected as custom' }
    Set-GraphicsPreset $controls 'Recommended'
    if ($controls.vehicle_detail.SelectedItem -cne 'Default' -or $controls.antialiasing.SelectedItem -cne 'smaa' -or $controls.scale.SelectedItem -cne (Get-EfbScaleLabel '3')) { throw 'Incorrect recommended graphics' }
    Save-Config
    Assert-Saved '2' '2' '16' 'smaa' 'trilinear'
    if (-not ([IO.File]::ReadAllLines($config) -ccontains '# launcher_vignette = off')) { throw 'Vignette not saved as comment' }
    $template = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'undercover_pc.ini')
    foreach ($expected in @('scale = 3','anisotropy = 16','texture_filtering = trilinear','antialiasing = smaa','vehicle_detail = default','scenery_distance = 2','traffic_spawn_distance = 2','motion_blur = on','vsync = on','frames_ahead = 1','skip_wii_warnings = on','# launcher_vignette = off','# launcher_efb_compact = off')) {
        if (@($template | Where-Object { $_ -ceq $expected }).Count -ne 1) { throw "Recommended template mismatch: $expected" }
    }
    $controls['control_device'].SelectedItem = 'Wii Classic Controller'
    Save-Config
    if (-not ([IO.File]::ReadAllLines($config) -ccontains 'control_device = wii_classic')) { throw 'Wii Classic selection not saved' }
    foreach ($token in @('xbox','ps4')) {
        $controls['control_device'].SelectedItem = Get-ControlDeviceLabel $token
        Save-Config
        if (-not ([IO.File]::ReadAllLines($config) -ccontains "control_device = $token")) { throw "Controller selection not saved: $token" }
    }
    foreach ($token in @('auto','1','2','3','4')) {
        $controls['scale'].SelectedItem = Get-EfbScaleLabel $token
        if ((Get-EfbScaleToken $controls['scale'].SelectedItem) -cne $token) { throw "Scale label roundtrip failed: $token" }
        Save-Config
        if (-not ([IO.File]::ReadAllLines($config) -ccontains "scale = $token")) { throw "Scale token not saved: $token" }
    }
    $controls['control_device'].SelectedItem = 'Keyboard'
    $testPsi = New-Object Diagnostics.ProcessStartInfo
    foreach ($mode in @('on','off')) {
        $controls['efb_compact'].SelectedItem = $mode
        $testPsi.EnvironmentVariables['UC_EFB_COMPACT'] = $(if ($mode -ceq 'on') { '0' } else { '1' })
        Set-LauncherEfbCompact $testPsi
        $expectedCompact = if ($mode -ceq 'on') { '1' } else { '0' }
        if ($testPsi.EnvironmentVariables['UC_EFB_COMPACT'] -cne $expectedCompact) { throw "EFB compact environment mapping failed: $mode" }
    }
    $controls['efb_compact'].SelectedItem = 'off'
    $controls['anisotropy'].SelectedItem = '8'
    if ((Get-CurrentGraphicsPreset $controls) -cne 'Custom') { throw 'Manual edit not detected' }
    Set-GraphicsPreset $controls 'Custom'
    if ($controls['anisotropy'].SelectedItem -cne '8') { throw 'Custom modified settings' }
    [void]$controls['anisotropy'].Items.Remove('16')
    $rejected=$false
    try { Set-GraphicsPreset $controls 'High Quality' } catch { $rejected=$true }
    if (-not $rejected -or $controls['anisotropy'].SelectedItem -cne '8') { throw 'Invalid preset selection not rejected' }
    Write-Host 'UC_LAUNCHER_SETTINGS_TEST passed migration, persistence and preset checks'
} finally {
    Remove-Item -LiteralPath $root -Recurse -Force
}
