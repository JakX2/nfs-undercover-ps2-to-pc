# Windows PowerShell 5.1 / WinForms. Owner-local development launcher.
param([string]$Root = 'C:\UC-private', [string]$RuntimeBin = '',
    [ValidateSet('default','no-bulk','no-parser','no-records','reference')][string]$GxProfile = 'default',
    [switch]$LodResearch, [string]$HeroProbe = '', [switch]$DistanceResearch, [switch]$PerformanceLog)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$Root = [IO.Path]::GetFullPath($Root)
$config = Join-Path $Root 'undercover_pc.ini'
$buildDir = Join-Path $Root 'build-integrated'
$exeName = 'wiiboot.exe'
$exeMarker = Join-Path $buildDir 'uc_pc_executable.txt'
if ([IO.File]::Exists($exeMarker)) {
    $exeName = [IO.File]::ReadAllText($exeMarker).Trim()
    if ($exeName -cnotin @('wiiboot.exe','nfs.exe')) { throw 'Unexpected executable name in build marker' }
}
$exe = Join-Path $buildDir $exeName
$disc = Join-Path $Root 'disc'
$nand = Join-Path $Root 'nand-integrated'
$symbols = Join-Path $Root 'build-work\generated\symbols.tsv'
$arrowKeys = Join-Path $PSScriptRoot 'undercover_pc_keys.txt'
$wasdKeys = Join-Path $PSScriptRoot 'undercover_pc_keys_wasd.txt'
if (-not (Test-Path -LiteralPath $Root -PathType Container)) { throw "Missing root: $Root" }
$lines = if ([IO.File]::Exists($config)) { [IO.File]::ReadAllLines($config) } else { @('scale = 2','window = 1600x900','fullscreen = off','aspect = console','frames_ahead = 2','input = auto','vsync = off','gamepad = classic','wii_home_menu = off','skip_wii_warnings = on') }
$values = @{}
foreach ($line in $lines) {
    if ($line -match '^\s*([^#;=\s]+)\s*=\s*(.*?)\s*$') {
        if ($values.ContainsKey($Matches[1])) { throw "Duplicate INI setting: $($Matches[1])" }
        $values[$Matches[1]] = $Matches[2]
    }
}
$form = New-Object Windows.Forms.Form
$form.Text = 'Need for Speed Undercover - PC launcher'
$iconPath = Join-Path $Root 'nfsuc.ico'
if ([IO.File]::Exists($iconPath)) {
    try { $form.Icon = New-Object Drawing.Icon($iconPath) } catch { Write-Warning 'Launcher icon could not be loaded.' }
}
$clientHeight = [Math]::Min(804, [Math]::Max(300, [Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Height - 80))
$form.ClientSize = New-Object Drawing.Size(520,$clientHeight)
$form.AutoScroll = $true
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.StartPosition = 'CenterScreen'
$controls = @{}
# Display labels are separate from persisted runtime tokens.
function Get-EfbScaleLabel([string]$token) {
    switch -CaseSensitive ($token) {
        'auto' { 'Auto (based on output)' }
        '1' { '1x - 480p (640x528 EFB)' }
        '2' { '2x - 960p (1280x1056 EFB)' }
        '3' { '3x - 1440p (1920x1584 EFB)' }
        '4' { '4x - 1920p (2560x2112 EFB)' }
        default { throw 'Invalid internal EFB scale' }
    }
}
function Get-EfbScaleToken([string]$label) {
    foreach ($token in @('auto','1','2','3','4')) {
        if ($label -ceq (Get-EfbScaleLabel $token)) { return $token }
    }
    throw 'Invalid internal EFB scale selection'
}
function Get-ControlDeviceLabel([string]$token) {
    switch -CaseSensitive ($token) {
        'keyboard' { 'Keyboard' }
        'wii_classic' { 'Wii Classic Controller' }
        'xbox' { 'Xbox Controller (PC mapping)' }
        'ps4' { 'PS4 Controller (PC mapping)' }
        default { throw 'Invalid control device setting' }
    }
}
function Get-ControlDeviceToken([string]$label) {
    foreach ($token in @('keyboard','wii_classic','xbox','ps4')) {
        if ($label -ceq (Get-ControlDeviceLabel $token)) { return $token }
    }
    throw 'Invalid control scheme'
}
# Presets are explicit shortcuts; the individual settings remain the source of truth.
function Get-GraphicsPreset([string]$name) {
    switch -CaseSensitive ($name) {
        'Original' { return @{scale=(Get-EfbScaleLabel '1');anisotropy='original';texture_filtering='original';antialiasing='off';vehicle_detail='Default';scenery_distance='1';traffic_spawn_distance='1';motion_blur='on'} }
        'Performance' { return @{scale=(Get-EfbScaleLabel '2');anisotropy='4';texture_filtering='trilinear';antialiasing='off';vehicle_detail='Default';scenery_distance='1';traffic_spawn_distance='1';motion_blur='on'} }
        'High Quality' { return @{scale=(Get-EfbScaleLabel '3');anisotropy='16';texture_filtering='trilinear';antialiasing='fxaa';vehicle_detail='High Quality';scenery_distance='2';traffic_spawn_distance='2';motion_blur='on'} }
        'Custom' { return @{} }
        default { throw 'Unknown graphics preset' }
    }
}
function Get-CurrentGraphicsPreset($settings) {
    foreach ($name in @('Original','Performance','High Quality')) {
        $preset = Get-GraphicsPreset $name
        $matchesPreset = $true
        foreach ($key in $preset.Keys) {
            if ([string]$settings[$key].SelectedItem -cne $preset[$key]) { $matchesPreset = $false; break }
        }
        if ($matchesPreset) { return $name }
    }
    return 'Custom'
}
function Set-GraphicsPreset($settings,[string]$name) {
    $preset = Get-GraphicsPreset $name
    # Validate the full selection before mutating controls.
    foreach ($key in $preset.Keys) {
        if (-not $settings.ContainsKey($key) -or -not $settings[$key].Items.Contains($preset[$key])) {
            throw "Preset option unavailable: $key"
        }
    }
    foreach ($key in $preset.Keys) { $settings[$key].SelectedItem = $preset[$key] }
}
function Add-Choice($key,$label,$choices,$fallback,$y) {
    $y += 37 # reserve the first row for the graphics preset shortcut
    $l = New-Object Windows.Forms.Label
    $l.Text = $label
    $l.Location = New-Object Drawing.Point(18,($y+4))
    $l.Size = New-Object Drawing.Size(230,24)
    $form.Controls.Add($l)
    $c = New-Object Windows.Forms.ComboBox
    $c.Location = New-Object Drawing.Point(250,$y)
    $c.Size = New-Object Drawing.Size(246,24)
    $c.DropDownStyle = 'DropDownList'
    foreach ($v in $choices) { [void]$c.Items.Add($v) }
    $current = if ($values.ContainsKey($key)) { [string]$values[$key] } else { $fallback }
    if ($key -ceq 'keyboard_preset' -and $current -ceq 'custom') { $current = 'arrows' }
    if ($key -ceq 'scale') { $current = Get-EfbScaleLabel $current }
    if ($key -ceq 'control_device') { $current = Get-ControlDeviceLabel $current }
    if ($key -ceq 'vehicle_detail') {
        $current = switch -CaseSensitive ($current) {
            'default' { 'Default' }
            'high' { 'High Quality' }
            default { throw 'Invalid vehicle_detail setting: expected default or high.' }
        }
    }
    if ($key -ceq 'porsche_livery') {
        $current = switch -CaseSensitive ($current) {
            'wii' { 'Original Wii (red/blue)' }
            'ps2' { 'Original PS2 (red/black)' }
            default { throw 'Invalid porsche_livery setting: expected wii or ps2.' }
        }
    }
    # Migrate saved values from the previous experimental 3x ceiling.
    if ($key -cin @('scenery_distance','traffic_spawn_distance') -and $current -cin @('2.5','3')) {
        $current = '2'
    }
    if (-not $c.Items.Contains($current)) { [void]$c.Items.Add($current) }
    $c.SelectedItem = $current
    $form.Controls.Add($c)
    $controls[$key] = $c
}
Add-Choice 'window' 'Output / window resolution' @('854x480','1280x720','1600x900','1920x1080','2560x1440','3840x2160') '1600x900' 18
Add-Choice 'fullscreen' 'Fullscreen' @('off','on') 'off' 55
Add-Choice 'scale' 'Internal render resolution' @(@('auto','1','2','3','4') | ForEach-Object { Get-EfbScaleLabel $_ }) '2' 92
Add-Choice 'vsync' 'VSync' @('off','on','adaptive') 'off' 129
Add-Choice 'aspect' 'Console aspect setting (not a fix)' @('console','4:3','16:9') 'console' 166
Add-Choice 'frames_ahead' 'Frames queued' @('1','2','3','4') '2' 203
Add-Choice 'motion_blur' 'Motion blur' @('on','off') 'on' 240
Add-Choice 'speedbreaker_tint' 'Speedbreaker tint (experimental)' @('on','off') 'on' 277
Add-Choice 'hud_position' 'HUD position (16:9 only)' @('original','wide','edge') 'original' 314
Add-Choice 'keyboard_preset' 'Keyboard controls (restart)' @('arrows','wasd') 'arrows' 351
Add-Choice 'vehicle_detail' 'Vehicle detail (restart required)' @('Default','High Quality') 'default' 388
Add-Choice 'porsche_livery' 'Porsche 911 GT2 livery (restart)' @('Original Wii (red/blue)','Original PS2 (red/black)') 'wii' 425
Add-Choice 'scenery_distance' 'Scenery distance (restart)' @('1','1.5','2') '1' 462
Add-Choice 'traffic_spawn_distance' 'Traffic spawn distance (restart)' @('1','1.25','1.5','2') '1' 499
Add-Choice 'anisotropy' 'Anisotropic filtering (restart)' @('original','2','4','8','16') 'original' 536
Add-Choice 'antialiasing' 'Anti-aliasing (restart)' @('off','fxaa','smaa') 'off' 573
Add-Choice 'texture_filtering' 'Texture filtering (restart)' @('original','trilinear') 'original' 610
Add-Choice 'brightness' 'Brightness % (restart)' @('70','80','90','100','110','120','130','140','150') '100' 647
Add-Choice 'control_device' 'Control scheme (restart)' @(@('keyboard','xbox','ps4','wii_classic') | ForEach-Object { Get-ControlDeviceLabel $_ }) 'keyboard' 684
$controls['keyboard_preset'].Enabled = ([string]$controls['control_device'].SelectedItem -ceq 'Keyboard')
$controls['control_device'].Add_SelectedIndexChanged({
    $controls['keyboard_preset'].Enabled = ([string]$controls['control_device'].SelectedItem -ceq 'Keyboard')
})
$presetLabel = New-Object Windows.Forms.Label
$presetLabel.Text = 'Graphics preset'
$presetLabel.Location = New-Object Drawing.Point(18,22)
$presetLabel.Size = New-Object Drawing.Size(230,24)
$form.Controls.Add($presetLabel)
$graphicsPreset = New-Object Windows.Forms.ComboBox
$graphicsPreset.Location = New-Object Drawing.Point(250,18)
$graphicsPreset.Size = New-Object Drawing.Size(246,24)
$graphicsPreset.DropDownStyle = 'DropDownList'
foreach ($name in @('Original','Performance','High Quality','Custom')) { [void]$graphicsPreset.Items.Add($name) }
$graphicsPreset.SelectedItem = Get-CurrentGraphicsPreset $controls
$graphicsPreset.Add_SelectionChangeCommitted({
    try { Set-GraphicsPreset $controls ([string]$graphicsPreset.SelectedItem) }
    catch {
        [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Graphics preset')
        $graphicsPreset.SelectedItem = Get-CurrentGraphicsPreset $controls
    }
})
foreach ($key in (Get-GraphicsPreset 'High Quality').Keys) {
    $controls[$key].Add_SelectionChangeCommitted({ $graphicsPreset.SelectedItem = Get-CurrentGraphicsPreset $controls })
}
$form.Controls.Add($graphicsPreset)
$note = New-Object Windows.Forms.Label
$note.Text = "F1: graphics settings. F10: exit game. F11: fullscreen. Output size differs from internal rendering. Gamepad profiles currently use Classic prompts. Internal rendering, controls and other marked settings require restart."
$note.Location = New-Object Drawing.Point(18,758)
$note.Size = New-Object Drawing.Size(480,54)
$form.Controls.Add($note)
function Save-Config {
    $changes = @{}
    foreach ($key in $controls.Keys) { $changes[$key] = [string]$controls[$key].SelectedItem }
    $changes.scale = Get-EfbScaleToken $changes.scale
    $changes.control_device = Get-ControlDeviceToken $changes.control_device
    $changes.vehicle_detail = switch -CaseSensitive ($changes.vehicle_detail) {
        'Default' { 'default' }
        'High Quality' { 'high' }
        default { throw 'Invalid vehicle detail selection' }
    }
    $changes.porsche_livery = switch -CaseSensitive ($changes.porsche_livery) {
        'Original Wii (red/blue)' { 'wii' }
        'Original PS2 (red/black)' { 'ps2' }
        default { throw 'Invalid Porsche livery selection' }
    }
    if ($changes.window -notmatch '^(\d+)x(\d+)$') { throw 'Invalid window size' }
    $w = [int]$Matches[1]; $h = [int]$Matches[2]
    if ($w -lt 64 -or $w -gt 7680 -or $h -lt 48 -or $h -gt 4320) { throw 'Window size outside supported bounds' }
    $allowed = @{fullscreen=@('on','off');scale=@('auto','1','2','3','4');vsync=@('off','on','adaptive');aspect=@('console','4:3','16:9');frames_ahead=@('1','2','3','4');motion_blur=@('on','off');speedbreaker_tint=@('on','off');hud_position=@('original','wide','edge');keyboard_preset=@('arrows','wasd');control_device=@('keyboard','wii_classic','xbox','ps4');brightness=@('70','80','90','100','110','120','130','140','150');vehicle_detail=@('default','high');porsche_livery=@('wii','ps2');scenery_distance=@('1','1.5','2');traffic_spawn_distance=@('1','1.25','1.5','2');anisotropy=@('original','2','4','8','16');antialiasing=@('off','fxaa','smaa');texture_filtering=@('original','trilinear')}
    foreach ($key in $allowed.Keys) { if ($allowed[$key] -cnotcontains $changes[$key]) { throw "Invalid setting: $key" } }
    $output = New-Object 'System.Collections.Generic.List[string]'
    $seen = @{}
    foreach ($line in $lines) {
        if ($line -match '^\s*([^#;=\s]+)\s*=') {
            $key = $Matches[1]
            if ($changes.ContainsKey($key)) {
                $output.Add("$key = $($changes[$key])")
                $seen[$key] = $true
                continue
            }
        }
        $output.Add($line)
    }
    # Append every validated control, including keys absent from older INI files.
    foreach ($key in ($changes.Keys | Sort-Object)) {
        if (-not $seen.ContainsKey($key)) { $output.Add("$key = $($changes[$key])") }
    }
    $tmp = "$config.$([Guid]::NewGuid().ToString('N')).tmp"
    try {
        [IO.File]::WriteAllLines($tmp,$output.ToArray(),(New-Object Text.UTF8Encoding($false)))
        if ([IO.File]::Exists($config)) { [IO.File]::Replace($tmp,$config,"$config.launcher.bak") }
        else { [IO.File]::Move($tmp,$config) }
    } finally { if ([IO.File]::Exists($tmp)) { [IO.File]::Delete($tmp) } }
    $script:lines = [IO.File]::ReadAllLines($config)
}
function Start-Undercover {
    $preset = [string]$controls['keyboard_preset'].SelectedItem
    if ($preset -cnotin @('arrows','wasd')) { throw 'Invalid keyboard preset' }
    $device = Get-ControlDeviceToken ([string]$controls['control_device'].SelectedItem)
    $keys = if ($preset -ceq 'wasd' -and $device -ceq 'keyboard') { $wasdKeys } else { $arrowKeys }
    if ($device -ceq 'keyboard' -and $preset -ceq 'wasd') {
        $wasdArt = Join-Path $Root 'undercover_keyboard_wasd.rgba'
        $wasdPrompts = Join-Path $Root 'undercover_pc_prompts_wasd.rgba'
        if (-not [IO.File]::Exists($wasdArt) -or (Get-Item -LiteralPath $wasdArt).Length -ne 349524 -or
            -not [IO.File]::Exists($wasdPrompts) -or (Get-Item -LiteralPath $wasdPrompts).Length -ne 49140) {
            throw 'WASD artwork missing or invalid. Extract undercover_wasd_art.zip into the game root, or select arrows.'
        }
    }
    foreach ($path in @($exe,$disc,$nand,$symbols,$keys)) { if (-not (Test-Path -LiteralPath $path)) { throw "Missing: $path" } }
    $heroPath = ''
    if ($HeroProbe) {
        $heroFile = Get-Item -LiteralPath $HeroProbe
        if ($heroFile.PSIsContainer -or $heroFile.Length -ne 1048576) { throw 'HEROCAR probe requires a 1048576-byte private RGBA file.' }
        $heroPath = $heroFile.FullName
    }
    $livery = [string]$controls['porsche_livery'].SelectedItem
    if (-not $HeroProbe -and $livery -ceq 'Original PS2 (red/black)') {
        $artPath = Join-Path $Root 'porsche_hero_inverse_probe.rgba'
        $validArt = $false
        try {
            if ([IO.File]::Exists($artPath) -and (Get-Item -LiteralPath $artPath).Length -eq 1048576) {
                $validArt = (Get-FileHash -LiteralPath $artPath -Algorithm SHA256).Hash -ieq '167924a82a3de3ed86176750b8603c11f9e0332c0d23f1fddb991258ae7c9ea1'
            }
        } catch { $validArt = $false }
        if (-not $validArt) {
            [void][Windows.Forms.MessageBox]::Show('PS2 artwork missing or invalid. Original Wii artwork will be used. Keep the private porsche_hero_inverse_probe.rgba file in the game root.','Porsche livery')
        }
    }
    Write-Host ("UC_LAUNCH_LIVERY requested={0} research={1}" -f $livery,[bool]$HeroProbe)
    Save-Config
    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $exe
    $psi.WorkingDirectory = $Root
    $psi.UseShellExecute = $false
    if ($PerformanceLog) {
        $psi.EnvironmentVariables['WIIKIT_PERF'] = '1'
        Write-Host 'UC_LAUNCH_PERF enabled (console diagnostics)'
    }
    $psi.EnvironmentVariables.Remove('UC_PC_HERO_PROBE')
    if ($heroPath) {
        $psi.EnvironmentVariables['UC_PC_HERO_PROBE'] = $heroPath
        Write-Host 'UC_LAUNCH_HERO_PROBE enabled (shared texture; menu test only)'
    }
    $psi.Arguments = ('"{0}" --config "{1}" --nand "{2}" --symbols "{3}" --keys "{4}"' -f $disc,$config,$nand,$symbols,$keys)
    foreach ($key in @('UC_CLASSIC_CONTROLLER','UC_PC_FRONTEND','UC_PC_CONTROL_TEXT','UC_PC_AUTOSAVE_NOTICE','UC_GX_SNAPSHOTS','UC_EFB_GATHER','UC_GL_STATE_CACHE','UC_GX_PARSER_CACHE','UC_GX_RECORDS','UC_GX_FIFO_BULK')) { $psi.EnvironmentVariables[$key] = '1' }
    # Owner-validated missing-string visual fix; explicit 0 retains original for comparisons.
    if ($psi.EnvironmentVariables['UC_PC_SONG_OVERLAY_FIX'] -cne '0') {
        $psi.EnvironmentVariables['UC_PC_SONG_OVERLAY_FIX'] = '1'
    }
    # Owner-validated EA Trax extension; explicit 0 retains main-menu-only behavior.
    if ($psi.EnvironmentVariables['UC_PC_SONG_OVERLAY_OPTIONS'] -cne '0') {
        $psi.EnvironmentVariables['UC_PC_SONG_OVERLAY_OPTIONS'] = '1'
    }
    # Diagnostic launch profiles only. Keep the normal defaults and saved INI unchanged.
    $gxDisabled = switch ($GxProfile) {
        'no-bulk'    { 'UC_GX_FIFO_BULK' }
        'no-parser'  { 'UC_GX_PARSER_CACHE' }
        'no-records' { 'UC_GX_RECORDS' }
        'reference'  { 'UC_GX_FIFO_BULK'; 'UC_GX_PARSER_CACHE'; 'UC_GX_RECORDS' }
    }
    foreach ($key in $gxDisabled) { $psi.EnvironmentVariables[$key] = '0' }
    # Normal launches obey the saved INI, not stale inherited research switches.
    # Research launches retain explicit switches; absent switches mean original.
    foreach ($key in @('UC_PC_CAR_LOD','UC_PC_CAR_TIRE_LOD')) {
        if (-not $LodResearch) { $psi.EnvironmentVariables.Remove($key) }
        elseif ([string]::IsNullOrEmpty($psi.EnvironmentVariables[$key])) { $psi.EnvironmentVariables[$key] = 'original' }
    }
    # Forward the validated, saved selections via the same process environment
    # proven in native gameplay. This also overrides stale shell values.
    # Research mode retains explicit environment overrides; absent keys use the selection.
    $distanceBindings = @{
        UC_SCENERY_DISTANCE = 'scenery_distance'
        UC_TRAFFIC_SPAWN_DISTANCE = 'traffic_spawn_distance'
    }
    foreach ($key in $distanceBindings.Keys) {
        if (-not $DistanceResearch -or -not $psi.EnvironmentVariables.ContainsKey($key)) {
            $psi.EnvironmentVariables[$key] = [string]$controls[$distanceBindings[$key]].SelectedItem
        } elseif ($psi.EnvironmentVariables[$key] -cin @('2.5','3')) {
            $psi.EnvironmentVariables[$key] = '2'
        }
    }
    Write-Host ("UC_LAUNCH_DISTANCE scenery={0} traffic={1} research={2}" -f
        $psi.EnvironmentVariables['UC_SCENERY_DISTANCE'],$psi.EnvironmentVariables['UC_TRAFFIC_SPAWN_DISTANCE'],[bool]$DistanceResearch)
    $detail = [string]$controls['vehicle_detail'].SelectedItem
    Write-Host ("UC_LAUNCH_LOD detail={0} research={1}" -f $detail,[bool]$LodResearch)
    Write-Host ("UC_LAUNCH_GX profile={0} bulk={1} parser={2} records={3} car_lod={4} tire_lod={5}" -f
        $GxProfile,$psi.EnvironmentVariables['UC_GX_FIFO_BULK'],$psi.EnvironmentVariables['UC_GX_PARSER_CACHE'],
        $psi.EnvironmentVariables['UC_GX_RECORDS'],$psi.EnvironmentVariables['UC_PC_CAR_LOD'],
        $psi.EnvironmentVariables['UC_PC_CAR_TIRE_LOD'])
    foreach ($key in @('UC_PC_CONTROL_ART','UC_PC_BACKSPACE_ART','UC_PC_PROMPT_ART','UC_PC_AUTOSAVE_ART')) { $psi.EnvironmentVariables.Remove($key) }
    $psi.EnvironmentVariables.Remove('UC_PC_PAD_PANEL_PATH')
    $psi.EnvironmentVariables.Remove('UC_PC_CUSTOM_KEYS')
    $psi.EnvironmentVariables['UC_PC_CONTROL_DEVICE'] = $device
    if ($device -cne 'keyboard') {
        $psi.EnvironmentVariables['UC_PC_CONTROL_TEXT'] = '0'
        if ($device -ceq 'wii_classic') {
            $psi.EnvironmentVariables['UC_PC_AUTOSAVE_NOTICE'] = '0'
        }
        if ($device -cin @('xbox','ps4') -and $psi.EnvironmentVariables['UC_PC_PAD_ART'] -ceq '1') {
            $padPrompts = Join-Path $Root ("undercover_pc_prompts_{0}.rgba" -f $device)
            if (-not [IO.File]::Exists($padPrompts) -or (Get-Item -LiteralPath $padPrompts).Length -ne 49140) {
                throw "Missing or invalid gamepad artwork: $padPrompts"
            }
            $psi.EnvironmentVariables['UC_PC_PROMPT_ART'] = $padPrompts
            Write-Host ("UC_LAUNCH_PAD_ART {0}: experimental menu-oriented prompts" -f $device)
        }
        if ($device -cin @('xbox','ps4') -and $psi.EnvironmentVariables['UC_PC_PAD_PANEL'] -ceq '1' -and $psi.EnvironmentVariables['UC_PC_MW_PRESET'] -ceq '1') {
            $panel = Join-Path $Root ("undercover_pc_panel_{0}.rgba" -f $device)
            if (-not [IO.File]::Exists($panel) -or (Get-Item -LiteralPath $panel).Length -ne 2097152) {
                throw "Missing or invalid controls panel: $panel"
            }
            $psi.EnvironmentVariables['UC_PC_PAD_PANEL_PATH'] = $panel
            Write-Host ("UC_LAUNCH_PAD_PANEL {0}: experimental baked controls diagram" -f $device)
        }
        Write-Host ("UC_LAUNCH_INPUT {0} (SDL gamepad)" -f (Get-ControlDeviceLabel $device))
    } elseif ($preset -ceq 'wasd') {
        $psi.EnvironmentVariables['UC_PC_CONTROL_ART'] = $wasdArt
        $psi.EnvironmentVariables['UC_PC_PROMPT_ART'] = $wasdPrompts
    } else {
        foreach ($file in @('undercover_keyboard_v4.rgba','undercover_keyboard_v3.rgba')) {
            $path = Join-Path $Root $file
            if ([IO.File]::Exists($path) -and (Get-Item -LiteralPath $path).Length -eq 349524) { $psi.EnvironmentVariables['UC_PC_CONTROL_ART'] = $path; break }
        }
        $path = Join-Path $Root 'undercover_pc_prompts.rgba'
        if ([IO.File]::Exists($path) -and (Get-Item -LiteralPath $path).Length -in @(27300,43680,49140)) { $psi.EnvironmentVariables['UC_PC_PROMPT_ART'] = $path }
    }
    $path = Join-Path $Root 'undercover_backspace.rgba'
    if ($device -ceq 'keyboard' -and [IO.File]::Exists($path) -and (Get-Item -LiteralPath $path).Length -eq 5460) { $psi.EnvironmentVariables['UC_PC_BACKSPACE_ART'] = $path }
    if ($RuntimeBin) {
        if (-not (Test-Path -LiteralPath $RuntimeBin -PathType Container)) { throw "Missing runtime directory: $RuntimeBin" }
        $psi.EnvironmentVariables['PATH'] = "$RuntimeBin;$($psi.EnvironmentVariables['PATH'])"
    }
    [void][Diagnostics.Process]::Start($psi)
}
$save = New-Object Windows.Forms.Button
$save.Text = 'Save settings'
$save.Location = New-Object Drawing.Point(235,824)
$save.Size = New-Object Drawing.Size(125,34)
$save.Add_Click({ try { Save-Config; [void][Windows.Forms.MessageBox]::Show('Settings saved.','Undercover') } catch { [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Launcher error') } })
$form.Controls.Add($save)
$play = New-Object Windows.Forms.Button
$play.Text = 'Play'
$play.Location = New-Object Drawing.Point(372,824)
$play.Size = New-Object Drawing.Size(125,34)
$play.Add_Click({ try { Start-Undercover; $form.Close() } catch { [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Launcher error') } })
$form.Controls.Add($play)
$form.AcceptButton = $play
[void]$form.ShowDialog()
$form.Dispose()
