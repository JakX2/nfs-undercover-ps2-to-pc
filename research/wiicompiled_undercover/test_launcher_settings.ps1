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
$root = Join-Path ([IO.Path]::GetTempPath()) ('uc-launcher-test-' + [Guid]::NewGuid().ToString('N'))
[void][IO.Directory]::CreateDirectory($root)
try {
    $config = Join-Path $root 'undercover_pc.ini'
    $selections = @{
        window='1600x900'; fullscreen='off'; scale='3'; vsync='on'; aspect='16:9'; anisotropy='16'; antialiasing='fxaa'; texture_filtering='trilinear';
        frames_ahead='2'; motion_blur='on'; speedbreaker_tint='off'; hud_position='edge';
        keyboard_preset='arrows'; vehicle_detail='High Quality';
        porsche_livery='Original Wii (red/blue)'; scenery_distance='2'; traffic_spawn_distance='1.5'
    }
    $controls = @{}
    foreach ($key in $selections.Keys) {
        $controls[$key] = [pscustomobject]@{SelectedItem=$selections[$key]}
    }
    function Assert-Saved($scenery,$traffic,$af,$aa,$tf) {
        $saved = [IO.File]::ReadAllLines($config)
        foreach ($expected in @("scenery_distance = $scenery","traffic_spawn_distance = $traffic","anisotropy = $af","antialiasing = $aa","texture_filtering = $tf",'# keep comment','input = auto','gamepad = classic')) {
            if (@($saved | Where-Object { $_ -ceq $expected }).Count -ne 1) { throw "Missing or duplicate: $expected" }
        }
        foreach ($key in @('scenery_distance','traffic_spawn_distance','anisotropy','antialiasing','texture_filtering')) {
            if (@($saved | Where-Object { $_ -match "^\s*$key\s*=" }).Count -ne 1) { throw "Duplicate $key" }
        }
    }
    # Reproduce the reported failure: pre-distance INI.
    $script:lines = @('# keep comment','input = auto','gamepad = classic','scale = 2')
    [IO.File]::WriteAllLines($config,$script:lines)
    Save-Config
    Assert-Saved '2' '1.5' '16' 'fxaa' 'trilinear'
    # Reopen saved configuration, change choices and save again.
    $script:lines = [IO.File]::ReadAllLines($config)
    $controls['scenery_distance'].SelectedItem = '1.5'
    $controls['traffic_spawn_distance'].SelectedItem = '2'
    $controls['anisotropy'].SelectedItem = 'original'
    $controls['antialiasing'].SelectedItem = 'off'
    $controls['texture_filtering'].SelectedItem = 'original'
    Save-Config
    Assert-Saved '1.5' '2' 'original' 'off' 'original'
    # The same operation must be idempotent.
    Save-Config
    Assert-Saved '1.5' '2' 'original' 'off' 'original'
    Write-Host 'UC_LAUNCHER_SETTINGS_TEST passed old INI migration, update and repeated save'
} finally {
    Remove-Item -LiteralPath $root -Recurse -Force
}
