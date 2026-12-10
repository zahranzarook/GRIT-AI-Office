; GRIT AI Office — Windows installer (Inno Setup 6). Built by packaging/windows/build.ps1.
; Installs for the current user only (no admin rights), into %LOCALAPPDATA%\Programs\GRIT AI Office.
#ifndef AppVer
  #define AppVer "0.0.0"
#endif
#ifndef Stage
  #define Stage "..\..\dist\stage"
#endif

[Setup]
AppId={{6E2B3F1C-4A8D-4C55-9C1E-7A0C3B5D2F10}
AppName=GRIT AI Office
AppVersion={#AppVer}
AppPublisher=GRIT Technologies FZE LLC
AppPublisherURL=https://grittech.io
DefaultDirName={localappdata}\Programs\GRIT AI Office
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=lowest
OutputDir=..\..\dist
OutputBaseFilename=GRIT-AI-Office-{#AppVer}-windows-setup
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\app\packaging\assets\icon.ico
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "Add a desktop shortcut"; GroupDescription: "Shortcuts:"

[Files]
Source: "{#Stage}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\GRIT AI Office"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app\packaging\launcher.py"""; WorkingDir: "{app}\app"; IconFilename: "{app}\app\packaging\assets\icon.ico"
Name: "{autodesktop}\GRIT AI Office"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app\packaging\launcher.py"""; WorkingDir: "{app}\app"; IconFilename: "{app}\app\packaging\assets\icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\app\packaging\launcher.py"""; WorkingDir: "{app}\app"; Description: "Open GRIT AI Office"; Flags: postinstall nowait skipifsilent
