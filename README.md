# WinSweep

Utilidad portátil para Windows 10 y Windows 11 (64 bits) enfocada en la limpieza de archivos residuales, localización de archivos sin actividad reciente, inventario de programas instalados y consulta de hardware. Funciona mediante un servidor HTTP local en `127.0.0.1` con interfaz web propia, sin telemetría ni conexiones externas.

- **Web:** [winsweep-app.github.io/WinSweep](https://winsweep-app.github.io/WinSweep/)
- **Documentación técnica:** [winsweep-app.github.io/WinSweep/docs.html](https://winsweep-app.github.io/WinSweep/docs.html)
- **Descargas:** [GitHub Releases](https://github.com/WinSweep-App/WinSweep/releases/latest)

## Descarga y uso

1. Descarga la última versión desde [**GitHub Releases**](https://github.com/WinSweep-App/WinSweep/releases/latest) (versión actual: [`WinSweepv1.0.1.zip`](https://github.com/WinSweep-App/WinSweep/releases/download/v1.0.1/WinSweepv1.0.1.zip), 8,71 MB).
2. Descomprime el archivo `.zip` completo (la carpeta `_internal` debe permanecer junto a `WinSweep.exe`).
3. Ejecuta `WinSweep.exe`. La interfaz se abrirá en tu navegador predeterminado.

**Verificación SHA-256 (`WinSweepv1.0.1.zip`):**
`226A8A99E09A03C3AB3E3F2B194195BD1F03521E33553F89985693293614D3FC`

> **Nota sobre Windows Defender SmartScreen:** El ejecutable no incluye firma digital comercial (Authenticode). Al abrirlo por primera vez, Windows puede mostrar *"Windows protegió su PC"*. Pulsa **Más información → Ejecutar de todas formas**, o compílalo directamente desde el código fuente.

## Módulos principales

- **Limpieza inteligente (`core/scanner.py`, `core/cleaner.py`):** presets (*Básico*, *Profundo*, *Solo análisis*) sobre temporales (`%TEMP%`, `%WINDIR%\Temp`), miniaturas (`thumbcache_*.db`), informes de errores (`CrashDumps`, `WER`), descargas de Windows Update y cachés de Chrome, Edge, Brave, Opera, Firefox, Discord, Teams y Spotify.
- **Archivos sin uso e instaladores (`core/scanner.py`):** análisis en Descargas, Documentos y Escritorio con exclusión de enlaces, OneDrive en la nube, repositorios `.git` y archivos listados en `Recent`. Los elementos seleccionados se envían a la Papelera mediante `SHFileOperationW`; Windows pregunta antes de borrar definitivamente lo que no cabe.
- **Gestión de programas (`core/programs.py`):** inventario combinado de aplicaciones Win32 y paquetes de Microsoft Store (`Get-AppxPackage`) cruzado con registros de ejecución en `UserAssist` (`.exe` y `.lnk`), con acceso directo al desinstalador.
- **Información del sistema (`core/system_info.py`):** detección de build de Windows 10/11, CPU, GPU, memoria física, unidades fijas reales, tamaño de Papelera y reinicio con elevación a Administrador bajo demanda.

## Ejecutar o compilar desde el código fuente

Requisitos: **Python 3.10+** en Windows.

~~~bat
:: Clonar repositorio
git clone https://github.com/WinSweep-App/WinSweep.git
cd WinSweep

:: Ejecutar directamente sin compilar
py winsweep.py

:: Compilar ejecutable portátil con PyInstaller (genera dist\WinSweepv1.0.1.zip y su SHA-256)
.\build.bat
~~~

## Reportar fallos

Abre una incidencia en [**GitHub Issues**](https://github.com/WinSweep-App/WinSweep/issues) indicando tu build de Windows y las últimas líneas de `%LOCALAPPDATA%\WinSweep\winsweep.log` (revisa antes las rutas personales).

## Licencia

Distribuido bajo licencia MIT. Consulta el archivo [`LICENSE`](./LICENSE) para más información.