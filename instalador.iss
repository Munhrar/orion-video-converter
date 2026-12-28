; Orion Video Converter — instalador Windows (Inno Setup)
; Gera: Orion-Video-Converter-Instalador.exe (atalhos + desinstalador)
#define AppNome "Orion Video Converter"
#define AppVersao "1.6"
#define AppExe "Orion Video Converter.exe"

[Setup]
; Mesmo AppId/GUID das releases anteriores: instalar por cima = upgrade limpo,
; substitui a versão antiga sem duplicar entrada no Windows.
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
UsePreviousAppDir=yes
UsePreviousGroup=yes
UsePreviousTasks=yes
DirExistsWarning=no
CloseApplications=yes
CloseApplicationsFilter={#AppExe}
; RestartApplications fica "no" de propósito: quem reabre o cliente ao
; final da atualização silenciosa é a entrada [Run] com Check: WizardSilent
; (relançar pelos dois caminhos abriria duas cópias do programa).
RestartApplications=no
UninstallDisplayName={#AppNome}
VersionInfoVersion=1.6.0.0
; Config (orion-video-config.json) e motores (motores-orion-video) ficam na
; pasta do app e NÃO são apagados no upgrade: só exe/logo/LEIA-ME são trocados.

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

; Atualização silenciosa (/VERYSILENT ...): o app dispara este instalador,
; fecha para liberar o .exe, a instalação roda sem telas e a segunda entrada
; abaixo reabre sozinha o cliente novo ao finalizar. Na instalação manual
; (com telas), vale a primeira entrada: caixa "Abrir" marcada no final.
[Run]
Filename: "{app}\{#AppExe}"; Description: "Abrir o {#AppNome}"; Flags: nowait postinstall skipifsilent runasoriginaluser
Filename: "{app}\{#AppExe}"; Flags: nowait runasoriginaluser; Check: WizardSilent
