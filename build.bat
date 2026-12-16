@echo off
cd /d "%~dp0"
rem Cambia VERSION en cada publicacion
set VERSION=1.0.3
rem publicar.bat llama a: build.bat <version> nopause
if not "%~1"=="" set VERSION=%~1
set PYINSTALLER=6.22.3
set ZIP=dist\WinSweepv%VERSION%.zip
rem --onedir arranca rapido y da menos falsos positivos; --onefile crea un solo .exe pero tarda mas en abrir
rem Con --specpath las rutas relativas parten de "build", por eso se usan rutas completas
set ICONO=
if exist icono.ico set ICONO=--icon "%CD%\icono.ico"

if not exist LICENSE echo Falta el archivo LICENSE en la raiz del proyecto.& goto error
py -c "import sys; sys.exit(sys.version_info < (3, 10))" || goto error
py -m pip install pyinstaller==%PYINSTALLER% || goto error
py -m PyInstaller --noconfirm --clean --onedir --noconsole --name WinSweep --specpath build --add-data "%CD%\web;web" %ICONO% winsweep.py || goto error
copy /y LICENSE dist\WinSweep\LICENSE >nul || goto error
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; Compress-Archive -Path 'dist\WinSweep' -DestinationPath '%ZIP%' -Force" || goto error
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $h=(Get-FileHash -LiteralPath '%ZIP%' -Algorithm SHA256).Hash; Set-Content -LiteralPath '%ZIP%.sha256.txt' -Value ($h + '  WinSweepv%VERSION%.zip'); Write-Host ('SHA-256: ' + $h)" || goto error
echo Listo: %ZIP%
if /i not "%~2"=="nopause" pause
exit /b 0

:error
echo Fallo al compilar. Revisa el mensaje anterior (se necesita Python 3.10 o superior).
if /i not "%~2"=="nopause" pause
exit /b 1
