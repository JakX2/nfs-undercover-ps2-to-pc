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
Source: "{#PayloadDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "undercover_pc.ini"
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
Filename: "{app}\Import Game Data.cmd"; Description: "Import your Wii game data"; Flags: postinstall nowait skipifsilent shellexec
