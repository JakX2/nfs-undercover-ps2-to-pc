#ifndef PayloadDir
  #error PayloadDir is required
#endif
[Setup]
AppId=UndercoverNativePCPrivate
AppName=Need for Speed Undercover PC
AppVersion=0.2-preview
DefaultDirName={localappdata}\Programs\Undercover PC
DefaultGroupName=Undercover PC
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
SetupLogging=yes
OutputBaseFilename=Undercover-PC-Preview-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=Need for Speed Undercover PC
UninstallDisplayIcon={app}\build-integrated\nfs.exe
CloseApplications=yes
RestartApplications=no
DisableProgramGroupPage=yes

[Tasks]
Name: "desktopicons"; Description: "Create desktop shortcuts (Play and Settings)"; Flags: unchecked

[Files]
Source: "{#PayloadDir}\build-integrated\nfs.exe"; DestDir: "{app}\build-integrated"; Flags: ignoreversion
Source: "{#PayloadDir}\build-integrated\*.dll"; DestDir: "{app}\build-integrated"; Flags: ignoreversion
Source: "{#PayloadDir}\build-integrated\uc_pc_executable.txt"; DestDir: "{app}\build-integrated"; Flags: ignoreversion
Source: "{#PayloadDir}\build-work\generated\symbols.tsv"; DestDir: "{app}\build-work\generated"; Flags: ignoreversion
Source: "{#PayloadDir}\port\research\wiicompiled_undercover\undercover_launcher.ps1"; DestDir: "{app}\port\research\wiicompiled_undercover"; Flags: ignoreversion
Source: "{#PayloadDir}\port\research\wiicompiled_undercover\undercover_pc_keys.txt"; DestDir: "{app}\port\research\wiicompiled_undercover"; Flags: ignoreversion
Source: "{#PayloadDir}\port\research\wiicompiled_undercover\undercover_pc_keys_wasd.txt"; DestDir: "{app}\port\research\wiicompiled_undercover"; Flags: ignoreversion
Source: "{#PayloadDir}\uc-disc-import.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\EXTRACTOR-LICENSES.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\SMAA-LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\offline_start.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\Play Undercover.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\Undercover Settings.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\Import Game Data.cmd"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\PRIVATE-BUILD.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\undercover_keyboard_wasd.rgba"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\undercover_pc_prompts_wasd.rgba"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\undercover_backspace.rgba"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\undercover_pc_prompts.rgba"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#PayloadDir}\undercover_keyboard_v4.rgba"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#PayloadDir}\undercover_keyboard_v3.rgba"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#PayloadDir}\nfsuc.ico"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#PayloadDir}\porsche_hero_inverse_probe.rgba"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: "{#PayloadDir}\undercover_pc.ini"; DestDir: "{app}"; Flags: onlyifdoesntexist uninsneveruninstall

[Dirs]
Name: "{app}\nand-integrated"; Flags: uninsneveruninstall

[Icons]
Name: "{group}\Play Undercover"; Filename: "{app}\Play Undercover.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\build-integrated\nfs.exe"
Name: "{group}\Undercover Settings"; Filename: "{app}\Undercover Settings.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\build-integrated\nfs.exe"
Name: "{group}\Import game data"; Filename: "{app}\Import Game Data.cmd"; WorkingDir: "{app}"
Name: "{autodesktop}\Play Undercover"; Filename: "{app}\Play Undercover.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\build-integrated\nfs.exe"; Tasks: desktopicons
Name: "{autodesktop}\Undercover Settings"; Filename: "{app}\Undercover Settings.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\build-integrated\nfs.exe"; Tasks: desktopicons

[Run]
Filename: "{app}\Import Game Data.cmd"; Description: "Import your Wii game data"; Flags: postinstall waituntilterminated skipifsilent shellexec
