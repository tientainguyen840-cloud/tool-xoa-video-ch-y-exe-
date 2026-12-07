[Setup]
AppName=TikTok Downloader Tool
AppVersion=1.0
DefaultDirName={localappdata}\TikTok_Tool
DefaultGroupName=TikTok Downloader Tool
DisableDirPage=no
AlwaysShowDirOnReadyPage=yes
OutputDir=.
OutputBaseFilename=TikTok_Tool_Setup
SetupIconFile=build\app_valid.ico
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest

[Tasks]
Name: "desktopicon"; Description: "Tao bieu tuong ngoai Desktop"; GroupDescription: "Tuy chon:"; Flags: checkedonce

[Files]
Source: "dist\TikTok_Tool.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\TikTok Downloader Tool"; Filename: "{app}\TikTok_Tool.exe"; WorkingDir: "{app}"; IconFilename: "{app}\TikTok_Tool.exe"
Name: "{autodesktop}\TikTok Downloader Tool"; Filename: "{app}\TikTok_Tool.exe"; WorkingDir: "{app}"; IconFilename: "{app}\TikTok_Tool.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\TikTok_Tool.exe"; Description: "Mo TikTok Downloader Tool ngay"; Flags: nowait postinstall skipifsilent
