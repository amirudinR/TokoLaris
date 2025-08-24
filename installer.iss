[Setup]
AppId={{A1B2C3D4-E5F6-7890-ABCD-EF1234567890}
AppName=Toko Oleh-oleh POS System
AppVersion=1.0.0
AppPublisher=POS System Developer
DefaultDirName={autopf}\TokoOlehOleh-POS
DisableProgramGroupPage=yes
OutputDir=dist
OutputBaseFilename=TokoOlehOleh-POS-Installer
SetupIconFile=icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Languages]
Name: "indonesian"; MessagesFile: "compiler:Languages\Indonesian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\TokoOlehOleh-POS.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "inventory_pos.db"; DestDir: "{app}"; Flags: ignoreversion skipifsourcedoesntexist
Source: ".streamlit\*"; DestDir: "{app}\.streamlit"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Toko Oleh-oleh POS"; Filename: "{app}\TokoOlehOleh-POS.exe"
Name: "{autodesktop}\Toko Oleh-oleh POS"; Filename: "{app}\TokoOlehOleh-POS.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\TokoOlehOleh-POS.exe"; Description: "{cm:LaunchProgram,Toko Oleh-oleh POS}"; Flags: nowait postinstall skipifsilent