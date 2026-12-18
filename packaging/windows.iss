#define Product "Farahat Pattern Digitizer"
[Setup]
AppId=Farahat.PatternDigitizer
AppName={#Product}
AppVersion={#ProductVersion}
AppPublisher=Farahat Pattern Digitizer project
DefaultDirName={localappdata}\Programs\Farahat Pattern Digitizer
DefaultGroupName={#Product}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
CloseApplications=yes
RestartApplications=no
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\FarahatPatternDigitizer.exe
OutputDir=..\releases
OutputBaseFilename=Farahat-Pattern-Digitizer-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"
[Files]
Source: "..\.build\dist\FarahatPatternDigitizer\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\docs\desktop-install.md"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{autoprograms}\{#Product}"; Filename: "{app}\FarahatPatternDigitizer.exe"
Name: "{autoprograms}\{#Product} - Restore Library"; Filename: "{app}\FarahatPatternDigitizer.exe"; Parameters: "--restore"
Name: "{autodesktop}\{#Product}"; Filename: "{app}\FarahatPatternDigitizer.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\FarahatPatternDigitizer.exe"; Description: "Open {#Product}"; Flags: nowait postinstall skipifsilent
