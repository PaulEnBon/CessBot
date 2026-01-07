; ---------------------------------------------------------
;   INSTALLATEUR CTF Screen Bot – Inno Setup Script
; ---------------------------------------------------------

[Setup]
AppName=CTF Screen Bot
AppVersion=1.0.0
AppPublisher=PaulEnMieux
AppPublisherURL=https://github.com/
DefaultDirName={autopf}\CTFScreenBot
DefaultGroupName=CTF Screen Bot
OutputDir=.
OutputBaseFilename=CTFScreenBot-Installer
Compression=lzma
SolidCompression=yes

[Files]
Source: "CTFScreenBot.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\CTF Screen Bot"; Filename: "{app}\CTFScreenBot.exe"; IconFilename: "{app}\bot.ico"
Name: "{commondesktop}\CTF Screen Bot"; Filename: "{app}\CTFScreenBot.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le bureau"; GroupDescription: "Options supplémentaires :"

[Run]
Filename: "{app}\CTFScreenBot.exe"; Description: "Lancer CTF Screen Bot"; Flags: nowait postinstall skipifsilent
