import collections, glob, hashlib, math, os, sys, threading, time, uuid, winreg

E = os.environ
L, R, W = E["LOCALAPPDATA"], E["APPDATA"], E["WINDIR"]
OCULTOS = 0x400 | 0x1000 | 0x40000 | 0x400000   # enlaces y archivos en la nube
ITEMS, ESTADO = {}, {"activo": False, "revisados": 0, "ruta": "", "pct": 0, "estado": "Sin escanear"}
parar = threading.Event()
CERROJO = threading.Lock()
LOGS = collections.deque(maxlen=30)

def rutas_propias():
    """Archivos de la propia aplicación: nunca se listan ni se borran."""
    if getattr(sys, "frozen", False):
        rutas = [sys.executable, sys._MEIPASS]     # WinSweep.exe y _internal
    else:
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        rutas = [os.path.join(raiz, n) for n in ("winsweep.py", "core", "web", "build.bat")]
    return {os.path.normcase(os.path.abspath(r)) for r in rutas}

PROPIAS = rutas_propias()

def entero(valor, defecto, minimo=0):
    try:
        return max(minimo, int(float(valor)))
    except (TypeError, ValueError, OverflowError):
        return defecto

def flotante(valor, defecto=0.0, minimo=0.0):
    try:
        v = float(valor)
        return max(minimo, v) if math.isfinite(v) else defecto
    except (TypeError, ValueError):
        return defecto

def log(nivel, texto):
    with CERROJO:
        LOGS.append({"h": time.strftime("%H:%M:%S"), "n": nivel, "t": texto})

def poner(**cambios):
    with CERROJO:
        ESTADO.update(cambios)

def obtener_items():
    with CERROJO:
        return list(ITEMS.values())

def quitar_item(ident):
    with CERROJO:
        ITEMS.pop(ident, None)

def progreso():
    with CERROJO:
        return {**ESTADO, "logs": list(LOGS)}

log("INFO", "WinSweep listo")

def carpeta(nombre, defecto):
    try:
        clave = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, clave) as k:
            return os.path.expandvars(winreg.QueryValueEx(k, nombre)[0])
    except OSError:
        return os.path.join(E["USERPROFILE"], defecto)

DESCARGAS = carpeta("{374DE290-123F-4565-9164-39C4925E467B}", "Downloads")

def g(base, *patrones):
    return [r for p in patrones for r in glob.glob(os.path.join(glob.escape(base), p))]

def categorias():
    cache = ("Cache", "Code Cache", "GPUCache")
    nav = []
    for n in (r"Google\Chrome\User Data\*", r"Microsoft\Edge\User Data\*",
              r"BraveSoftware\Brave-Browser\User Data\*", r"Opera Software\*", r"Opera Software\*\Default"):
        nav += g(L, *[f"{n}\\{c}" for c in cache])
    nav += g(L, r"Mozilla\Firefox\Profiles\*\cache2")
    apps = g(R, *[f"discord\\{c}" for c in cache], r"Microsoft\Teams\Cache") + g(
        L, r"Spotify\Storage", r"Packages\MSTeams_*\LocalCache\Microsoft\MSTeams\EBWebView\*\Cache")
    shaders = g(L, r"D3DSCache", r"NVIDIA\DXCache", r"NVIDIA\GLCache",
                r"AMD\DxCache", r"AMD\GLCache", r"AMD\DxcCache", r"Intel\ShaderCache")
    dev = g(L, r"pip\Cache", r"uv\cache", r"npm-cache") + g(R, r"npm-cache")
    wer = os.path.join(E["PROGRAMDATA"], r"Microsoft\Windows\WER")
    docs = [carpeta("Personal", "Documents"), carpeta("Desktop", "Desktop"), DESCARGAS]
    # id: (título, carpetas, extensiones o prefijo, modo)
    return {
        "temp": ("Temporales", [E["TEMP"], os.path.join(W, "Temp")], None, "permanente"),
        "miniaturas": ("Caché de miniaturas", [os.path.join(L, r"Microsoft\Windows\Explorer")], None, "permanente"),
        "errores": ("Informes de errores", [os.path.join(L, "CrashDumps"), wer], None, "permanente"),
        "navegadores": ("Navegadores", nav, None, "permanente"),
        "apps": ("Discord, Spotify y Teams", apps, None, "permanente"),
        "shaders": ("Caché de shaders", shaders, None, "permanente"),
        "dev": ("Cachés de desarrollo", dev, None, "permanente"),
        "wupdate": ("Descargas de Windows Update", [os.path.join(W, r"SoftwareDistribution\Download")], None, "permanente"),
        "prefetch": ("Prefetch (solo informativo)", [os.path.join(W, "Prefetch")], None, "info"),
        "instaladores": ("Instaladores antiguos", [DESCARGAS],
                         (".exe", ".msi", ".msix", ".zip", ".rar", ".7z", ".iso"), "papelera"),
        "sin_uso": ("Archivos sin uso probable", docs, None, "papelera"),
    }

def recorrer(raiz):
    pila = [raiz]
    while pila and not parar.is_set():
        try:
            with os.scandir(pila.pop()) as it:
                for f in it:
                    try:
                        st = f.stat(follow_symlinks=False)
                        if st.st_file_attributes & OCULTOS or os.path.normcase(f.path) in PROPIAS:
                            continue
                        if not f.is_dir(follow_symlinks=False):
                            yield f, st
                        elif not os.path.isdir(os.path.join(f.path, ".git")):
                            pila.append(f.path)
                    except OSError:
                        pass
        except PermissionError as e:
            log("WARN", f"Sin acceso: {e.filename}")
        except OSError:
            pass

def hash_archivo(ruta, completo=False):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        if not completo:
            h.update(f.read(65536))
            f.seek(0, os.SEEK_END)
            if f.tell() > 65536:
                f.seek(-65536, os.SEEK_END)
                h.update(f.read(65536))
            return h.digest()
        while not parar.is_set() and (bloque := f.read(1048576)):
            h.update(bloque)
    return None if parar.is_set() else h.digest()

def marcar_duplicados():
    with CERROJO:
        candidatos = [(x["id"], x["ruta"], x["tam"]) for x in ITEMS.values()
                      if x["modo"] == "papelera" and x["tam"] > 1 << 20]
    por_tam = collections.defaultdict(list)
    for ident, ruta, tam in candidatos:
        por_tam[tam].append((ident, ruta))
    grupos = [g for g in por_tam.values() if len(g) > 1]
    if not grupos:
        return
    poner(estado="Comprobando duplicados")
    duplicados = set()
    for grupo in grupos:
        if parar.is_set():
            return
        por_rapido = collections.defaultdict(list)
        for ident, ruta in grupo:
            if parar.is_set():
                return
            try:
                por_rapido[hash_archivo(ruta, False)].append((ident, ruta))
            except OSError:
                pass
        for subgrupo in por_rapido.values():
            if len(subgrupo) < 2:
                continue
            por_completo = collections.defaultdict(list)
            for ident, ruta in subgrupo:
                if parar.is_set():
                    return
                try:
                    digest = hash_archivo(ruta, True)
                    if digest:
                        por_completo[digest].append(ident)
                except OSError:
                    pass
            for ids_iguales in por_completo.values():
                if len(ids_iguales) > 1:
                    duplicados.update(ids_iguales)
    if duplicados:
        with CERROJO:
            for ident in duplicados:
                if ident in ITEMS:
                    ITEMS[ident]["marcas"].append("Duplicado exacto")

def escanear(cfg):
    try:
        dias, dias_temp = entero(cfg.get("dias"), 180, 1), entero(cfg.get("dias_temp"), 1)
        try:
            recientes = {n[:-4].lower() for n in os.listdir(os.path.join(R, r"Microsoft\Windows\Recent"))
                         if n.lower().endswith(".lnk")}
        except OSError:
            recientes = set()
            log("WARN", "No se pudo leer la lista de archivos recientes")
        cats, ahora, vistos = categorias(), time.time(), set()
        contador = 0
        for i, (cat, (_, raices, exts, modo)) in enumerate(cats.items()):
            if parar.is_set():
                break
            poner(pct=int(100 * i / len(cats)), estado=cats[cat][0])
            log("SCAN", cats[cat][0])
            for raiz in raices:
                for f, st in recorrer(raiz):
                    contador += 1
                    if contador % 100 == 0:
                        poner(revisados=contador, ruta=f.path)
                    nombre = f.name.lower()
                    edad = int((ahora - max(st.st_mtime, st.st_ctime)) / 86400)
                    if f.path.lower() in vistos or (exts and not nombre.endswith(exts)):
                        continue
                    if cat == "miniaturas" and not (nombre.startswith("thumbcache_") and nombre.endswith(".db")):
                        continue
                    if (cat == "temp" and edad < dias_temp) or (modo == "papelera" and edad < dias):
                        continue
                    if cat == "sin_uso" and (nombre in recientes or nombre.endswith((".ini", ".lnk"))):
                        continue
                    if cat == "sin_uso" and st.st_file_attributes & (0x2 | 0x4):   # oculto o de sistema
                        continue
                    vistos.add(f.path.lower())
                    marcas = []
                    if modo == "papelera" and os.path.exists(f.path + ":Zone.Identifier"):
                        marcas.append("Descargado")
                    ident = uuid.uuid4().hex     # no se repite entre escaneos
                    with CERROJO:
                        ITEMS[ident] = {"id": ident, "cat": cat, "modo": modo, "ruta": f.path,
                                         "tam": st.st_size, "dias": edad, "marcas": marcas}
            if parar.is_set():
                break
            poner(revisados=contador)
            log("OK", f'{cats[cat][0]}: {sum(x["cat"] == cat for x in obtener_items())} archivos')
        if not parar.is_set():
            marcar_duplicados()
        poner(pct=100, estado="Cancelado" if parar.is_set() else "Completado")
    except Exception as e:
        poner(estado=f"Error: {e}")
        log("WARN", str(e))
    finally:
        poner(activo=False)

def iniciar(cfg):
    with CERROJO:                        # comprobar y marcar en un solo paso
        nuevo = not ESTADO["activo"]
        if nuevo:
            parar.clear()
            ITEMS.clear()
            ESTADO.update(activo=True, revisados=0, pct=0, ruta="", estado="Preparando")
    if nuevo:
        threading.Thread(target=escanear, args=(cfg,), daemon=True).start()
    return progreso()

def cancelar():
    parar.set()
    return progreso()

def resultados(f):
    todos = obtener_items()
    resumen = [{"id": c, "titulo": v[0], "modo": v[3],
                "cantidad": sum(x["cat"] == c for x in todos),
                "tam": sum(x["tam"] for x in todos if x["cat"] == c)} for c, v in categorias().items()]
    if f.get("resumen"):
        return {"resumen": resumen}
    texto = str(f.get("texto") or "").lower()
    ext = str(f.get("ext") or "").lower().lstrip(".")
    minimo, dias = flotante(f.get("min_mb")) * 1048576, entero(f.get("dias"), 0)
    lista = [x for x in todos if (not f.get("cat") or x["cat"] == f["cat"])
             and texto in x["ruta"].lower() and (not ext or x["ruta"].lower().endswith("." + ext))
             and x["tam"] >= minimo and x["dias"] >= dias]
    lista.sort(key=lambda x: x["dias" if f.get("orden") == "dias" else "tam"], reverse=True)
    return {"resumen": resumen, "total": len(lista), "items": lista[:500]}