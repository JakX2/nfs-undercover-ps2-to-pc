# Custom Classic Controller keyboard profile, using WiiKit's existing --keys parser.
# This file is also dot-sourced by the standalone regression test.
$script:ucBindingLabels = [ordered]@{
    'A'='Accept / alternate throttle (A)'
    'B'='Back / alternate brake (B)'
    'R'='Accelerate (R)'
    'L'='Brake / reverse (L)'
    'X'='Nitrous (X)'
    'Y'='Handbrake (Y)'
    'ZR'='Speedbreaker (ZR)'
    'ZL'='ZL (unverified action)'
    'Plus'='Pause (+)'
    'Minus'='Reset car (-)'
    'Home'='Home (normally disabled)'
    'Up'='Event / menu up'
    'Down'='Pursuit / menu down'
    'Left'='Camera / menu left'
    'Right'='Alternate Speedbreaker / right'
    'Left Stick Left'='Steer left'
    'Left Stick Right'='Steer right'
    'Left Stick Up'='Left stick up'
    'Left Stick Down'='Left stick down'
    'Right Stick Up'='Camera stick up'
    'Right Stick Down'='Camera stick down'
    'Right Stick Left'='Camera stick left'
    'Right Stick Right'='Camera stick right'
}
function Get-UcBindingNames {
    @('A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z',
      '0','1','2','3','4','5','6','7','8','9','Return','Keypad Enter','Backspace','Space','Tab','Escape',
      'Up','Down','Left','Right','Left Shift','Right Shift','Left Ctrl','Right Ctrl','Left Alt','Right Alt',
      'Insert','Delete','Home','End','PageUp','PageDown','Keypad 0','Keypad 1','Keypad 2','Keypad 3',
      'Keypad 4','Keypad 5','Keypad 6','Keypad 7','Keypad 8','Keypad 9',
      'Mouse Left','Mouse Right','Mouse Middle','Mouse X1','Mouse X2')
}
function Read-UcBindings([string]$path) {
    if (-not [IO.File]::Exists($path)) { throw "Missing binding file: $path" }
    if ((Get-Item -LiteralPath $path).Length -gt 16384) { throw 'Binding file too large' }
    $map = @{}
    $classic = $false
    foreach ($line in [IO.File]::ReadAllLines($path)) {
        if ($line -match '^\s*\[(.*?)\]\s*$') { $classic = $Matches[1] -ceq 'Classic Controller'; continue }
        if ($classic -and $line -match '^\s*([^#;=]+?)\s*=\s*(.*?)\s*$') {
            $key=$Matches[1].Trim()
            if ($script:ucBindingLabels.Contains($key)) {
                if ($map.ContainsKey($key)) { throw "Duplicate virtual control: $key" }
                $map[$key]=$Matches[2]
            }
        }
    }
    foreach ($key in $script:ucBindingLabels.Keys) {
        if (-not $map.ContainsKey($key)) { throw "Missing virtual control: $key" }
    }
    return $map
}
function ConvertTo-UcCustomKeys($map,[string[]]$template) {
    $known = @(Get-UcBindingNames)
    $used = @{}
    $clean = @{}
    foreach ($key in $script:ucBindingLabels.Keys) {
        if (-not $map.ContainsKey($key)) { throw "Missing virtual control: $key" }
        $value = ([string]$map[$key]).Trim()
        $names = @()
        if ($value) {
            foreach ($part in $value.Split(',')) {
                $name=$part.Trim()
                if ($known -cnotcontains $name) { throw "Unknown or reserved key '$name' for $key. Use SDL names exactly as listed." }
                if ($name -ceq 'Escape' -and $key -cne 'Plus') { throw 'Escape is reserved for Pause (+).' }
                if ($used.ContainsKey($name)) { throw "Key '$name' is already assigned to $($used[$name])." }
                $used[$name]=$key
                $names += $name
            }
        }
        if ($key -cin @('A','B','R','L','Plus','Left Stick Left','Left Stick Right') -and -not $names.Count) {
            throw "$key must have at least one key."
        }
        $clean[$key]=$names -join ', '
    }
    # Preserve the original Remote section and Classic input/dead-zone settings.
    $classic=$false
    $seen=@{}
    foreach ($line in $template) {
        if ($line -match '^\s*\[(.*?)\]\s*$') { $classic=$Matches[1] -ceq 'Classic Controller' }
        if ($classic -and $line -match '^\s*([^#;=]+?)\s*=') {
            $key=$Matches[1].Trim()
            if ($clean.ContainsKey($key)) {
                if ($seen.ContainsKey($key)) { throw "Duplicate template control: $key" }
                $seen[$key]=$true
                "$key = $($clean[$key])"
                continue
            }
        }
        $line
    }
    if ($seen.Count -ne $clean.Count) { throw 'Incomplete Classic Controller template' }
}
function Save-UcCustomKeys([string]$path,$map,[string]$templatePath) {
    $output = @(ConvertTo-UcCustomKeys $map ([IO.File]::ReadAllLines($templatePath)))
    $tmp = "$path.$([Guid]::NewGuid().ToString('N')).tmp"
    try {
        [IO.File]::WriteAllLines($tmp,[string[]]$output,(New-Object Text.UTF8Encoding($false)))
        if ([IO.File]::Exists($path)) { [IO.File]::Replace($tmp,$path,"$path.bak") }
        else { [IO.File]::Move($tmp,$path) }
    } finally { if ([IO.File]::Exists($tmp)) { [IO.File]::Delete($tmp) } }
}
function Edit-UcCustomKeys($owner,[string]$path,[string]$arrow,[string]$wasd,[string]$preset) {
    $source=if ([IO.File]::Exists($path)) { $path } elseif ($preset -ceq 'wasd') { $wasd } else { $arrow }
    try { $map=Read-UcBindings $source }
    catch {
        [void][Windows.Forms.MessageBox]::Show('Custom profile could not be read. Loading the arrow preset for editing. Your file is untouched until saved.','Custom bindings')
        $map=Read-UcBindings $arrow
    }
    $dialog=New-Object Windows.Forms.Form
    $dialog.Text='Custom keyboard bindings'
    $dialog.StartPosition='CenterParent'
    $dialog.ClientSize=New-Object Drawing.Size(590,([Math]::Min(780,[Math]::Max(300,[Windows.Forms.Screen]::PrimaryScreen.WorkingArea.Height-100))))
    $dialog.AutoScroll=$true
    $tip=New-Object Windows.Forms.Label
    $tip.Text='Type SDL key names, separated by commas for alternate keys. Blank means unbound. F-keys are reserved. Original Classic Controller prompts are shown in-game.'
    $tip.Location=New-Object Drawing.Point(12,12)
    $tip.Size=New-Object Drawing.Size(550,48)
    $dialog.Controls.Add($tip)
    $fields=@{}
    $y=68
    foreach ($key in $script:ucBindingLabels.Keys) {
        $label=New-Object Windows.Forms.Label
        $label.Text=$script:ucBindingLabels[$key]
        $label.Location=New-Object Drawing.Point(12,($y+4))
        $label.Size=New-Object Drawing.Size(230,25)
        $field=New-Object Windows.Forms.TextBox
        $field.Location=New-Object Drawing.Point(248,$y)
        $field.Size=New-Object Drawing.Size(305,25)
        $field.Text=[string]$map[$key]
        $field.MaxLength=160
        $fields[$key]=$field
        $dialog.Controls.Add($label);$dialog.Controls.Add($field)
        $y+=30
    }
    $hint=New-Object Windows.Forms.Button
    $hint.Text='Key names'
    $hint.Location=New-Object Drawing.Point(12,$y)
    $hint.Size=New-Object Drawing.Size(110,30)
    $hint.Tag=(Get-UcBindingNames) -join ', '
    $hint.Add_Click({ param($sender,$event) [void][Windows.Forms.MessageBox]::Show([string]$sender.Tag,'Supported key names') })
    $dialog.Controls.Add($hint)
    $reset=New-Object Windows.Forms.Button
    $reset.Text='Reset arrows'
    $reset.Location=New-Object Drawing.Point(130,$y)
    $reset.Size=New-Object Drawing.Size(110,30)
    $reset.Tag=[pscustomobject]@{Map=(Read-UcBindings $arrow);Fields=$fields}
    $reset.Add_Click({ param($sender,$event) foreach ($key in $sender.Tag.Fields.Keys) { $sender.Tag.Fields[$key].Text=$sender.Tag.Map[$key] } })
    $dialog.Controls.Add($reset)
    $resetW=New-Object Windows.Forms.Button
    $resetW.Text='Reset WASD'
    $resetW.Location=New-Object Drawing.Point(248,$y)
    $resetW.Size=New-Object Drawing.Size(110,30)
    $resetW.Tag=[pscustomobject]@{Map=(Read-UcBindings $wasd);Fields=$fields}
    $resetW.Add_Click({ param($sender,$event) foreach ($key in $sender.Tag.Fields.Keys) { $sender.Tag.Fields[$key].Text=$sender.Tag.Map[$key] } })
    $dialog.Controls.Add($resetW)
    $save=New-Object Windows.Forms.Button
    $save.Text='Save custom'
    $save.Location=New-Object Drawing.Point(372,$y)
    $save.Size=New-Object Drawing.Size(110,30)
    $save.DialogResult=[Windows.Forms.DialogResult]::OK
    $dialog.Controls.Add($save)
    try {
        while ($dialog.ShowDialog($owner) -eq [Windows.Forms.DialogResult]::OK) {
            try {
                $edited=@{};foreach ($key in $fields.Keys) { $edited[$key]=$fields[$key].Text }
                Save-UcCustomKeys $path $edited $arrow
                return $true
            } catch {
                [void][Windows.Forms.MessageBox]::Show($_.Exception.Message,'Invalid bindings')
                $dialog.DialogResult=[Windows.Forms.DialogResult]::None
            }
        }
        return $false
    } finally { $dialog.Dispose() }
}
