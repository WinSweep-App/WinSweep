# WinSweep

Utilidad ligera y local para Windows 10/11 centrada en la limpieza de archivos residuales, detección de archivos sin uso, inventario de programas instalados e información del sistema, con interfaz web local moderna y sin telemetría.

## Características principales

- **Limpieza inteligente:** Temporales del usuario y sistema, informes de errores (`CrashDumps` / `WER`), caché de navegadores (Chrome, Edge, Brave, Opera, Firefox), caché de apps (Discord, Spotify, Teams) y descargas de Windows Update.
- **Archivos grandes y sin uso:** Detección en Documentos, Descargas y Escritorio con filtros por extensión, tamaño, antigüedad y envío seguro a la Papelera de reciclaje.
- **Gestión de programas:** Inventario unificado de aplicaciones Win32 y Microsoft Store con detección de uso reciente (`UserAssist`) y acceso directo a desinstalación.
- **Resumen del equipo:** Hardware (CPU, GPU, RAM), unidades de disco reales, estado de la Papelera y reinicio como Administrador bajo demanda.
- **100 % local y privado:** Sin rastreo, sin telemetría y sin conexión a servidores externos.

## Descarga (Windows 10 / 11)

1. Ve a la sección [**Releases**](https://github.com/carloscastelloteab/WinSweep/releases/latest).
2. Descarga la última versión disponible y descomprímela.
3. Abre `WinSweep.exe` (la interfaz se abrirá automáticamente en tu navegador predeterminado).

> **Nota sobre Windows Defender / SmartScreen:** Al ser una herramienta gratuita sin certificado de firma digital comercial, Windows puede mostrar el aviso *"Windows protegió su PC"*. Puedes inspeccionar todo el código fuente en este repositorio o compilarlo tú mismo.

## Ejecutar o compilar desde el código fuente

Requisitos: **Python 3.10+** en Windows.

~~~bat
:: Ejecutar directamente sin compilar
py winsweep.py

:: Compilar ejecutable con PyInstaller
build.bat
~~~

## Licencia

Distribuido bajo licencia MIT. Consulta el archivo `LICENSE` para más información.