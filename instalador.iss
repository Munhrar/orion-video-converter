; Orion Video Converter — instalador Windows (Inno Setup)
; Gera: Orion-Video-Converter-Instalador.exe (atalhos + desinstalador)
#define AppNome "Orion Video Converter"
#define AppVersao "1.1"
#define AppExe "Orion Video Converter.exe"

[Setup]
AppId={{8F3A2C41-4B6D-4E9A-A1C2-7D5E9F0B3A21}
AppName={#AppNome}
AppVersion={#AppVersao}
AppPublisher=Orion
DefaultDirName={autopf}\{#AppNome}
DefaultGroupName={#AppNome}
DisableProgramGroupPage=yes
OutputDir=dist-instalador
OutputBaseFilename=Orion-Video-Converter-Instalador
SetupIconFile=logo.ico
UninstallDisplayIcon={app}\{#AppExe}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "logo.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "LEIA-ME.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppNome}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\logo.ico"
Name: "{autodesktop}\{#AppNome}"; Filename: "{app}\{#AppExe}"; IconFilename: "{app}\logo.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "Abrir o {#AppNome}"; Flags: nowait postinstall skipifsilent
