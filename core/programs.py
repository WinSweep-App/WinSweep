import base64, codecs, ctypes, json, os, re, subprocess, threading, uuid, winreg
from . import scanner

CACHE = {}
INVENTARIO = None
CERROJO = threading.Lock()
CARGANDO = threading.Lock()
# nombres de accesos directos demasiado comunes para atribuirlos a un programa
GENERICOS = {"help", "ayuda", "update", "updater", "launcher", "readme", "manual", "website", "settings",
             "config", "support", "install", "installer", "windows", "microsoft", "application"}

def ps(guion):
    orden = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + guion
    b64 = base64.b64encode(orden.encode("utf-16le")).decode("ascii")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-EncodedCommand", b64], capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=30, creationflags=0x08000000)
        texto = r.stdout.decode("utf-8-sig").strip()
        if r.returncode and not texto:
            raise OSError(f"código de salida {r.returncode}")
        return json.loads(texto or "{}")
    except subprocess.TimeoutExpired:
        scanner.log("WARN", "PowerShell tardó más de 30 s: el inventario puede estar incompleto")
    except (OSError, ValueError) as e:
        scanner.log("WARN", f"PowerShell falló ({e}): el inventario puede estar incompleto")
    return {}

def consultar_ps(atajos):
    b_atajos = base64.b64encode(json.dumps(sorted(atajos)).encode("utf-8")).decode("ascii") if atajos else ""
    guion = (
        "$t=@();"
        f"$b='{b_atajos}';"
        "if($b){"
        "$a=[System.Collections.Generic.HashSet[string]]::new("
        "[string[]]([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($b))|ConvertFrom-Json),"
        "[StringComparer]::OrdinalIgnoreCase);"
        "$w=New-Object -ComObject WScript.Shell;"
        "$t=@(Get-ChildItem \"$env:APPDATA\\Microsoft\\Windows\\Start Menu\",\"$env:ProgramData\\Microsoft\\Windows\\Start Menu\","
        "([Environment]::GetFolderPath('Desktop')),([Environment]::GetFolderPath('CommonDesktopDirectory')) -Filter *.lnk -Recurse -ErrorAction SilentlyContinue | "
        "Where-Object { $a.Contains($_.BaseName) } | "
        "ForEach-Object { $w.CreateShortcut($_.FullName).TargetPath } | Where-Object { $_ })"
        "};"
        "$n=@{}; Get-StartApps | ForEach-Object { $n[($_.AppID -split '!')[0]]=$_.Name };"
        "$s=@(Get-AppxPackage | Where-Object { -not $_.IsFramework -and -not $_.NonRemovable -and $n[$_.PackageFamilyName] } | "
        "ForEach-Object { @{n=$n[$_.PackageFamilyName];v=\"$($_.Version)\";f=$_.PackageFamilyName} });"
        "@{t=$t;s=$s} | ConvertTo-Json -Compress -Depth 4"
    )
    datos = ps(guion)
    if not isinstance(datos, dict):
        return [], []
    destinos = datos.get("t") or []
    tienda = datos.get("s") or []
    return (destinos if isinstance(destinos, list) else [destinos]), (tienda if isinstance(tienda, list) else [tienda])

def valores(k):
    return [winreg.EnumValue(k, i)[:2] for i in range(winreg.QueryInfoKey(k)[1])]

def ejecutado(dato):
    """Descarta entradas de UserAssist que existen pero no registran ningún uso."""
    if not isinstance(dato, bytes) or len(dato) < 68:
        return True
    return any(dato[4:12]) or any(dato[60:68])     # contadores o fecha de última ejecución

def usos_registro():
    rutas, atajos = set(), set()
    base = r"Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist"
    for guid in ("{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}", "{F4E57C4B-2036-45F0-A9AB-443BCFE33D9F}"):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, f"{base}\\{guid}\\Count") as k:
                for nombre, dato in valores(k):
                    if not ejecutado(dato):
                        continue
                    ruta = codecs.decode(nombre, "rot13").lower()
                    for g, var in (("{6d809377-6af0-444b-8957-a3773f02200e}", "ProgramW6432"),
                                   ("{7c5a40ef-a0fb-4bfc-874a-c0f2e0b9fa8e}", "ProgramFiles(x86)"),
                                   ("{905e63b6-c1bf-494e-b29c-65b732d3d21a}", "ProgramFiles"),
                                   ("{f1b32785-6fba-4fcf-9d55-7b8e7f157091}", "LOCALAPPDATA")):
                        ruta = ruta.replace(g, os.environ.get(var, "").lower())
                    # UserProgramFiles es la subcarpeta Programs de LOCALAPPDATA
                    ruta = ruta.replace("{5cd7aee2-2219-4a67-b85d-6c9ce15660cb}",
                                        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs").lower())
                    if ruta.endswith(".lnk"):
                        atajos.add(os.path.basename(ruta)[:-4])
                    else:
                        rutas.add(ruta)
        except OSError:
            pass
    return rutas, atajos

def leer_programa(clave, nombre_clave, rutas, nombres, raices):
    with winreg.OpenKey(clave, nombre_clave) as p:
        d = dict(valores(p))
    nombre = str(d.get("DisplayName") or "").strip()
    if not nombre or str(d.get("SystemComponent")) == "1":
        return None
    sitio = str(d.get("InstallLocation") or "").strip('" \\').lower()
    usado = bool(len(sitio) > 2 and sitio not in raices and any(r.startswith(sitio + "\\") for r in rutas)) or any(
        re.search(rf"\b{re.escape(n)}\b", nombre.lower()) for n in nombres)
    try:
        tam = max(0, int(d.get("EstimatedSize") or 0)) * 1024
    except (TypeError, ValueError):
        tam = 0
    return {"nombre": nombre, "version": str(d.get("DisplayVersion") or ""),
            "editor": str(d.get("Publisher") or ""), "fecha": str(d.get("InstallDate") or ""),
            "tam": tam, "origen": "Win32", "estado": "Usado" if usado else "Sin registro",
            "orden": str(d.get("UninstallString") or d.get("QuietUninstallString") or "")}

def listar(forzar=False):
    global INVENTARIO
    with CERROJO:
        if INVENTARIO is not None and not forzar:
            return [dict(p) for p in INVENTARIO]
    with CARGANDO:
        with CERROJO:
            if INVENTARIO is not None and not forzar:
                return [dict(p) for p in INVENTARIO]
        rutas, atajos = usos_registro()
        destinos, tienda = consultar_ps(atajos)
        rutas |= {str(t).lower() for t in destinos if t}
        nombres = atajos | {os.path.splitext(os.path.basename(r))[0] for r in rutas}
        nombres = {n for n in nombres if len(n) > 3 and n not in GENERICOS
                   and not n.startswith(("uninstall", "desinstalar", "setup"))}
        apps = {}
        # carpetas comunes: si un programa las declara como propias, no prueban que se haya usado
        raices = {os.environ.get(v, "").rstrip("\\").lower() for v in
                  ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "LOCALAPPDATA", "APPDATA",
                   "ProgramData", "WINDIR", "SystemDrive", "USERPROFILE")}
        sub = r"Microsoft\Windows\CurrentVersion\Uninstall"
        for hive, base in ((winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\"),
                           (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\WOW6432Node\\"),
                           (winreg.HKEY_CURRENT_USER, "Software\\")):
            try:
                with winreg.OpenKey(hive, base + sub) as k:
                    for i in range(winreg.QueryInfoKey(k)[0]):
                        try:                        # una subclave ilegible no corta el resto
                            app = leer_programa(k, winreg.EnumKey(k, i), rutas, nombres, raices)
                        except OSError:
                            continue
                        if app:
                            apps[(app["nombre"].lower(), app["version"])] = app
            except OSError:
                pass
        for a in tienda:
            if not isinstance(a, dict):
                continue
            fam, nom = a.get("f"), a.get("n")
            if not fam or not nom:
                continue
            usado = any(r.startswith(fam.lower() + "!") for r in rutas)
            apps["store:" + fam] = {"nombre": nom, "version": str(a.get("v") or ""), "editor": "", "fecha": "", "tam": 0,
                                    "origen": "Microsoft Store", "estado": "Usado" if usado else "Sin registro",
                                    "orden": "ms-settings:appsfeatures"}
        res, nuevo_cache = [], {}
        for p in apps.values():
            ident = uuid.uuid4().hex     # una lista antigua no puede apuntar a otro programa
            orden = p.pop("orden")
            nuevo_cache[ident] = orden
            res.append({**p, "id": ident, "desinstalable": bool(orden)})
        with CERROJO:
            CACHE.clear()
            CACHE.update(nuevo_cache)
            INVENTARIO = [dict(x) for x in res]
        return res

def desinstalar(ident):
    with CERROJO:
        orden_raw = CACHE.get(ident)
    if not orden_raw:
        raise RuntimeError("Actualiza la lista de programas")
    orden = os.path.expandvars(orden_raw).strip()
    if orden.startswith("ms-settings:"):
        return os.startfile(orden)
    orden = re.sub(r'(?i)(msiexec(?:\.exe)?"?\s+)/I\s*(?=\{)', r"\1/X", orden)
    m = re.match(r'^"([^"]+)"(.*)$', orden) or re.match(r"(?i)^(.*?\.(?:exe|cmd|bat))(?=\s|$)(.*)$", orden)
    exe, args = (m.group(1), m.group(2).strip()) if m else ("cmd.exe", f'/s /c "{orden}"')
    lanzar = ctypes.windll.shell32.ShellExecuteW
    codigo = lanzar(None, None, exe, args, None, 1)
    if codigo == 5:
        codigo = lanzar(None, "runas", exe, args, None, 1)
    if codigo <= 32:
        raise RuntimeError("No se pudo abrir el desinstalador")