# Windows PowerShell 5.1 / WinForms. Owner-local development launcher.
param([string]$Root = 'C:\UC-private', [string]$RuntimeBin = '',
    [ValidateSet('default','no-bulk','no-parser','no-records','reference')][string]$GxProfile = 'default',
    [switch]$LodResearch, [string]$HeroProbe = '', [switch]$DistanceResearch, [switch]$PerformanceLog, [switch]$LayoutSelfTest, [switch]$PlayNow)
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
$lines = if ([IO.File]::Exists($config)) { [IO.File]::ReadAllLines($config) } else { @('scale = 3','window = 1600x900','fullscreen = off','aspect = console','frames_ahead = 1','input = auto','vsync = on','gamepad = classic','wii_home_menu = off','skip_wii_warnings = on') }
$values = @{}
# Launcher-only preferences: the native INI parser rejects unknown keys.
$launcherVignettePattern = '^\s*#\s*launcher_vignette\s*=\s*(.*?)\s*$'
$launcherEfbCompactPattern = '^\s*#\s*launcher_efb_compact\s*=\s*(.*?)\s*$'
foreach ($line in $lines) {
    if ($line -match $launcherVignettePattern) {
        if ($values.ContainsKey('vignette')) { throw 'Duplicate launcher vignette setting' }
        $vignetteValue = $Matches[1]
        if ($vignetteValue -cnotin @('on','off')) { throw 'Invalid launcher vignette setting: expected on or off' }
        $values['vignette'] = $vignetteValue
        continue
    }
    if ($line -match $launcherEfbCompactPattern) {
        if ($values.ContainsKey('efb_compact')) { throw 'Duplicate launcher EFB compact setting' }
        $efbCompactValue = $Matches[1]
        if ($efbCompactValue -cnotin @('on','off')) { throw 'Invalid launcher EFB compact setting: expected on or off' }
        $values['efb_compact'] = $efbCompactValue
        continue
    }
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
$clientHeight = [Math]::Min(510, [Math]::Max(300, [Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Height - 100))
$form.ClientSize = New-Object Drawing.Size(620,$clientHeight)
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.StartPosition = 'CenterScreen'
$controls = @{}
$defaults = @{}
$tips = New-Object Windows.Forms.ToolTip
$tips.AutoPopDelay = 15000
$tips.InitialDelay = 500
$tips.ReshowDelay = 150
$tips.ShowAlways = $true
$tabs = New-Object Windows.Forms.TabControl
$tabs.Location = New-Object Drawing.Point(12,12)
$tabs.Size = New-Object Drawing.Size(596,($clientHeight-108))
$tabs.Anchor = 'Top, Bottom, Left, Right'
$form.Controls.Add($tabs)
function New-SettingsPage([string]$title) {
    $page = New-Object Windows.Forms.TabPage
    $page.Text = $title
    $page.AutoScroll = $true
    $page.AutoScrollMargin = New-Object Drawing.Size(0,8)
    $tabs.TabPages.Add($page)
    return $page
}
function New-SettingsGroup($page,[string]$title,[int]$top,[int]$rows) {
    $group = New-Object Windows.Forms.GroupBox
    $group.Text = $title
    $group.Location = New-Object Drawing.Point(10,$top)
    $group.Size = New-Object Drawing.Size(550,(30+34*$rows))
    $page.Controls.Add($group)
    return $group
}
$general = New-SettingsPage 'General'
$graphics = New-SettingsPage 'Graphics'
$inputPage = New-SettingsPage 'Controls'
$advanced = New-SettingsPage 'Advanced'
$displayGroup = New-SettingsGroup $general 'Display' 10 5
$presentationGroup = New-SettingsGroup $general 'Presentation' 220 2
$imageGroup = New-SettingsGroup $graphics 'Image quality' 10 5
$worldGroup = New-SettingsGroup $graphics 'World detail' 220 3
$inputGroup = New-SettingsGroup $inputPage 'Input' 10 2
$timingGroup = New-SettingsGroup $advanced 'Timing and compatibility' 10 2
$extrasGroup = New-SettingsGroup $advanced 'Experimental and extras' 118 3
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
        'Recommended' { return @{scale=(Get-EfbScaleLabel '3');anisotropy='16';texture_filtering='trilinear';antialiasing='smaa';vehicle_detail='Default';scenery_distance='2';traffic_spawn_distance='2';motion_blur='on'} }
        'High Quality' { return @{scale=(Get-EfbScaleLabel '3');anisotropy='16';texture_filtering='trilinear';antialiasing='smaa';vehicle_detail='High Quality';scenery_distance='2';traffic_spawn_distance='2';motion_blur='on'} }
        'Custom' { return @{} }
        default { throw 'Unknown graphics preset' }
    }
}
function Get-CurrentGraphicsPreset($settings) {
    foreach ($name in @('Original','Performance','Recommended','High Quality')) {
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
function Convert-ChoiceLabel([string]$key,[string]$current) {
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
    return $current
}
function Add-Choice($parent,$key,$label,$choices,$fallback,[int]$row,[string]$help) {
    $y = 23 + 34*$row
    $l = New-Object Windows.Forms.Label
    $l.Text = $label
    $l.Location = New-Object Drawing.Point(14,($y+4))
    $l.Size = New-Object Drawing.Size(220,24)
    $parent.Controls.Add($l)
    $c = New-Object Windows.Forms.ComboBox
    $c.Location = New-Object Drawing.Point(240,$y)
    $c.Size = New-Object Drawing.Size(294,24)
    $c.DropDownStyle = 'DropDownList'
    foreach ($v in $choices) { [void]$c.Items.Add($v) }
    $defaults[$key] = Convert-ChoiceLabel $key $fallback
    $current = if ($values.ContainsKey($key)) { [string]$values[$key] } else { $fallback }
    $current = Convert-ChoiceLabel $key $current
    if (-not $c.Items.Contains($current)) { [void]$c.Items.Add($current) }
    $c.SelectedItem = $current
    $parent.Controls.Add($c)
    $controls[$key] = $c
    $tips.SetToolTip($l,$help)
    $tips.SetToolTip($c,$help)
}
# All controls share the original config table, regardless of tab ownership.
Add-Choice $displayGroup 'window' 'Resolution' @('854x480','1280x720','1600x900','1920x1080','2560x1440','3840x2160') '1600x900' 1 'Output or window size. This is separate from internal rendering resolution.'
Add-Choice $displayGroup 'fullscreen' 'Fullscreen' @('off','on') 'off' 2 'Start in fullscreen mode. F11 toggles fullscreen in-game.'
Add-Choice $displayGroup 'vsync' 'VSync' @('off','on','adaptive') 'on' 3 'Recommended: on for consistent presentation and reduced tearing. Off or adaptive remain available.'
Add-Choice $displayGroup 'scale' 'Internal resolution' @(@('auto','1','2','3','4') | ForEach-Object { Get-EfbScaleLabel $_ }) '3' 4 'Recommended: 3x on capable PCs; 2x or 1x for weaker GPUs. Higher scales increase GPU work. Requires restart.'
Add-Choice $presentationGroup 'brightness' 'Brightness (%)' @('70','80','90','100','110','120','130','140','150') '100' 0 '100 is the original brightness. Requires restart.'
Add-Choice $presentationGroup 'hud_position' 'HUD position' @('original','wide','edge') 'original' 1 'Adjust HUD placement for 16:9 only.'
Add-Choice $imageGroup 'antialiasing' 'Anti-aliasing' @('off','fxaa','smaa') 'smaa' 0 'Recommended: SMAA for image quality; FXAA or off for lower GPU cost. Requires restart.'
Add-Choice $imageGroup 'anisotropy' 'Anisotropic filtering' @('original','2','4','8','16') '16' 1 'Recommended: 16x for texture clarity. Lower values are available for slower GPUs. Requires restart.'
Add-Choice $imageGroup 'texture_filtering' 'Texture filtering' @('original','trilinear') 'trilinear' 2 'Recommended: trilinear for smoother mip transitions. Original remains available. Requires restart.'
Add-Choice $imageGroup 'motion_blur' 'Motion blur' @('on','off') 'on' 3 'Enable or disable the original motion blur effect.'
Add-Choice $imageGroup 'vignette' 'Vignette' @('off','on') 'off' 4 'Original vignette overlay. Off avoids the widescreen menu alignment issue. Requires restart.'
Add-Choice $worldGroup 'vehicle_detail' 'Vehicle detail' @('Default','High Quality') 'default' 0 'Recommended: Default for the tested performance balance. High Quality retains higher vehicle detail at potential extra cost. Requires restart.'
Add-Choice $worldGroup 'scenery_distance' 'Scenery distance' @('1','1.5','2') '2' 1 'Recommended: 2x reduces nearby pop-in. Use 1x or 1.5x for weaker CPUs. Requires restart.'
Add-Choice $worldGroup 'traffic_spawn_distance' 'Traffic spawn distance' @('1','1.25','1.5','2') '2' 2 'Recommended: 2x for earlier traffic spawning on capable PCs. Use 1x for lighter CPU load. Does not guarantee more vehicles. Requires restart.'
Add-Choice $inputGroup 'control_device' 'Control scheme' @(@('keyboard','xbox','ps4','wii_classic') | ForEach-Object { Get-ControlDeviceLabel $_ }) 'keyboard' 0 'Choose the input device and mapping. Requires restart.'
Add-Choice $inputGroup 'keyboard_preset' 'Keyboard layout' @('arrows','wasd') 'arrows' 1 'Choose arrow keys or WASD. WASD requires its private prompt artwork. Requires restart.'
Add-Choice $timingGroup 'frames_ahead' 'Frames queued' @('1','2','3','4') '1' 0 'Recommended: 1. Best tested queue depth for smoothness and latency; higher values remain available.'
Add-Choice $timingGroup 'aspect' 'Console aspect' @('console','4:3','16:9') 'console' 1 'Original console aspect setting, not a general aspect ratio or FOV fix.'
Add-Choice $extrasGroup 'speedbreaker_tint' 'Speedbreaker tint' @('on','off') 'on' 0 'Experimental toggle for the Speedbreaker visual tint.'
Add-Choice $extrasGroup 'porsche_livery' 'Porsche 911 GT2 livery' @('Original Wii (red/blue)','Original PS2 (red/black)') 'wii' 1 'PS2 colors require private replacement artwork. Requires restart.'
Add-Choice $extrasGroup 'efb_compact' 'Compact EFB readback' @('off','on') 'off' 2 'Controls the compact EFB readback path. Off is currently the better-performing setting in owner testing; On remains available for comparison. Requires restart.'
$inputNote = New-Object Windows.Forms.Label
$inputNote.Text = 'Gamepad profiles currently use Classic Controller prompts.'
$inputNote.Location = New-Object Drawing.Point(24,122)
$inputNote.Size = New-Object Drawing.Size(520,38)
$inputPage.Controls.Add($inputNote)
$controls['keyboard_preset'].Enabled = ([string]$controls['control_device'].SelectedItem -ceq 'Keyboard')
$controls['control_device'].Add_SelectedIndexChanged({
    $controls['keyboard_preset'].Enabled = ([string]$controls['control_device'].SelectedItem -ceq 'Keyboard')
})
$presetLabel = New-Object Windows.Forms.Label
$presetLabel.Text = 'Graphics preset'
$presetLabel.Location = New-Object Drawing.Point(14,27)
$presetLabel.Size = New-Object Drawing.Size(220,24)
$displayGroup.Controls.Add($presetLabel)
$graphicsPreset = New-Object Windows.Forms.ComboBox
$graphicsPreset.Location = New-Object Drawing.Point(240,23)
$graphicsPreset.Size = New-Object Drawing.Size(294,24)
$graphicsPreset.DropDownStyle = 'DropDownList'
foreach ($name in @('Original','Performance','Recommended','High Quality','Custom')) { [void]$graphicsPreset.Items.Add($name) }
$graphicsPreset.SelectedItem = Get-CurrentGraphicsPreset $controls
$presetNote = New-Object Windows.Forms.Label
$presetNote.Location = New-Object Drawing.Point(24,326)
$presetNote.Size = New-Object Drawing.Size(520,42)
function Update-PresetNote {
    $presetNote.Text = switch -CaseSensitive ([string]$graphicsPreset.SelectedItem) {
        'Original' { 'Original: Wii-style rendering and distances. Lowest internal resolution.' }
        'Performance' { 'Performance: lighter 2x rendering, original distances, no anti-aliasing. Suggested for slower PCs.' }
        'Recommended' { 'Recommended (default): tested 3x rendering, SMAA, 2x scenery/traffic, original vehicle detail. Best tested quality/performance balance on RTX 4060-class hardware.' }
        'High Quality' { 'High Quality: Recommended plus higher vehicle detail. May increase CPU/rendering cost.' }
        default { 'Custom: individual settings differ from the presets. Recommended timing: VSync on, Frames queued 1.' }
    }
}
$general.Controls.Add($presetNote)
$graphicsPreset.Add_SelectedIndexChanged({ Update-PresetNote })
Update-PresetNote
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
$displayGroup.Controls.Add($graphicsPreset)
$presetLabel.TabIndex = 0
$graphicsPreset.TabIndex = 1
foreach ($key in @('window','fullscreen','vsync','scale')) {
    $controls[$key].TabIndex = 2 + [array]::IndexOf(@('window','fullscreen','vsync','scale'),$key)*2
}
$tips.SetToolTip($presetLabel,'Recommended is the tested default; Performance is lighter; High Quality adds higher vehicle detail. Presets do not change output resolution, controls or timing. Individual settings are saved.')
$tips.SetToolTip($graphicsPreset,'Recommended is the tested default; Performance is lighter; High Quality adds higher vehicle detail. Presets do not change output resolution, controls or timing. Individual settings are saved.')
function Reset-LauncherSettings {
    foreach ($key in $defaults.Keys) {
        if (-not $controls[$key].Items.Contains($defaults[$key])) { throw "Default option unavailable: $key" }
    }
    foreach ($key in $defaults.Keys) { $controls[$key].SelectedItem = $defaults[$key] }
    $graphicsPreset.SelectedItem = Get-CurrentGraphicsPreset $controls
}
$note = New-Object Windows.Forms.Label
$note.Text = "Some settings require restarting the game. Hover over a setting for details.`r`nIn-game: F1 graphics settings | F10 exit | F11 fullscreen"
$note.Location = New-Object Drawing.Point(14,($clientHeight-90))
$note.Size = New-Object Drawing.Size(592,38)
$note.Anchor = 'Bottom, Left, Right'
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
    $allowed = @{fullscreen=@('on','off');scale=@('auto','1','2','3','4');vsync=@('off','on','adaptive');aspect=@('console','4:3','16:9');frames_ahead=@('1','2','3','4');motion_blur=@('on','off');vignette=@('off','on');speedbreaker_tint=@('on','off');hud_position=@('original','wide','edge');keyboard_preset=@('arrows','wasd');control_device=@('keyboard','wii_classic','xbox','ps4');brightness=@('70','80','90','100','110','120','130','140','150');vehicle_detail=@('default','high');porsche_livery=@('wii','ps2');scenery_distance=@('1','1.5','2');traffic_spawn_distance=@('1','1.25','1.5','2');anisotropy=@('original','2','4','8','16');antialiasing=@('off','fxaa','smaa');texture_filtering=@('original','trilinear')}
    foreach ($key in $allowed.Keys) { if ($allowed[$key] -cnotcontains $changes[$key]) { throw "Invalid setting: $key" } }
    # Keep launcher-only preferences outside the native key/value schema.
    $vignette = $changes['vignette']
    $efbCompact = $changes['efb_compact']
    if ($efbCompact -cnotin @('on','off')) { throw 'Invalid EFB compact selection' }
    $changes.Remove('vignette')
    $changes.Remove('efb_compact')
    $output = New-Object 'System.Collections.Generic.List[string]'
    $seen = @{}
    $vignetteWritten = $false
    $efbCompactWritten = $false
    foreach ($line in $lines) {
        if ($line -match $launcherVignettePattern) {
            if (-not $vignetteWritten) { $output.Add("# launcher_vignette = $vignette"); $vignetteWritten = $true }
            continue
        }
        if ($line -match $launcherEfbCompactPattern) {
            if (-not $efbCompactWritten) { $output.Add("# launcher_efb_compact = $efbCompact"); $efbCompactWritten = $true }
            continue
        }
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
    if (-not $vignetteWritten) { $output.Add("# launcher_vignette = $vignette") }
    if (-not $efbCompactWritten) { $output.Add("# launcher_efb_compact = $efbCompact") }
    # Append every validated native control, including keys absent from older INI files.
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
# Match the owner-validated LTO+PGO gameplay benchmark in a fresh shell.
# Explicit environment values remain available for controlled research.
function Get-LauncherRuntimeDefaults {
    return [ordered]@{
        UC_GX_EXACT_AVX2 = '1'
        UC_GX_VERTEX_SIMD = '0'
        UC_EFB_COMPACT = '0'
        UC_EFB_RECT = '1'
        UC_VI_COMMIT_SYNC = '1'
        UC_VI_READY_FIRST = '0'
        UC_SMAA_REUSE = '1'
    }
}
function Set-LauncherRuntimeDefaults($psi) {
    $runtimeDefaults = Get-LauncherRuntimeDefaults
    foreach ($key in $runtimeDefaults.Keys) {
        if ([string]::IsNullOrEmpty($psi.EnvironmentVariables[$key])) {
            $psi.EnvironmentVariables[$key] = $runtimeDefaults[$key]
        }
    }
}
function Set-LauncherVignette($psi) {
    $mode = [string]$controls['vignette'].SelectedItem
    if ($mode -cnotin @('off','on')) { throw 'Invalid vignette selection' }
    # Explicit UI selection wins over inherited shell values.
    $psi.EnvironmentVariables['UC_PC_VIGNETTE'] = $mode
}
function Set-LauncherEfbCompact($psi) {
    $mode = [string]$controls['efb_compact'].SelectedItem
    if ($mode -cnotin @('off','on')) { throw 'Invalid EFB compact selection' }
    # Explicit UI selection wins over inherited shell values.
    if ($mode -ceq 'on') { $psi.EnvironmentVariables['UC_EFB_COMPACT'] = '1' }
    else { $psi.EnvironmentVariables['UC_EFB_COMPACT'] = '0' }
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
    Set-LauncherRuntimeDefaults $psi
    Set-LauncherEfbCompact $psi
    $runtimeFlags = foreach ($key in (Get-LauncherRuntimeDefaults).Keys) {
        "$key=$($psi.EnvironmentVariables[$key])"
    }
    Write-Host ("UC_LAUNCH_RUNTIME " + ($runtimeFlags -join ' '))
    # Independent startup-only vignette selection.
    Set-LauncherVignette $psi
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
$reset = New-Object Windows.Forms.Button
$reset.Text = 'Restore defaults'
$reset.Location = New-Object Drawing.Point(12,($clientHeight-46))
$reset.Size = New-Object Drawing.Size(135,34)
$reset.Anchor = 'Bottom, Left'
$reset.Add_Click({
    if ([Windows.Forms.MessageBox]::Show($form,'Restore all launcher settings to defaults? Changes are not saved until Save or Play.','Restore defaults','YesNo','Question') -eq [Windows.Forms.DialogResult]::Yes) {
        try { Reset-LauncherSettings } catch { [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Launcher error') }
    }
})
$form.Controls.Add($reset)
$save = New-Object Windows.Forms.Button
$save.Text = 'Save'
$save.Location = New-Object Drawing.Point(302,($clientHeight-46))
$save.Size = New-Object Drawing.Size(94,34)
$save.Anchor = 'Bottom, Right'
$save.Add_Click({ try { Save-Config; [void][Windows.Forms.MessageBox]::Show('Settings saved.','Undercover') } catch { [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Launcher error') } })
$form.Controls.Add($save)
$cancel = New-Object Windows.Forms.Button
$cancel.Text = 'Cancel'
$cancel.Location = New-Object Drawing.Point(404,($clientHeight-46))
$cancel.Size = New-Object Drawing.Size(94,34)
$cancel.Anchor = 'Bottom, Right'
$cancel.DialogResult = 'Cancel'
$cancel.Add_Click({ $form.Close() })
$form.Controls.Add($cancel)
$play = New-Object Windows.Forms.Button
$play.Text = 'Play'
$play.Location = New-Object Drawing.Point(506,($clientHeight-46))
$play.Size = New-Object Drawing.Size(102,34)
$play.Anchor = 'Bottom, Right'
$play.Add_Click({ try { Start-Undercover; $form.Close() } catch { [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Launcher error') } })
$form.Controls.Add($play)
$form.AcceptButton = $play
$form.CancelButton = $cancel
if ($LayoutSelfTest) {
    try {
        $expected = @{
            General=@('window','fullscreen','vsync','scale','brightness','hud_position')
            Graphics=@('antialiasing','anisotropy','texture_filtering','motion_blur','vignette','vehicle_detail','scenery_distance','traffic_spawn_distance')
            Controls=@('control_device','keyboard_preset')
            Advanced=@('frames_ahead','aspect','speedbreaker_tint','porsche_livery','efb_compact')
        }
        if ($tabs.TabPages.Count -ne 4 -or $controls.Count -ne 21 -or $defaults.Count -ne 21) { throw 'Unexpected launcher control count' }
        foreach ($name in $expected.Keys) {
            foreach ($key in $expected[$name]) {
                if ($controls[$key].Parent.Parent.Text -cne $name) { throw "Incorrect tab: $key" }
            }
        }
        foreach ($name in @('Original','Performance','Recommended','High Quality')) {
            Set-GraphicsPreset $controls $name
            if ((Get-CurrentGraphicsPreset $controls) -cne $name) { throw "Preset failed: $name" }
        }
        $controls['control_device'].SelectedItem = 'Xbox Controller (PC mapping)'
        if ($controls['keyboard_preset'].Enabled) { throw 'Keyboard layout must be disabled for gamepad' }
        $testPsi = New-Object Diagnostics.ProcessStartInfo
        $runtimeDefaults = Get-LauncherRuntimeDefaults
        foreach ($key in $runtimeDefaults.Keys) { $testPsi.EnvironmentVariables.Remove($key) }
        Set-LauncherRuntimeDefaults $testPsi
        foreach ($key in $runtimeDefaults.Keys) {
            if ($testPsi.EnvironmentVariables[$key] -cne $runtimeDefaults[$key]) { throw "Runtime default failed: $key" }
        }
        if ($testPsi.EnvironmentVariables['UC_EFB_COMPACT'] -cne '0' -or
            $testPsi.EnvironmentVariables['UC_VI_COMMIT_SYNC'] -cne '1') {
            throw 'Renderer runtime defaults must keep EFB compact disabled and VI commit sync enabled'
        }
        foreach ($mode in @('on','off')) {
            $controls['efb_compact'].SelectedItem = $mode
            $testPsi.EnvironmentVariables['UC_EFB_COMPACT'] = $(if ($mode -ceq 'on') { '0' } else { '1' })
            Set-LauncherEfbCompact $testPsi
            $expectedCompact = if ($mode -ceq 'on') { '1' } else { '0' }
            if ($testPsi.EnvironmentVariables['UC_EFB_COMPACT'] -cne $expectedCompact) { throw "EFB compact environment failed: $mode" }
        }
        $testPsi.EnvironmentVariables['UC_VI_COMMIT_SYNC'] = '0'
        Set-LauncherRuntimeDefaults $testPsi
        if ($testPsi.EnvironmentVariables['UC_VI_COMMIT_SYNC'] -cne '0') { throw 'Explicit runtime research override lost' }
        foreach ($mode in @('on','off')) {
            $controls['vignette'].SelectedItem = $mode
            $testPsi.EnvironmentVariables['UC_PC_VIGNETTE'] = $(if ($mode -ceq 'on') { 'off' } else { 'on' })
            Set-LauncherVignette $testPsi
            if ($testPsi.EnvironmentVariables['UC_PC_VIGNETTE'] -cne $mode) { throw "Vignette environment failed: $mode" }
            Set-GraphicsPreset $controls 'High Quality'
            if ([string]$controls['vignette'].SelectedItem -cne $mode) { throw 'Preset changed independent vignette selection' }
        }
        $controls['vignette'].SelectedItem = 'on'
        Reset-LauncherSettings
        if ((Get-CurrentGraphicsPreset $controls) -cne 'Recommended') { throw 'Reset must select Recommended graphics' }
        if ($controls['vsync'].SelectedItem -cne 'on' -or $controls['frames_ahead'].SelectedItem -cne '1') { throw 'Recommended timing defaults missing' }
        if ([string]$controls['vignette'].SelectedItem -cne 'off') { throw 'Vignette default must be off' }
        if ([string]$controls['efb_compact'].SelectedItem -cne 'off') { throw 'Compact EFB readback default must be off' }
        foreach ($key in $defaults.Keys) {
            if ([string]$controls[$key].SelectedItem -cne $defaults[$key]) { throw "Reset failed: $key" }
        }
        if (-not $controls['keyboard_preset'].Enabled) { throw 'Default keyboard layout must be enabled' }
        Write-Host 'UC_LAUNCHER_LAYOUT_TEST PASS (4 tabs, 21 settings, 4 presets, runtime defaults, vignette and EFB compact environment, reset and input gating; no save or launch)'
    } finally { $tips.Dispose(); $form.Dispose() }
    return
}
if ($PlayNow) {
    try { Start-Undercover } finally { $tips.Dispose(); $form.Dispose() }
    return
}
[void]$form.ShowDialog()
$tips.Dispose()
$form.Dispose()
