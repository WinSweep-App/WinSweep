import ctypes, json, os, stat, subprocess, tempfile, time
from ctypes import wintypes
from . import scanner

DATOS = os.path.join(os.environ["LOCALAPPDATA"], "WinSweep")
HISTORIAL = os.path.join(DATOS, "historial.json")
SIN_VENTANA = 0x08000000

def navegadores_abiertos():
    salida = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True,
                            errors="ignore", stdin=subprocess.DEVNULL, creationflags=SIN_VENTANA).stdout.lower()
    nombres = ("chrome", "msedge", "firefox", "brave", "opera", "discord", "spotify", "ms-teams")
    return [n for n in nombres if f'"{n}.exe"' in salida]

def a_papelera(rutas):
    guion = ("Add-Type -AssemblyName Microsoft.VisualBasic; "
             "Get-Content -LiteralPath $env:LP_LISTA -Encoding UTF8 | ForEach-Object { try { "
             "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($_,'OnlyErrorDialogs','SendToRecycleBin') "
             "} catch {} }")
    with tempfile.NamedTemporaryFile("w", encoding="utf-8-sig", delete=False) as f:
        f.write("\n".join(rutas))
    try:
        subprocess.run(["powershell", "-NoProfile", "-Command", guion], env={**os.environ, "LP_LISTA": f.name},
                       stdin=subprocess.DEVNULL, capture_output=True, creationflags=SIN_VENTANA)
    finally:
        os.remove(f.name)

def historial():
    try:
        with open(HISTORIAL, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []

def limpiar(d):
    if scanner.progreso()["activo"]:
        raise RuntimeError("Espera a que termine el escaneo")
    ids, cats = set(d.get("ids", [])), set(d.get("cats", []))
    elegidos = [x for x in scanner.obtener_items()
                if x["modo"] != "info" and (x["id"] in ids or (x["cat"] in cats and x["modo"] == "permanente"))]
    hechos, fallos, liberado, reciclado, lote = [], [], 0, 0, []
    for x in elegidos:
        ruta = x["ruta"]
        try:
            if os.lstat(ruta).st_file_attributes & scanner.OCULTOS:
                raise OSError("es un enlace o está en la nube")
            if x["modo"] == "papelera":
                lote.append(x)
                continue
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
    if lote:
        a_papelera([x["ruta"] for x in lote])
        for x in lote:
            if os.path.exists(x["ruta"]):
                fallos.append(f"{x['ruta']}: no se pudo enviar a la Papelera")
            else:
                reciclado += x["tam"]
                hechos.append(x["ruta"])
                scanner.quitar_item(x["id"])
    for fallo in fallos[-10:]:
        scanner.log("WARN", fallo)
    scanner.log("OK", f"Limpieza terminada: {len(hechos)} archivos, {len(fallos)} fallos")
    registro = {"fecha": time.strftime("%d/%m/%Y %H:%M"), "cantidad": len(hechos), "liberado": liberado,
                "reciclado": reciclado, "archivos": hechos[:500], "fallos": fallos[:200]}
    os.makedirs(DATOS, exist_ok=True)
    with open(HISTORIAL, "w", encoding="utf-8") as f:
        json.dump(([registro] + historial())[:50], f)
    return registro

class Papelera(ctypes.Structure):
    _fields_ = [("largo", wintypes.DWORD), ("tam", ctypes.c_longlong), ("num", ctypes.c_longlong)]

def papelera(vaciar=False):
    shell = ctypes.windll.shell32
    if vaciar:
        shell.SHEmptyRecycleBinW(None, None, 7)
    info = Papelera(largo=ctypes.sizeof(Papelera))
    shell.SHQueryRecycleBinW(None, ctypes.byref(info))
    return {"tam": info.tam, "num": info.num}

def abrir(ident):
    item = next((x for x in scanner.obtener_items() if x["id"] == ident), None)
    if not item:
        raise RuntimeError("La lista ha cambiado: vuelve a escanear")
    ruta = item["ruta"]
    if not os.path.exists(ruta):
        raise RuntimeError("El archivo ya no existe")
    subprocess.Popen(f'explorer /select,"{ruta}"')
