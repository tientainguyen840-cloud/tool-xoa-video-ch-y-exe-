@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [1/4] Dang kiem tra thu vien can thiet...
py -m pip install -q -U flask yt-dlp pyinstaller pillow

echo [2/4] Dang dong goi TikTok_Tool.exe (kem templates va static)...
taskkill /F /IM TikTok_Tool.exe /T 2>nul
taskkill /F /IM Compil32.exe /T 2>nul
if not exist "app.py" (
    echo [LOI] Khong tim thay file app.py!
    pause
    exit /b 1
)
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"
mkdir "build"

set "ICON_OPT="
set "VALID_ICON=0"
set "SRC_ICON="
if exist "app.png" set "SRC_ICON=app.png"
if not defined SRC_ICON if exist "app.ico" set "SRC_ICON=app.ico"

if defined SRC_ICON (
    echo [INFO] Dang tao icon chuan Win32 tu %SRC_ICON%...
    (
    echo import struct, shutil
    echo from PIL import Image
    echo img = Image.open("%SRC_ICON%"^).convert("RGBA"^)
    echo entries, blocks = [], []
    echo for s in [16, 32, 48, 64, 128]:
    echo     im = img.resize((s, s^), Image.Resampling.LANCZOS^)
    echo     r, g, b, a = im.split(^)
    echo     bgra = Image.merge("RGBA", (b, g, r, a^)^).transpose(Image.Transpose.FLIP_TOP_BOTTOM^)
    echo     xor_data = bgra.tobytes(^)
    echo     rb = ((s + 31^) // 32^) * 4
    echo     and_data = bytearray(rb * s^)
    echo     ap = a.transpose(Image.Transpose.FLIP_TOP_BOTTOM^).load(^)
    echo     for y in range(s^):
    echo         for x in range(s^):
    echo             if ap[x, y] == 0:
    echo                 and_data[y * rb + (x // 8^)] += 128 // (2 ** (x %% 8^)^)
    echo     sz = len(xor_data^) + len(and_data^)
    echo     bih = struct.pack("<IIIHHIIIIII", 40, s, s * 2, 1, 32, 0, sz, 0, 0, 0, 0^)
    echo     blk = bih + xor_data + bytes(and_data^)
    echo     blocks.append(blk^)
    echo     entries.append((s, s, 0, 0, 1, 32, len(blk^)^)^)
    echo hdr = struct.pack("<HHH", 0, 1, len(entries^)^)
    echo off = 6 + 16 * len(entries^)
    echo dd = bytearray(^)
    echo for e in entries:
    echo     dd += struct.pack("<BBBBHHII", e[0], e[1], e[2], e[3], e[4], e[5], e[6], off^)
    echo     off += e[6]
    echo with open(r"build\app_valid.ico", "wb"^) as f:
    echo     f.write(hdr + dd + b"".join(blocks^)^)
    echo shutil.copyfile(r"build\app_valid.ico", "app.ico"^)
    ) > "build\make_icon.py"

    py "build\make_icon.py"
    if exist "build\app_valid.ico" (
        set "ICON_OPT=--icon=build\app_valid.ico"
        set "VALID_ICON=1"
    ) else (
        echo [CANH BAO] File %SRC_ICON% khong phai file anh hop le, se dung icon mac dinh.
    )
) else (
    echo [CANH BAO] Chua co file app.png hoac app.ico, se dong goi voi icon mac dinh.
)

py -m PyInstaller --noconfirm --onefile --console --noupx %ICON_OPT% ^
    --add-data "templates;templates" ^
    --add-data "static;static" ^
    --hidden-import "flask" ^
    --hidden-import "yt_dlp" ^
    --name "TikTok_Tool" app.py

if not exist "dist\TikTok_Tool.exe" (
    echo [LOI] Dong goi EXE that bai!
    pause
    exit /b 1
)

echo [3/4] Dang tao kich ban Inno Setup...
(
echo [Setup]
echo AppName=TikTok Downloader Tool
echo AppVersion=1.0
echo DefaultDirName={localappdata}\TikTok_Tool
echo DefaultGroupName=TikTok Downloader Tool
echo DisableDirPage=no
echo AlwaysShowDirOnReadyPage=yes
echo OutputDir=.
echo OutputBaseFilename=TikTok_Tool_Setup
if "%VALID_ICON%"=="1" echo SetupIconFile=build\app_valid.ico
echo Compression=lzma2
echo SolidCompression=yes
echo PrivilegesRequired=lowest
echo.
echo [Tasks]
echo Name: "desktopicon"; Description: "Tao bieu tuong ngoai Desktop"; GroupDescription: "Tuy chon:"; Flags: checkedonce
echo.
echo [Files]
echo Source: "dist\TikTok_Tool.exe"; DestDir: "{app}"; Flags: ignoreversion
echo.
echo [Icons]
echo Name: "{group}\TikTok Downloader Tool"; Filename: "{app}\TikTok_Tool.exe"; WorkingDir: "{app}"; IconFilename: "{app}\TikTok_Tool.exe"
echo Name: "{autodesktop}\TikTok Downloader Tool"; Filename: "{app}\TikTok_Tool.exe"; WorkingDir: "{app}"; IconFilename: "{app}\TikTok_Tool.exe"; Tasks: desktopicon
echo.
echo [Run]
echo Filename: "{app}\TikTok_Tool.exe"; Description: "Mo TikTok Downloader Tool ngay"; Flags: nowait postinstall skipifsilent
) > "tao_bo_cai.iss"

echo [4/4] Dang xuat file bo cai TikTok_Tool_Setup.exe...
set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if exist "%LocalAppData%\Programs\Inno Setup 7\ISCC.exe" set "ISCC=%LocalAppData%\Programs\Inno Setup 7\ISCC.exe"
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"

if defined ISCC (
    "%ISCC%" "tao_bo_cai.iss"
    if errorlevel 1 (
        echo.
        echo [LOI] Bien dich Inno Setup that bai!
    ) else (
        ie4uinit.exe -show >nul 2>&1
        echo.
        echo THANH CONG! Da xuat file TikTok_Tool_Setup.exe.
    )
) else (
    start "" "tao_bo_cai.iss"
)
pause