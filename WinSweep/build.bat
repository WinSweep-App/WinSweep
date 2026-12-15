@echo off
cd /d "%~dp0"
rem --onedir arranca rapido y da menos falsos positivos; --onefile crea un solo .exe pero tarda mas en abrir
set ICONO=
if exist icono.ico set ICONO=--icon icono.ico
py -m pip install pyinstaller || goto error
py -m PyInstaller --noconfirm --clean --onedir --noconsole --name WinSweep --add-data "web;web" %ICONO% winsweep.py || goto error
echo Listo: dist\WinSweep\WinSweep.exe
pause
exit /b
:error
echo Fallo al compilar. Comprueba que Python 3 esta instalado.
pause
