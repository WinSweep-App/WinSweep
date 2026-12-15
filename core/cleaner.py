import ctypes, json, os, stat, subprocess, threading, time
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

class OperacionShell(ctypes.Structure):     # SHFILEOPSTRUCTW (64 bits)
    _fields_ = [("hwnd", wintypes.HWND), ("funcion", wintypes.UINT), ("origen", ctypes.c_void_p),
                ("destino", ctypes.c_void_p), ("flags", wintypes.WORD), ("abortado", wintypes.BOOL),
                ("mapa", ctypes.c_void_p), ("titulo", ctypes.c_void_p)]

# FOF_SILENT | FOF_NOCONFIRMATION | FOF_ALLOWUNDO | FOF_NOERRORUI | FOF_WANTNUKEWARNING
# El último hace que Windows pregunte antes de borrar para siempre lo que no cabe en la Papelera.
FLAGS_PAPELERA = 0x0004 | 0x0010 | 0x0040 | 0x0400 | 0x4000

def a_papelera(ruta):
    """Envía un archivo a la Papelera. Devuelve None si sale bien o el motivo del fallo."""
    if len(ruta) >= 260:
        return "ruta demasiado larga para la Papelera (no se ha borrado)"
    origen = ctypes.create_unicode_buffer(ruta + "\0")     # la API exige doble nulo final
    op = OperacionShell(funcion=3, origen=ctypes.addressof(origen), flags=FLAGS_PAPELERA)   # 3 = FO_DELETE
    com = ctypes.windll.ole32.CoInitializeEx(None, 2)
    try:
        codigo = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    finally:
        if com >= 0:
            ctypes.windll.ole32.CoUninitialize()
    if op.abortado:
        return "cancelado, el archivo se conserva"
    if codigo or os.path.lexists(ruta):
        return "no se pudo enviar a la Papelera"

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
    usa_com = any(x["modo"] == "papelera" for x in elegidos)
    com = ctypes.windll.ole32.CoInitializeEx(None, 2) if usa_com else -1
    try:
        for x in elegidos:
            ruta = x["ruta"]
            try:
                if os.path.normcase(os.path.abspath(ruta)) in scanner.PROPIAS:
                    raise OSError("archivo protegido de la aplicación")
                if os.lstat(ruta).st_file_attributes & scanner.OCULTOS:
                    raise OSError("es un enlace o está en la nube")
                if x["modo"] == "papelera":
                    motivo = a_papelera(ruta)
                    if motivo:
                        fallos.append(f"{ruta}: {motivo}")
                        continue
                    reciclado += x["tam"]
                else:
                    try:
                        os.remove(ruta)
                    except PermissionError:
                        os.chmod(ruta, stat.S_IWRITE)
                        os.remove(ruta)
                    liberado += x["tam"]
                hechos.append(ruta)
                scanner.quitar_item(x["id"])
            except PermissionError:
                motivo = "En uso por Windows Explorer" if "thumbcache_" in ruta.lower() else "En uso o sin permisos"
                fallos.append(f"{ruta}: {motivo}")
            except OSError as e:
                fallos.append(f"{ruta}: {e.strerror or e}")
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
    if not os.path.lexists(ruta):
        raise RuntimeError("El archivo ya no existe")
    subprocess.Popen(f'explorer /select,"{ruta}"')