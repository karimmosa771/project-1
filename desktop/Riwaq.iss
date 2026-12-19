#define MyAppName "Riwaq - رِواق"
#define MyAppVersion "1.1.0"
#define MyAppExeName "Riwaq.exe"
[Setup]
AppId={{C9D221E4-DA61-4B5A-9324-BCAAF42E4F31}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\Riwaq
DefaultGroupName={#MyAppName}
OutputDir=installer
OutputBaseFilename=Riwaq-Setup-{#MyAppVersion}
SetupIconFile=riwaq.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
[Files]
Source: "dist\Riwaq\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Riwaq"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Riwaq"; Filename: "{app}\{#MyAppExeName}"
[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Riwaq"; Flags: postinstall nowait skipifsilent
