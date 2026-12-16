import ctypes, json, os, stat, subprocess, threading, time, uuid
from ctypes import wintypes
from . import scanner

DATOS = os.path.join(os.environ["LOCALAPPDATA"], "WinSweep")
HISTORIAL = os.path.join(DATOS, "historial.json")
SIN_VENTANA = 0x08000000
OCUPADO = threading.Lock()     # una sola limpieza o vaciado a la vez

def navegadores_abiertos(cats=None):
    objetivos = []
    if cats is None or "navegadores" in cats:
        objetivos += ["chrome", "msedge", "firefox", "brave", "opera"]
    if cats is None or "apps" in cats:
        objetivos += ["discord", "spotify", "ms-teams", "teams"]
    if not objetivos:
        return []
    try:
        salida = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True,
                                errors="ignore", stdin=subprocess.DEVNULL, creationflags=SIN_VENTANA).stdout.lower()
    except OSError:
        return []
    return [n for n in objetivos if f'"{n}.exe"' in salida]

# FOF_SILENT | FOF_NOCONFIRMATION | FOF_ALLOWUNDO | FOF_NOERRORUI | FOF_WANTNUKEWARNING
# El último hace que Windows pregunte antes de borrar para siempre lo que no cabe en la Papelera.
FLAGS_PAPELERA = 0x0004 | 0x0010 | 0x0040 | 0x0400 | 0x4000
CLSCTX_LOCAL = 0x1 | 0x2 | 0x4     # CLSCTX_INPROC_SERVER | CLSCTX_INPROC_HANDLER | CLSCTX_LOCAL_SERVER

class GUID(ctypes.Structure):
    _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]

def _guid(texto):
    return GUID.from_buffer_copy(uuid.UUID(texto).bytes_le)

CLSID_FILE_OPERATION = _guid("{3AD05575-8857-4850-9277-11B85BDB8E09}")
IID_IFILE_OPERATION = _guid("{947AAB5F-0A5C-4C13-B4D6-4BF7836FC9F8}")
IID_ISHELL_ITEM = _guid("{43826D1E-E718-42EE-BC55-A1E261C37BFE}")

def _ruta_win32(ruta):
    abs_ruta = os.path.abspath(ruta)
    if len(abs_ruta) >= 260 and not abs_ruta.startswith("\\\\?\\"):
        if abs_ruta.startswith("\\\\"):
            return "\\\\?\\UNC\\" + abs_ruta[2:]
        return "\\\\?\\" + abs_ruta
    return abs_ruta

def _vtable(ptr):
    return ctypes.cast(ctypes.cast(ptr, ctypes.POINTER(ctypes.c_void_p)).contents, ctypes.POINTER(ctypes.c_void_p))

def _liberar_com(ptr):
    if ptr and ptr.value:
        ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(_vtable(ptr)[2])(ptr)

def _crear_shell_item(ruta):
    psi = ctypes.c_void_p()
    sh_crear = ctypes.windll.shell32.SHCreateItemFromParsingName
    hr = sh_crear(ctypes.c_wchar_p(ruta), None, ctypes.byref(IID_ISHELL_ITEM), ctypes.byref(psi))
    if hr < 0 and len(ruta) >= 260:
        largo_buf = _ruta_win32(ruta)
        n = ctypes.windll.kernel32.GetShortPathNameW(ctypes.c_wchar_p(largo_buf), None, 0)
        if n:
            buf = ctypes.create_unicode_buffer(n)
            if ctypes.windll.kernel32.GetShortPathNameW(ctypes.c_wchar_p(largo_buf), buf, n):
                corta = buf.value
                if corta.startswith("\\\\?\\UNC\\"):
                    corta = "\\\\" + corta[8:]
                elif corta.startswith("\\\\?\\"):
                    corta = corta[4:]
                if len(corta) < 260:
                    hr = sh_crear(ctypes.c_wchar_p(corta), None, ctypes.byref(IID_ISHELL_ITEM), ctypes.byref(psi))
    return (psi if hr >= 0 and psi.value else None), hr

def papelera_lote(rutas):
    """Envía una lista de archivos a la Papelera en un solo lote. Devuelve {ruta: motivo_error}."""
    rutas = list(rutas)
    if not rutas:
        return {}
    errores = {}
    com = ctypes.windll.ole32.CoInitializeEx(None, 2)
    pfo = ctypes.c_void_p()
    try:
        hr = ctypes.windll.ole32.CoCreateInstance(
            ctypes.byref(CLSID_FILE_OPERATION), None, ctypes.c_ulong(CLSCTX_LOCAL),
            ctypes.byref(IID_IFILE_OPERATION), ctypes.byref(pfo))
        if hr < 0 or not pfo.value:
            return {r: "no se pudo iniciar la Papelera" for r in rutas}

        vt = _vtable(pfo)
        set_flags = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.DWORD)(vt[5])
        delete_item = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)(vt[18])
        perform_ops = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p)(vt[21])
        get_aborted = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(wintypes.BOOL))(vt[22])

        if set_flags(pfo, FLAGS_PAPELERA) < 0:
            return {r: "no se pudo configurar la Papelera" for r in rutas}

        encolados = []
        for ruta in rutas:
            psi, _ = _crear_shell_item(ruta)
            if not psi:
                motivo = ("ruta demasiado larga o inaccesible para la Papelera (no se ha borrado)"
                          if len(ruta) >= 260 else "no se pudo preparar para la Papelera")
                errores[ruta] = motivo
                continue
            try:
                if delete_item(pfo, psi, None) < 0:
                    errores[ruta] = "no se pudo encolar para la Papelera"
                else:
                    encolados.append(ruta)
            finally:
                _liberar_com(psi)

        if not encolados:
            return errores

        hr_op = perform_ops(pfo)
        abortado = wintypes.BOOL(False)
        get_aborted(pfo, ctypes.byref(abortado))
        cancelado = bool(abortado.value) or ((hr_op & 0xFFFFFFFF) in (0x800704C7, 0x80270000))

        for ruta in encolados:
            if os.path.lexists(_ruta_win32(ruta)):
                errores[ruta] = "cancelado, el archivo se conserva" if cancelado else "no se pudo enviar a la Papelera"
        return errores
    finally:
        _liberar_com(pfo)
        if com >= 0:
            ctypes.windll.ole32.CoUninitialize()

def a_papelera(ruta):
    """Envía un archivo a la Papelera. Devuelve None si sale bien o el motivo del fallo."""
    return papelera_lote([ruta]).get(ruta)

def historial():
    try:
        with open(HISTORIAL, encoding="utf-8") as f:
            datos = json.load(f)
        if isinstance(datos, list):
            return datos
        raise ValueError
    except OSError:
        return []
    except ValueError:                  # dañado: se aparta en vez de sobrescribirlo
        try:
            os.replace(HISTORIAL, HISTORIAL + ".bak")
        except OSError:
            pass
        return []

def guardar(registro):
    try:
        os.makedirs(DATOS, exist_ok=True)
        temporal = HISTORIAL + ".tmp"
        with open(temporal, "w", encoding="utf-8") as f:
            json.dump(([registro] + historial())[:50], f)
        os.replace(temporal, HISTORIAL)     # sustitución atómica
    except OSError as e:
        scanner.log("WARN", f"No se pudo guardar el historial: {e.strerror or e}")

def limpiar(d):
    if not OCUPADO.acquire(blocking=False):
        raise RuntimeError("Ya hay una limpieza en curso")
    try:
        if scanner.progreso()["activo"]:
            raise RuntimeError("Espera a que termine el escaneo")
        return ejecutar(d)
    finally:
        OCUPADO.release()

def ejecutar(d):
    ids, cats = set(d.get("ids") or []), set(d.get("cats") or [])
    elegidos = [x for x in scanner.obtener_items()
                if x["modo"] != "info" and (x["id"] in ids or (x["cat"] in cats and x["modo"] == "permanente"))]
    hechos, fallos, liberado, reciclado = [], [], 0, 0
    para_papelera = []
    usa_com = any(x["modo"] == "papelera" for x in elegidos)
    com = ctypes.windll.ole32.CoInitializeEx(None, 2) if usa_com else -1
    try:
        for x in elegidos:
            ruta = x["ruta"]
            try:
                if os.path.normcase(os.path.abspath(ruta)) in scanner.PROPIAS:
                    raise OSError("archivo protegido de la aplicación")
                ruta_fs = _ruta_win32(ruta)
                if os.lstat(ruta_fs).st_file_attributes & scanner.OCULTOS:
                    raise OSError("es un enlace o está en la nube")
                if x["modo"] == "papelera":
                    para_papelera.append(x)
                else:
                    try:
                        os.remove(ruta_fs)
                    except PermissionError:
                        os.chmod(ruta_fs, stat.S_IWRITE)
                        os.remove(ruta_fs)
                    liberado += x["tam"]
                    hechos.append(ruta)
                    scanner.quitar_item(x["id"])
            except PermissionError:
                motivo = "En uso por Windows Explorer" if "thumbcache_" in ruta.lower() else "En uso o sin permisos"
                fallos.append(f"{ruta}: {motivo}")
            except OSError as e:
                fallos.append(f"{ruta}: {e.strerror or e}")
        if para_papelera:
            errores = papelera_lote([x["ruta"] for x in para_papelera])
            for x in para_papelera:
                ruta = x["ruta"]
                motivo = errores.get(ruta)
                if motivo:
                    fallos.append(f"{ruta}: {motivo}")
                else:
                    reciclado += x["tam"]
                    hechos.append(ruta)
                    scanner.quitar_item(x["id"])
    finally:                            # se registra lo hecho aunque algo falle a mitad
        if com >= 0:
            ctypes.windll.ole32.CoUninitialize()
        for fallo in fallos[-10:]:
            scanner.log("WARN", fallo)
        scanner.log("OK", f"Limpieza terminada: {len(hechos)} archivos, {len(fallos)} fallos")
        registro = {"fecha": time.strftime("%d/%m/%Y %H:%M"), "cantidad": len(hechos), "liberado": liberado,
                    "reciclado": reciclado, "archivos": hechos[:500], "fallos": fallos[:200]}
        guardar(registro)
    return registro

class Papelera(ctypes.Structure):
    _fields_ = [("largo", wintypes.DWORD), ("tam", ctypes.c_longlong), ("num", ctypes.c_longlong)]

def consultar():
    info = Papelera(largo=ctypes.sizeof(Papelera))
    error = ctypes.windll.shell32.SHQueryRecycleBinW(None, ctypes.byref(info))
    return error, info

def papelera(vaciar=False):
    if vaciar:
        if not OCUPADO.acquire(blocking=False):
            raise RuntimeError("Espera a que termine la limpieza")
        try:
            fallo = ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 7)
            error, info = consultar()
            if fallo and (error or info.num):     # con la Papelera ya vacía también devuelve error
                raise RuntimeError("Windows no pudo vaciar la Papelera")
        finally:
            OCUPADO.release()
    _, info = consultar()
    return {"tam": info.tam, "num": info.num}

def abrir(ident):
    item = next((x for x in scanner.obtener_items() if x["id"] == ident), None)
    if not item:
        raise RuntimeError("La lista ha cambiado: vuelve a escanear")
    ruta = item["ruta"]
    if not os.path.lexists(_ruta_win32(ruta)):
        raise RuntimeError("El archivo ya no existe")
    subprocess.Popen(f'explorer /select,"{ruta}"')