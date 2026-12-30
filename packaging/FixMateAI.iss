#define AppName "FixMate AI"
#define AppVersion "1.0.0-beta.1"

[Setup]
AppId={{B7347C8A-5B8C-4D6F-8F8A-31D57E24AB3E}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher=Drupadh K
AppPublisherURL=https://github.com/Druuvv701/FixMate-AI
DefaultDirName={localappdata}\Programs\FixMate AI
DefaultGroupName=FixMate AI
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist\installer
OutputBaseFilename=FixMate-AI-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\FixMateAI.exe

[Files]
Source: "..\dist\FixMateAI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: desktopicon; Description: "Create a desktop shortcut"; Flags: unchecked

[Icons]
Name: "{group}\FixMate AI"; Filename: "{app}\FixMateAI.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\FixMate AI"; Filename: "{app}\FixMateAI.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\FixMateAI.exe"; Description: "Launch FixMate AI (starts local telemetry monitoring)"; Flags: nowait postinstall skipifsilent unchecked
