const TRADUCCIONES = {
  es: {
    _title: 'WinSweep — Limpieza y gestión inteligente para Windows 10/11',
    _docTitle: 'Documentación técnica — WinSweep',
    'nav.features': 'Funciones',
    'nav.security': 'Seguridad',
    'nav.start': 'Cómo empezar',
    'nav.docs': 'Docs',
    'hero.badge': 'v1.0.3 · Windows 10 / 11 (64-bit) · Open Source',
    'hero.title1': 'Limpia y controla tu Windows',
    'hero.title2': 'sin telemetría ni procesos ocultos',
    'hero.sub': 'Analiza archivos residuales, detecta documentos olvidados, revisa qué programas usas realmente y consulta tu hardware desde una interfaz moderna y 100 % local.',
    'hero.download': 'Descargar v1.0.3 (.zip)',
    'hero.github': 'Ver en GitHub',
    'hero.meta': '8,72 MB · Portátil (sin instalador) · Licencia MIT',
    'mock.admin': 'Administrador',
    'mock.nav1': 'Resumen del equipo',
    'mock.nav2': 'Limpieza inteligente',
    'mock.nav3': 'Archivos sin uso',
    'mock.nav4': 'Programas instalados',
    'mock.s.osL': 'Sistema',
    'mock.s.ramL': 'RAM en uso',
    'mock.s.upL': 'Encendido',
    'mock.s.upV': '4.2 horas',
    'mock.s.diskT': 'Disco local C:',
    'mock.s.diskD': '184 GB libres de 512 GB (NTFS)',
    'mock.s.diskS': 'Suficiente',
    'mock.s.binT': 'Papelera de reciclaje',
    'mock.s.binD': '312 MB en 19 elementos',
    'mock.s.binS': 'Consultada',
    'mock.s.log': 'Hardware y unidades detectadas localmente sin acceso externo',
    'mock.p1t': 'Básico',
    'mock.p1d': 'Temporales y errores',
    'mock.p2t': 'Profundo',
    'mock.p2d': 'Navegadores y apps',
    'mock.p3t': 'Solo análisis',
    'mock.p3d': 'Revisión manual',
    'mock.r1t': 'Temporales del sistema',
    'mock.r1d': 'Archivos temporales antiguos · Seguro',
    'mock.r2t': 'Caché de navegadores',
    'mock.r2d': 'Chrome, Edge, Brave, Opera y Firefox',
    'mock.r3t': 'Informes de errores',
    'mock.r3d': 'CrashDumps y Windows Error Reporting',
    'mock.log1': 'Analizando carpetas temporales y cachés locales...',
    'mock.log2': 'Escaneo completado: 2.06 GB listos para revisar',
    'mock.f.r1': '245 días sin cambios · Descargado',
    'mock.f.r2': '310 días sin cambios · Duplicado exacto',
    'mock.f.r3': '198 días sin cambios · No figura en Recientes',
    'mock.f.bin': 'Papelera',
    'mock.f.log': 'Los archivos marcados se envían a la Papelera; Windows avisa antes de un borrado definitivo',
    'mock.p.used': 'Usado',
    'mock.p.r2': 'Win32 · Sin coincidencias en UserAssist',
    'mock.p.unused': 'Sin registro',
    'mock.p.r3': 'Microsoft Store · Paquete Appx',
    'mock.p.log': 'Cruce de Registro Uninstall + Get-AppxPackage + UserAssist (.exe y .lnk)',
    'features.title': 'Todo lo esencial, sin adornos innecesarios',
    'features.sub': 'Diseñado para darte visibilidad y control total antes de borrar un solo archivo.',
    'f1.title': 'Limpieza inteligente',
    'f1.desc': 'Presets rápidos (Básico, Profundo y Solo análisis) para temporales, miniaturas, informes de errores, Windows Update, caché de navegadores/apps y opciones para shaders y desarrollo.',
    'f2.title': 'Archivos sin uso',
    'f2.desc': 'Explora Descargas, Documentos y Escritorio con filtros por extensión, tamaño mínimo y antigüedad. Lo que selecciones se envía primero a la Papelera de reciclaje.',
    'f3.title': 'Gestión de programas',
    'f3.desc': 'Inventario completo de aplicaciones Win32 y Microsoft Store con señales de uso reciente en Windows (UserAssist) y acceso directo a su desinstalador oficial.',
    'f4.title': 'Info del sistema',
    'f4.desc': 'Consulta CPU, GPU, memoria RAM, espacio libre real en todas tus unidades y estado de la Papelera, con elevación a Administrador bajo demanda.',
    'sec.title': 'Privacidad y transparencia verificables',
    'sec.sub': 'Sin servidores externos, sin anuncios y con integridad comprobable en cada descarga.',
    'sec.t1': '100 % Local',
    'sec.d1': 'Se ejecuta únicamente en tu equipo mediante servidor local 127.0.0.1.',
    'sec.t2': 'Sin telemetría',
    'sec.d2': 'No recopila datos de uso, rutas, métricas ni diagnósticos.',
    'sec.t3': 'Sin cookies ni rastreo',
    'sec.d3': 'Ni la aplicación ni esta web utilizan cookies de seguimiento.',
    'sec.t4': 'Código abierto MIT',
    'sec.d4': 'Todo el código Python y web es auditable libremente en GitHub.',
    'sec.sha': 'Verificación SHA-256 (WinSweepv1.0.3.zip)',
    'sec.copy': 'Copiar hash',
    'sec.copied': '¡Copiado!',
    'start.title': 'Cómo empezar en 3 pasos',
    'start.sub': 'Portátil y sin instaladores: descárgalo, descomprímelo y listo.',
    's1.title': 'Descarga el archivo',
    's1.desc': 'Obtén WinSweepv1.0.3.zip (8,72 MB) directamente desde GitHub Releases.',
    's2.title': 'Descomprime la carpeta',
    's2.desc': 'Haz clic derecho sobre el archivo .zip y selecciona «Extraer todo...».',
    's3.title': 'Ejecuta WinSweep.exe',
    's3.desc': 'Abre la carpeta extraída y ejecuta WinSweep.exe para abrir el panel en tu navegador.',
    'start.warnTitle': 'Nota sobre Windows SmartScreen:',
    'start.warnBody': 'Al ser software libre sin certificado comercial de firma digital, Windows puede mostrar «Windows protegió su PC». Pulsa «Más información → Ejecutar de todas formas», o compila el código fuente directamente desde GitHub.',
    'footer.releases': 'Versiones',
    'footer.docs': 'Documentación',
    'footer.issues': 'Reportar fallo',
    'footer.license': 'Licencia MIT',
    'footer.credit': '© 2026 Creado y Diseñado por <a href="https://github.com/carloscastelloteab" target="_blank" rel="noopener noreferrer">CompraPan</a> · WinSweep',
    'footer.tag': '100 % Local · Sin telemetría · Windows 10/11',

    /* docs.html */
    'doc.nav.home': 'Inicio',
    'doc.nav.docs': 'Docs',
    'doc.g.user': 'Guía de usuario',
    'doc.l.intro': 'Introducción',
    'doc.l.start': 'Primeros pasos y SmartScreen',
    'doc.l.clean': 'Limpieza inteligente',
    'doc.l.files': 'Archivos sin uso',
    'doc.l.progs': 'Gestión de programas',
    'doc.l.sys': 'Info del sistema',
    'doc.g.dev': 'Desarrollo',
    'doc.l.arch': 'Arquitectura local (127.0.0.1)',
    'doc.l.struct': 'Estructura del proyecto',
    'doc.l.build': 'Compilar desde código fuente',
    'doc.g.help': 'Ayuda',
    'doc.l.trouble': 'Solución de problemas',
    'doc.l.issues': 'Reportar fallos',
    'doc.copy': 'Copiar',
    'doc.copied': '¡Copiado!',
    'doc.s1.h1': 'Documentación técnica de WinSweep',
    'doc.s1.lead': 'Referencia de funcionamiento, rutas analizadas en Windows y arquitectura del proyecto para la versión v1.0.3.',
    'doc.s1.p1': 'WinSweep es una utilidad portátil para Windows 10 y Windows 11 (64 bits) escrita en Python usando únicamente la librería estándar y llamadas nativas a la API Win32/Shell mediante <code>ctypes</code>, además de subprocesos de PowerShell para consultar paquetes Appx y accesos directos.',
    'doc.s1.p2': 'Al abrir el ejecutable se inicia un servidor HTTP local en <code>127.0.0.1</code> y se abre la interfaz web en el navegador predeterminado. No realiza peticiones externas ni envía telemetría. En <code>%LOCALAPPDATA%\\WinSweep</code> guarda el historial de limpiezas (<code>historial.json</code>, últimas 50 operaciones) y un registro de errores de tamaño limitado (<code>winsweep.log</code>).',
    'doc.s2.h2': 'Primeros pasos y SmartScreen',
    'doc.s2.p1': 'WinSweep se distribuye en formato portátil (<code>--onedir</code>) dentro de <code>WinSweepv1.0.3.zip</code>. No modifica el Registro durante la instalación ni registra servicios en segundo plano.',
    'doc.s2.li1': 'Descarga <code>WinSweepv1.0.3.zip</code> desde <a href="https://github.com/WinSweep-App/WinSweep/releases/download/v1.0.3/WinSweepv1.0.3.zip">GitHub Releases</a>.',
    'doc.s2.li2': 'Extrae el contenido completo del archivo comprimido. La carpeta <code>_internal</code> debe permanecer junto a <code>WinSweep.exe</code>.',
    'doc.s2.li3': 'Ejecuta <code>WinSweep.exe</code>. Si deseas verificar la integridad del archivo antes de abrirlo, comprueba su suma SHA-256 en PowerShell:',
    'doc.s2.warnT': 'Aviso de Windows Defender SmartScreen',
    'doc.s2.warnB': 'El binario no cuenta con un certificado comercial de firma de código (Authenticode). Al ejecutarlo por primera vez, Windows puede mostrar el filtro SmartScreen. Pulsa «Más información» y después «Ejecutar de todas formas», o compila el ejecutable localmente desde el código fuente.',
    'doc.s3.h2': 'Limpieza inteligente',
    'doc.s3.p1': 'El módulo <code>core/scanner.py</code> recorre las carpetas configuradas en un hilo secundario usando <code>os.scandir</code>. Durante el recorrido ignora enlaces simbólicos, junctions y archivos de OneDrive solo en la nube comprobando la máscara de atributos <code>0x400 | 0x1000 | 0x40000 | 0x400000</code>, además de omitir directorios que contengan una carpeta <code>.git</code>.',
    'doc.s3.h3a': 'Presets disponibles en la interfaz',
    'doc.t.preset': 'Preset',
    'doc.t.cats': 'Categorías activadas',
    'doc.t.behavior': 'Comportamiento',
    'doc.s3.pBasic': 'Marca temporales y volcados/informes de errores antiguos.',
    'doc.s3.pDeep': 'Incluye caché de miniaturas de Explorer y cachés de navegadores y aplicaciones de escritorio.',
    'doc.s3.none': 'Ninguna automática',
    'doc.s3.pScan': 'Desmarca todas las categorías de borrado permanente para revisión manual. Conserva archivos marcados en «Archivos sin uso».',
    'doc.s3.h3b': 'Rutas reales analizadas por categoría',
    'doc.t.cat': 'Categoría',
    'doc.t.paths': 'Rutas en Windows',
    'doc.t.action': 'Acción / Requisitos',
    'doc.tag.perm': 'Borrado permanente',
    'doc.tag.admPart': 'Admin parcial',
    'doc.tag.closeApp': 'Cerrar app',
    'doc.tag.optIn': 'Opcional',
    'doc.tag.adm': 'Requiere Admin',
    'doc.tag.ro': 'Solo informativo',
    'doc.s3.shadersPaths': 'DirectX (<code>D3DSCache</code>), NVIDIA (<code>DXCache</code>, <code>GLCache</code>), AMD (<code>DxCache</code>, <code>GLCache</code>, <code>DxcCache</code>) e Intel (<code>ShaderCache</code>) en <code>%LOCALAPPDATA%</code>',
    'doc.s3.devPaths': '<code>%LOCALAPPDATA%\\pip\\Cache</code>, <code>%LOCALAPPDATA%\\uv\\cache</code> y <code>npm-cache</code> (en <code>%LOCALAPPDATA%</code> y <code>%APPDATA%</code>)',
    'doc.s3.noteT': 'Control de procesos abiertos y permisos',
    'doc.s3.noteB': 'Antes de limpiar navegadores o aplicaciones, <code>core/cleaner.py</code> consulta <code>tasklist</code> y advierte si Chrome, Edge, Firefox, Brave, Opera, Discord, Spotify o Teams están abiertos. Si algún archivo de borrado permanente tiene atributo de solo lectura, intenta retirarlo con <code>os.chmod</code> antes de eliminarlo. Los archivos <code>thumbcache_*.db</code> bloqueados por <code>explorer.exe</code> se registran en la consola como aviso sin abortar el resto de la limpieza.',
    'doc.s4.h2': 'Archivos sin uso e instaladores',
    'doc.s4.p1': 'Las rutas reales de <em>Documentos</em>, <em>Escritorio</em> y <em>Descargas</em> se resuelven leyendo <code>HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders</code> (GUID <code>{374DE290-123F-4565-9164-39C4925E467B}</code> para Descargas), por lo que detecta carpetas movidas a otro disco o a OneDrive.',
    'doc.s4.li1': '<strong>Instaladores antiguos (<code>instaladores</code>):</strong> busca en Descargas extensiones <code>.exe</code>, <code>.msi</code>, <code>.msix</code>, <code>.zip</code>, <code>.rar</code>, <code>.7z</code> e <code>.iso</code> cuya fecha más reciente entre modificación y creación (<code>max(st_mtime, st_ctime)</code>) supere el umbral configurado (180 días por defecto).',
    'doc.s4.li2': '<strong>Archivos sin uso probable (<code>sin_uso</code>):</strong> analiza Documentos, Escritorio y Descargas excluyendo archivos ocultos o de sistema (<code>0x2 | 0x4</code>), ficheros <code>.ini</code> y <code>.lnk</code>, y nombres presentes en la lista de accesos recientes de Windows (<code>%APPDATA%\\Microsoft\\Windows\\Recent\\*.lnk</code>).',
    'doc.s4.li3': '<strong>Etiquetas informativas:</strong> marca como <code>Descargado</code> los archivos que conservan el flujo NTFS <code>:Zone.Identifier</code> y como <code>Duplicado exacto</code> los archivos mayores de 1 MB con contenido idéntico (verificado mediante huella rápida y <code>SHA-256</code>).',
    'doc.s4.warnT': 'Envío seguro a la Papelera de reciclaje',
    'doc.s4.warnB': 'Los elementos seleccionados en «Instaladores» y «Archivos sin uso» se envían por lotes a la Papelera mediante la interfaz COM <code>IFileOperation</code> (con respaldo de rutas cortas 8.3 para rutas de 260 o más caracteres). Si un archivo no cabe en ella, Windows pregunta antes de borrarlo definitivamente. La tabla muestra hasta 500 resultados según el filtro activo, y cada fila permite abrir su carpeta contenedora con <code>explorer /select</code>.',
    'doc.s5.h2': 'Gestión de programas',
    'doc.s5.p1': 'El módulo <code>core/programs.py</code> unifica en una sola tabla las aplicaciones clásicas Win32 y los paquetes modernos de Microsoft Store. El inventario se guarda en caché en memoria para que volver a la pestaña sea instantáneo; pulsar «Actualizar» envía <code>{"forzar": true}</code> para regenerar la lista y renovar los identificadores.',
    'doc.s5.li1': '<strong>Programas Win32:</strong> lee las claves <code>Uninstall</code> en <code>HKLM\\SOFTWARE</code>, <code>HKLM\\SOFTWARE\\WOW6432Node</code> y <code>HKCU\\Software</code>, omitiendo componentes internos del sistema (<code>SystemComponent == 1</code>).',
    'doc.s5.li2': '<strong>Microsoft Store (Appx):</strong> cruza <code>Get-StartApps</code> con <code>Get-AppxPackage</code> filtrando frameworks y paquetes no desinstalables.',
    'doc.s5.li3': '<strong>Detección de uso (<code>UserAssist</code>):</strong> decodifica en ROT13 las dos claves principales de historial de ejecución del Explorador: ejecutables/UWP (<code>{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}</code>) y accesos directos <code>.lnk</code> (<code>{F4E57C4B-2036-45F0-A9AB-443BCFE33D9F}</code>). Expande GUIDs de carpetas conocidas (incluyendo <code>%LOCALAPPDATA%</code> y <code>%LOCALAPPDATA%\\Programs</code>) y resuelve el destino real de los accesos directos del Menú Inicio y Escritorio.',
    'doc.s5.li4': '<strong>Desinstalación:</strong> normaliza cadenas MSI cambiando <code>/I</code> por <code>/X</code> y ejecuta el desinstalador con <code>ShellExecuteW</code> (solicitando elevación <code>runas</code> si devuelve error 5 de acceso denegado). Para aplicaciones Store abre <code>ms-settings:appsfeatures</code>.',
    'doc.s5.p2': 'La columna de uso muestra «Sin registro» cuando no hay entradas en <code>UserAssist</code>; esto actúa como indicio orientativo, ya que servicios, controladores o binarios ejecutados por línea de comandos no pasan por el Explorador.',
    'doc.s6.h2': 'Info del sistema y privilegios',
    'doc.s6.p1': '<code>core/system_info.py</code> obtiene el nombre del equipo, versión real de Windows 10/11 (identificando Windows 11 a partir de <code>build &gt;= 22000</code>), CPU desde el Registro, GPU mediante la clase de adaptadores de pantalla <code>{4d36e968-e325-11ce-bfc1-08002be10318}</code>, memoria física con <code>GlobalMemoryStatusEx</code>, tiempo encendido con <code>GetTickCount64</code> y unidades fijas reales mediante <code>GetLogicalDriveStringsW</code> y <code>GetDriveTypeW == 3</code>.',
    'doc.s6.p2': 'Desde la pestaña de Resumen es posible consultar y vaciar la Papelera (<code>SHQueryRecycleBinW</code> / <code>SHEmptyRecycleBinW</code>) y reiniciar el proceso con privilegios elevados mediante el botón «Reiniciar como Administrador» (<code>ShellExecuteW</code> con verbo <code>runas</code>, cerrando automáticamente la instancia anterior).',
    'doc.s7.h2': 'Arquitectura local (127.0.0.1)',
    'doc.s7.p1': '<code>winsweep.py</code> levanta un servidor <code>ThreadingHTTPServer</code> escuchando exclusivamente en <code>127.0.0.1</code> sobre un puerto efímero asignado por el sistema (<code>0</code>).',
    'doc.s7.li1': '<strong>Control de acceso:</strong> al arrancar genera un token aleatorio de 24 bytes (<code>secrets.token_urlsafe(24)</code>). La carga inicial exige <code>?t=TOKEN</code> y todas las peticiones <code>POST</code> validan la cabecera <code>Host</code> exacta y <code>X-Token</code>; de lo contrario responden <code>403</code>.',
    'doc.s7.li2': '<strong>Cierre automático (Heartbeat):</strong> un Web Worker en el navegador envía <code>POST /heartbeat</code> cada 3 segundos y un listener lo refuerza al recuperar visibilidad (<code>visibilitychange</code>). Un hilo vigilante en Python cierra el escáner y detiene el servidor automáticamente si pasan 60 segundos sin actividad ni latidos (por ejemplo, al cerrar la pestaña del navegador), evitando procesos huérfanos con <code>--noconsole</code>.',
    'doc.s8.h2': 'Estructura del proyecto',
    'doc.s9.h2': 'Compilar desde el código fuente',
    'doc.s9.p1': 'Requisitos: Python 3.10 o superior en Windows con <code>py</code> disponible en el PATH. Si existe un archivo <code>icono.ico</code> en la raíz, <code>build.bat</code> lo incrusta automáticamente.',
    'doc.s9.p2': '<code>build.bat</code> compila con PyInstaller (<code>--onedir --noconsole</code>), copia <code>LICENSE</code> y genera en <code>dist\\</code> el archivo ZIP de la versión junto con su SHA-256. La resolución de rutas en <code>winsweep.py</code> comprueba <code>sys._MEIPASS</code> para localizar la carpeta <code>web/</code> tanto en desarrollo como empaquetado.',
    'doc.s10.h2': 'Solución de problemas',
    'doc.s10.li1': '<strong>Errores de acceso en Temporales o Windows Update:</strong> rutas como <code>C:\\Windows\\Temp</code> o <code>C:\\Windows\\SoftwareDistribution\\Download</code> requieren privilegios elevados. Usa el botón <em>Reiniciar como Administrador</em> en la pestaña Resumen.',
    'doc.s10.li2': '<strong>Archivos <code>thumbcache_*.db</code> o caché de navegador no eliminados:</strong> Windows Explorer mantiene bloqueadas las miniaturas activas y los navegadores bloquean su caché mientras están abiertos. Cierra el navegador antes de limpiar.',
    'doc.s10.li3': '<strong>La interfaz no responde:</strong> el servidor local se cierra si pasan 60 segundos sin latidos del navegador, por ejemplo si este suspende la pestaña. Al reanudar el equipo hay un margen adicional. Vuelve a abrir <code>WinSweep.exe</code>.',
    'doc.s10.li4': '<strong>Al abrir el archivo HTML directo sale error de conexión:</strong> los archivos dentro de <code>web/</code> dependen de la API local de Python. Ejecuta siempre <code>WinSweep.exe</code> o <code>py winsweep.py</code> en lugar de abrir <code>web/index.html</code> directamente.',
    'doc.s11.h2': 'Reportar fallos',
    'doc.s11.p1': 'Si encuentras un error de permisos, un fallo de detección en alguna ruta o un problema al empaquetar, abre una incidencia en el repositorio oficial indicando tu versión de Windows (build) y las últimas líneas de <code>%LOCALAPPDATA%\\WinSweep\\winsweep.log</code> (revisa antes las rutas personales):',
    'doc.s11.link': 'Abrir incidencia en GitHub Issues →'
  },
  en: {
    _title: 'WinSweep — Smart Cleaner & System Utility for Windows 10/11',
    _docTitle: 'Technical Documentation — WinSweep',
    'nav.features': 'Features',
    'nav.security': 'Security',
    'nav.start': 'Get Started',
    'nav.docs': 'Docs',
    'hero.badge': 'v1.0.3 · Windows 10 / 11 (64-bit) · Open Source',
    'hero.title1': 'Clean and control your Windows',
    'hero.title2': 'without telemetry or background bloat',
    'hero.sub': 'Scan residual files, spot forgotten documents, check which programs you actually use, and inspect your hardware from a clean, 100% local interface.',
    'hero.download': 'Download v1.0.3 (.zip)',
    'hero.github': 'View on GitHub',
    'hero.meta': '8.72 MB · Portable (no installer) · MIT License',
    'mock.admin': 'Administrator',
    'mock.nav1': 'System Summary',
    'mock.nav2': 'Smart Cleanup',
    'mock.nav3': 'Unused Files',
    'mock.nav4': 'Installed Programs',
    'mock.s.osL': 'System',
    'mock.s.ramL': 'RAM in use',
    'mock.s.upL': 'Uptime',
    'mock.s.upV': '4.2 hours',
    'mock.s.diskT': 'Local Disk C:',
    'mock.s.diskD': '184 GB free of 512 GB (NTFS)',
    'mock.s.diskS': 'Healthy',
    'mock.s.binT': 'Recycle Bin',
    'mock.s.binD': '312 MB across 19 items',
    'mock.s.binS': 'Queried',
    'mock.s.log': 'Hardware and fixed drives detected locally with zero external calls',
    'mock.p1t': 'Basic',
    'mock.p1d': 'Temp files & error logs',
    'mock.p2t': 'Deep',
    'mock.p2d': 'Browsers & apps',
    'mock.p3t': 'Scan only',
    'mock.p3d': 'Manual review',
    'mock.r1t': 'System temporary files',
    'mock.r1d': 'Old temporary files · Safe',
    'mock.r2t': 'Browser cache',
    'mock.r2d': 'Chrome, Edge, Brave, Opera & Firefox',
    'mock.r3t': 'Error reports',
    'mock.r3d': 'CrashDumps & Windows Error Reporting',
    'mock.log1': 'Scanning temporary folders and local caches...',
    'mock.log2': 'Scan completed: 2.06 GB ready to review',
    'mock.f.r1': '245 days inactive · Downloaded',
    'mock.f.r2': '310 days inactive · Exact duplicate',
    'mock.f.r3': '198 days inactive · Not listed in Recent',
    'mock.f.bin': 'Recycle Bin',
    'mock.f.log': 'Selected files are sent to the Recycle Bin; Windows warns before any permanent deletion',
    'mock.p.used': 'Used',
    'mock.p.r2': 'Win32 · No matches in UserAssist',
    'mock.p.unused': 'No record',
    'mock.p.r3': 'Microsoft Store · Appx package',
    'mock.p.log': 'Cross-referencing Uninstall Registry + Get-AppxPackage + UserAssist (.exe & .lnk)',
    'features.title': 'Everything essential, zero unnecessary bloat',
    'features.sub': 'Built to give you full visibility and control before deleting a single file.',
    'f1.title': 'Smart Cleanup',
    'f1.desc': 'Quick presets (Basic, Deep, and Scan only) for temp files, thumbnails, error reports, Windows Update, browser/app caches, plus opt-in shader and dev caches.',
    'f2.title': 'Unused Files',
    'f2.desc': 'Browse Downloads, Documents, and Desktop with filters for extension, minimum size, and age. Selected items are safely moved to the Recycle Bin first.',
    'f3.title': 'Program Manager',
    'f3.desc': 'Unified inventory of Win32 and Microsoft Store apps with recent Windows usage clues (UserAssist) and direct access to each official uninstaller.',
    'f4.title': 'System Info',
    'f4.desc': 'Inspect CPU, GPU, RAM, real free space across all fixed drives, and Recycle Bin status, with on-demand Administrator elevation.',
    'sec.title': 'Verifiable privacy and transparency',
    'sec.sub': 'No external servers, no ads, and cryptographic integrity on every download.',
    'sec.t1': '100% Local',
    'sec.d1': 'Runs strictly on your PC via a local 127.0.0.1 server.',
    'sec.t2': 'Zero Telemetry',
    'sec.d2': 'Never collects usage data, file paths, metrics, or diagnostics.',
    'sec.t3': 'No Cookies or Tracking',
    'sec.d3': 'Neither the app nor this website uses tracking cookies.',
    'sec.t4': 'MIT Open Source',
    'sec.d4': 'Every Python and web file is freely auditable on GitHub.',
    'sec.sha': 'SHA-256 Verification (WinSweepv1.0.3.zip)',
    'sec.copy': 'Copy hash',
    'sec.copied': 'Copied!',
    'start.title': 'Get started in 3 steps',
    'start.sub': 'Portable and installer-free: download, extract, and run.',
    's1.title': 'Download the archive',
    's1.desc': 'Get WinSweepv1.0.3.zip (8.72 MB) directly from GitHub Releases.',
    's2.title': 'Extract the folder',
    's2.desc': 'Right-click the .zip archive and choose "Extract All...".',
    's3.title': 'Launch WinSweep.exe',
    's3.desc': 'Open the extracted folder and run WinSweep.exe to open the dashboard in your browser.',
    'start.warnTitle': 'Windows SmartScreen notice:',
    'start.warnBody': 'Because this is free open-source software without a commercial code-signing certificate, Windows may show "Windows protected your PC". Click "More info → Run anyway", or build from source on GitHub.',
    'footer.releases': 'Releases',
    'footer.docs': 'Documentation',
    'footer.issues': 'Report an issue',
    'footer.license': 'MIT License',
    'footer.credit': '© 2026 Created and Designed by <a href="https://github.com/carloscastelloteab" target="_blank" rel="noopener noreferrer">CompraPan</a> · WinSweep',
    'footer.tag': '100% Local · Zero Telemetry · Windows 10/11',

    /* docs.html */
    'doc.nav.home': 'Home',
    'doc.nav.docs': 'Docs',
    'doc.g.user': 'User Guide',
    'doc.l.intro': 'Introduction',
    'doc.l.start': 'Getting Started & SmartScreen',
    'doc.l.clean': 'Smart Cleanup',
    'doc.l.files': 'Unused Files',
    'doc.l.progs': 'Program Manager',
    'doc.l.sys': 'System Info',
    'doc.g.dev': 'Development',
    'doc.l.arch': 'Local Architecture (127.0.0.1)',
    'doc.l.struct': 'Project Structure',
    'doc.l.build': 'Build from Source',
    'doc.g.help': 'Help',
    'doc.l.trouble': 'Troubleshooting',
    'doc.l.issues': 'Report Issues',
    'doc.copy': 'Copy',
    'doc.copied': 'Copied!',
    'doc.s1.h1': 'WinSweep Technical Documentation',
    'doc.s1.lead': 'Behavioral reference, scanned Windows paths, and project architecture for v1.0.3.',
    'doc.s1.p1': 'WinSweep is a portable utility for Windows 10 and Windows 11 (64-bit) written in Python using only the standard library and native Win32/Shell API calls via <code>ctypes</code>, plus PowerShell subprocesses to query Appx packages and shortcuts.',
    'doc.s1.p2': 'Launching the executable starts a local HTTP server on <code>127.0.0.1</code> and opens the web interface in your default browser. It makes no external requests and sends no telemetry. In <code>%LOCALAPPDATA%\\WinSweep</code> it keeps the cleanup history (<code>historial.json</code>, last 50 operations) and a size-limited error log (<code>winsweep.log</code>).',
    'doc.s2.h2': 'Getting Started & SmartScreen',
    'doc.s2.p1': 'WinSweep is distributed in portable format (<code>--onedir</code>) inside <code>WinSweepv1.0.3.zip</code>. It does not modify the Registry during setup or install background services.',
    'doc.s2.li1': 'Download <code>WinSweepv1.0.3.zip</code> from <a href="https://github.com/WinSweep-App/WinSweep/releases/download/v1.0.3/WinSweepv1.0.3.zip">GitHub Releases</a>.',
    'doc.s2.li2': 'Extract the entire archive. The <code>_internal</code> folder must remain alongside <code>WinSweep.exe</code>.',
    'doc.s2.li3': 'Run <code>WinSweep.exe</code>. To verify file integrity beforehand, check its SHA-256 hash in PowerShell:',
    'doc.s2.warnT': 'Windows Defender SmartScreen Notice',
    'doc.s2.warnB': 'The binary is not signed with a commercial Authenticode certificate. On first launch, Windows may display the SmartScreen filter. Click "More info" and then "Run anyway", or compile the executable locally from source.',
    'doc.s3.h2': 'Smart Cleanup',
    'doc.s3.p1': 'The <code>core/scanner.py</code> module walks configured directories on a background thread using <code>os.scandir</code>. It skips symbolic links, junctions, and cloud-only OneDrive files by checking file attributes <code>0x400 | 0x1000 | 0x40000 | 0x400000</code>, and skips directories containing a <code>.git</code> folder.',
    'doc.s3.h3a': 'Presets available in the UI',
    'doc.t.preset': 'Preset',
    'doc.t.cats': 'Enabled categories',
    'doc.t.behavior': 'Behavior',
    'doc.s3.pBasic': 'Selects old temporary files and crash dumps/error reports.',
    'doc.s3.pDeep': 'Adds Explorer thumbnail cache along with browser and desktop app caches.',
    'doc.s3.none': 'None selected',
    'doc.s3.pScan': 'Unchecks all permanent-deletion categories for manual review. Keeps any files selected under "Unused Files".',
    'doc.s3.h3b': 'Actual Windows paths scanned per category',
    'doc.t.cat': 'Category',
    'doc.t.paths': 'Windows paths',
    'doc.t.action': 'Action / Requirements',
    'doc.tag.perm': 'Permanent delete',
    'doc.tag.admPart': 'Partial Admin',
    'doc.tag.closeApp': 'Close app',
    'doc.tag.optIn': 'Optional',
    'doc.tag.adm': 'Requires Admin',
    'doc.tag.ro': 'Read-only info',
    'doc.s3.shadersPaths': 'DirectX (<code>D3DSCache</code>), NVIDIA (<code>DXCache</code>, <code>GLCache</code>), AMD (<code>DxCache</code>, <code>GLCache</code>, <code>DxcCache</code>) and Intel (<code>ShaderCache</code>) in <code>%LOCALAPPDATA%</code>',
    'doc.s3.devPaths': '<code>%LOCALAPPDATA%\\pip\\Cache</code>, <code>%LOCALAPPDATA%\\uv\\cache</code> and <code>npm-cache</code> (in <code>%LOCALAPPDATA%</code> and <code>%APPDATA%</code>)',
    'doc.s3.noteT': 'Running processes and permissions handling',
    'doc.s3.noteB': 'Before cleaning browsers or desktop apps, <code>core/cleaner.py</code> checks <code>tasklist</code> and warns if Chrome, Edge, Firefox, Brave, Opera, Discord, Spotify, or Teams are running. If a permanent-delete file has the read-only attribute set, WinSweep attempts to clear it via <code>os.chmod</code> before removing it. Locked <code>thumbcache_*.db</code> files held by <code>explorer.exe</code> are logged as warnings without halting the remaining cleanup.',
    'doc.s4.h2': 'Unused Files & Installers',
    'doc.s4.p1': 'Actual paths for <em>Documents</em>, <em>Desktop</em>, and <em>Downloads</em> are resolved from <code>HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\User Shell Folders</code> (GUID <code>{374DE290-123F-4565-9164-39C4925E467B}</code> for Downloads), supporting relocated drives and OneDrive folders.',
    'doc.s4.li1': '<strong>Old installers (<code>instaladores</code>):</strong> scans Downloads for <code>.exe</code>, <code>.msi</code>, <code>.msix</code>, <code>.zip</code>, <code>.rar</code>, <code>.7z</code>, and <code>.iso</code> files whose latest timestamp between modification and creation (<code>max(st_mtime, st_ctime)</code>) exceeds the configured threshold (180 days by default).',
    'doc.s4.li2': '<strong>Likely unused files (<code>sin_uso</code>):</strong> scans Documents, Desktop, and Downloads while excluding hidden/system files (<code>0x2 | 0x4</code>), <code>.ini</code> and <code>.lnk</code> files, and filenames found in Windows Recent items (<code>%APPDATA%\\Microsoft\\Windows\\Recent\\*.lnk</code>).',
    'doc.s4.li3': '<strong>Informational tags:</strong> flags files retaining the NTFS <code>:Zone.Identifier</code> stream as <code>Descargado</code> (Downloaded), and files over 1 MB with identical content as <code>Duplicado exacto</code> (verified via quick fingerprint and <code>SHA-256</code>).',
    'doc.s4.warnT': 'Safe Recycle Bin removal',
    'doc.s4.warnB': 'Items selected under "Installers" and "Unused Files" are sent in a single batch to the Recycle Bin via the COM <code>IFileOperation</code> interface (with 8.3 short-path fallback for paths of 260+ characters). If a file does not fit, Windows asks before deleting it permanently. The table shows up to 500 results for the active filter, and each row can open its containing folder with <code>explorer /select</code>.',
    'doc.s5.h2': 'Program Manager',
    'doc.s5.p1': 'The <code>core/programs.py</code> module merges classic Win32 applications and modern Microsoft Store packages into a single list. The inventory is cached in memory so switching back to the tab is instant; clicking "Refresh" sends <code>{"forzar": true}</code> to rebuild the list and refresh item IDs.',
    'doc.s5.li1': '<strong>Win32 programs:</strong> reads <code>Uninstall</code> Registry keys under <code>HKLM\\SOFTWARE</code>, <code>HKLM\\SOFTWARE\\WOW6432Node</code>, and <code>HKCU\\Software</code>, filtering out internal components (<code>SystemComponent == 1</code>).',
    'doc.s5.li2': '<strong>Microsoft Store (Appx):</strong> correlates <code>Get-StartApps</code> with <code>Get-AppxPackage</code>, excluding frameworks and non-removable system packages.',
    'doc.s5.li3': '<strong>Usage detection (<code>UserAssist</code>):</strong> ROT13-decodes both Explorer execution history keys: executables/UWP (<code>{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}</code>) and <code>.lnk</code> shortcuts (<code>{F4E57C4B-2036-45F0-A9AB-443BCFE33D9F}</code>). Expands known folder GUIDs (including <code>%LOCALAPPDATA%</code> and <code>%LOCALAPPDATA%\\Programs</code>) and resolves shortcut targets from Start Menu and Desktop.',
    'doc.s5.li4': '<strong>Uninstalling:</strong> normalizes MSI strings by replacing <code>/I</code> with <code>/X</code> and launches the uninstaller via <code>ShellExecuteW</code> (retrying with <code>runas</code> on access-denied error 5). For Store apps it opens <code>ms-settings:appsfeatures</code>.',
    'doc.s5.p2': 'The usage column displays a "No record" hint when no <code>UserAssist</code> entry exists; this is advisory only, as services, drivers, or CLI-launched binaries do not go through Explorer.',
    'doc.s6.h2': 'System Info & Privileges',
    'doc.s6.p1': '<code>core/system_info.py</code> retrieves the machine hostname, real Windows 10/11 version (identifying Windows 11 at <code>build &gt;= 22000</code>), CPU from the Registry, GPU via display adapter class <code>{4d36e968-e325-11ce-bfc1-08002be10318}</code>, physical RAM via <code>GlobalMemoryStatusEx</code>, uptime via <code>GetTickCount64</code>, and fixed drives via <code>GetLogicalDriveStringsW</code> and <code>GetDriveTypeW == 3</code>.',
    'doc.s6.p2': 'From the Summary tab you can query and empty the Recycle Bin (<code>SHQueryRecycleBinW</code> / <code>SHEmptyRecycleBinW</code>) and restart the backend with elevated privileges using "Restart as Administrator" (<code>ShellExecuteW</code> with <code>runas</code>, automatically shutting down the previous instance).',
    'doc.s7.h2': 'Local Architecture (127.0.0.1)',
    'doc.s7.p1': '<code>winsweep.py</code> starts a <code>ThreadingHTTPServer</code> bound exclusively to <code>127.0.0.1</code> on an OS-assigned ephemeral port (<code>0</code>).',
    'doc.s7.li1': '<strong>Access control:</strong> generates a random 24-byte token (<code>secrets.token_urlsafe(24)</code>) on startup. Initial page load requires <code>?t=TOKEN</code> and all <code>POST</code> requests validate both the exact <code>Host</code> header and <code>X-Token</code>, returning <code>403</code> otherwise.',
    'doc.s7.li2': '<strong>Auto-shutdown (Heartbeat):</strong> a browser Web Worker sends <code>POST /heartbeat</code> every 3 seconds, reinforced on <code>visibilitychange</code>. A watchdog thread in Python stops the scanner and shuts down the server after 60 seconds without activity or heartbeats (e.g. closing the browser tab), preventing orphan processes under <code>--noconsole</code>.',
    'doc.s8.h2': 'Project Structure',
    'doc.s9.h2': 'Build from Source',
    'doc.s9.p1': 'Requirements: Python 3.10 or newer on Windows with <code>py</code> in PATH. If an <code>icono.ico</code> file exists in the root directory, <code>build.bat</code> embeds it automatically.',
    'doc.s9.p2': '<code>build.bat</code> builds with PyInstaller (<code>--onedir --noconsole</code>), copies <code>LICENSE</code> and writes the release ZIP and its SHA-256 to <code>dist\\</code>. Path resolution in <code>winsweep.py</code> checks <code>sys._MEIPASS</code> to locate the <code>web/</code> folder both in development and when packaged.',
    'doc.s10.h2': 'Troubleshooting',
    'doc.s10.li1': '<strong>Access denied in Temp or Windows Update:</strong> paths such as <code>C:\\Windows\\Temp</code> or <code>C:\\Windows\\SoftwareDistribution\\Download</code> require elevated privileges. Use <em>Restart as Administrator</em> in the Summary tab.',
    'doc.s10.li2': '<strong><code>thumbcache_*.db</code> or browser cache not deleted:</strong> Windows Explorer locks active thumbnail files and browsers lock their cache while running. Close browsers before cleaning.',
    'doc.s10.li3': '<strong>The interface stops responding:</strong> the local server shuts down after 60 seconds without browser heartbeats, for example if the browser suspends the tab. An extra grace period applies when the computer resumes. Open <code>WinSweep.exe</code> again.',
    'doc.s10.li4': '<strong>Connection error when opening HTML directly:</strong> files inside <code>web/</code> depend on the local Python API. Always run <code>WinSweep.exe</code> or <code>py winsweep.py</code> instead of opening <code>web/index.html</code> directly.',
    'doc.s11.h2': 'Report Issues',
    'doc.s11.p1': 'If you hit a permission error, a detection problem in some path or a packaging issue, open an issue in the official repository with your Windows version (build) and the last lines of <code>%LOCALAPPDATA%\\WinSweep\\winsweep.log</code> (check for personal paths first):',
    'doc.s11.link': 'Open an issue on GitHub Issues →'
  }
};

let idiomaActual = 'es';

function aplicarIdioma(idioma) {
  idiomaActual = TRADUCCIONES[idioma] ? idioma : 'es';
  const diccionario = TRADUCCIONES[idiomaActual];
  const esDocs = Boolean(document.querySelector('.docs-layout'));

  document.documentElement.lang = idiomaActual;
  document.title = esDocs ? diccionario._docTitle : diccionario._title;

  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const clave = el.getAttribute('data-i18n');
    if (!diccionario[clave]) return;
    if (clave.startsWith('doc.') || clave === 'footer.credit') {
      el.innerHTML = diccionario[clave];
    } else {
      el.textContent = diccionario[clave];
    }
  });

  document.querySelectorAll('#lang-toggle [data-lang]').forEach((el) => {
    el.classList.toggle('activo', el.getAttribute('data-lang') === idiomaActual);
  });

  try {
    localStorage.setItem('winsweep_lang', idiomaActual);
  } catch {}
}

function detectarIdiomaInicial() {
  try {
    const guardado = localStorage.getItem('winsweep_lang');
    if (guardado === 'es' || guardado === 'en') return guardado;
  } catch {}
  return (navigator.language || '').toLowerCase().startsWith('es') ? 'es' : 'en';
}

document.getElementById('lang-toggle')?.addEventListener('click', () => {
  aplicarIdioma(idiomaActual === 'es' ? 'en' : 'es');
});

async function copiarTexto(texto, boton, claveNormal, claveCopiado) {
  if (!texto) return;
  try {
    await navigator.clipboard.writeText(texto);
  } catch {
    const area = document.createElement('textarea');
    area.value = texto;
    document.body.appendChild(area);
    area.select();
    document.execCommand('copy');
    area.remove();
  }
  boton.textContent = TRADUCCIONES[idiomaActual][claveCopiado];
  boton.classList.add('copiado');
  setTimeout(() => {
    boton.textContent = TRADUCCIONES[idiomaActual][claveNormal];
    boton.classList.remove('copiado');
  }, 2000);
}

const copyHashBtn = document.getElementById('copy-hash');
copyHashBtn?.addEventListener('click', () => {
  const hash = document.getElementById('hash-value')?.textContent.trim();
  copiarTexto(hash, copyHashBtn, 'sec.copy', 'sec.copied');
});

document.querySelectorAll('.code-copy').forEach((btn) => {
  btn.addEventListener('click', () => {
    const codigo = btn.closest('.code-block')?.querySelector('pre code')?.textContent;
    copiarTexto(codigo, btn, 'doc.copy', 'doc.copied');
  });
});

/* Pestañas interactivas de la maqueta en index.html */
const mockTabs = document.querySelectorAll('[data-mock-tab]');
const mockPanels = document.querySelectorAll('[data-mock-panel]');
mockTabs.forEach((tab) => {
  tab.addEventListener('click', () => {
    const objetivo = tab.getAttribute('data-mock-tab');
    mockTabs.forEach((t) => {
      const activo = t === tab;
      t.classList.toggle('active', activo);
      t.setAttribute('aria-selected', String(activo));
    });
    mockPanels.forEach((panel) => {
      panel.hidden = panel.getAttribute('data-mock-panel') !== objetivo;
    });
  });
});

/* Marcado de sección activa en la barra lateral de docs.html */
const docLinks = document.querySelectorAll('.docs-link');
const docSections = document.querySelectorAll('.doc-section');
if (docLinks.length && docSections.length && 'IntersectionObserver' in window) {
  const activarEnlace = (id) => {
    docLinks.forEach((link) => {
      link.classList.toggle('active', link.getAttribute('href') === '#' + id);
    });
  };
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) activarEnlace(entry.target.id);
    });
  }, { rootMargin: '-90px 0px -65% 0px' });

  docSections.forEach((sec) => observer.observe(sec));
  docLinks.forEach((link) => {
    link.addEventListener('click', () => {
      const href = link.getAttribute('href') || '';
      if (href.startsWith('#')) activarEnlace(href.slice(1));
    });
  });
}

/* Consulta asíncrona de estrellas en GitHub con caché de sesión y respaldo silencioso */
async function cargarEstrellasGitHub() {
  const contadores = document.querySelectorAll('[data-gh-stars]');
  if (!contadores.length) return;

  const pintar = (n) => {
    const texto = n >= 1000 ? `${(n / 1000).toFixed(1)}k` : String(n);
    contadores.forEach((el) => { el.textContent = texto; });
  };

  try {
    const cache = sessionStorage.getItem('winsweep_gh_stars');
    if (cache !== null) {
      pintar(Number(cache) || 0);
      return;
    }
  } catch {}

  try {
    const res = await fetch('https://api.github.com/repos/WinSweep-App/WinSweep', {
      headers: { Accept: 'application/vnd.github+json' }
    });
    if (!res.ok) return;
    const data = await res.json();
    if (typeof data.stargazers_count === 'number') {
      pintar(data.stargazers_count);
      try {
        sessionStorage.setItem('winsweep_gh_stars', String(data.stargazers_count));
      } catch {}
    }
  } catch {}
}

aplicarIdioma(detectarIdiomaInicial());
cargarEstrellasGitHub();