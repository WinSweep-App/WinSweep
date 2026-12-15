import codecs, ctypes, json, os, re, subprocess, winreg

CACHE = {}

def ps(guion):
    orden = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + guion + " | ConvertTo-Json -Compress"
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", orden], capture_output=True,
                           stdin=subprocess.DEVNULL, timeout=30, creationflags=0x08000000)
        datos = json.loads(r.stdout.decode("utf-8-sig") or "[]")
        return datos if isinstance(datos, list) else [datos]
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return []

def valores(k):
    return [winreg.EnumValue(k, i)[:2] for i in range(winreg.QueryInfoKey(k)[1])]

def usos():
    rutas, atajos = set(), set()
    base = r"Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist"
    for guid in ("{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}", "{F4E57C4B-2036-45F0-A9AB-443BCFE33D9F}"):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, f"{base}\\{guid}\\Count") as k:
                for nombre, _ in valores(k):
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
    # destinos reales de los accesos directos usados
    enlaces = ps("$w=New-Object -ComObject WScript.Shell; Get-ChildItem "
                 "\"$env:APPDATA\\Microsoft\\Windows\\Start Menu\",\"$env:ProgramData\\Microsoft\\Windows\\Start Menu\","
                 "([Environment]::GetFolderPath('Desktop')) -Filter *.lnk -Recurse -ErrorAction SilentlyContinue | "
                 "ForEach-Object { @{n=$_.BaseName;t=$w.CreateShortcut($_.FullName).TargetPath} }")
    rutas |= {e["t"].lower() for e in enlaces if e.get("t") and e["n"].lower() in atajos}
    nombres = atajos | {os.path.splitext(os.path.basename(r))[0] for r in rutas}
    return rutas, {n for n in nombres if len(n) > 3 and not n.startswith(("uninstall", "desinstalar", "setup"))}

def listar():
    rutas, nombres = usos()
    apps = {}
    sub = r"Microsoft\Windows\CurrentVersion\Uninstall"
    for hive, base in ((winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\"),
                       (winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\WOW6432Node\\"),
                       (winreg.HKEY_CURRENT_USER, "Software\\")):
        try:
            with winreg.OpenKey(hive, base + sub) as k:
                for i in range(winreg.QueryInfoKey(k)[0]):
                    with winreg.OpenKey(k, winreg.EnumKey(k, i)) as p:
                        d = dict(valores(p))
                    nombre = d.get("DisplayName")
                    if not nombre or d.get("SystemComponent") == 1:
                        continue
                    sitio = str(d.get("InstallLocation", "")).strip('" \\').lower()
                    usado = bool(sitio and any(r.startswith(sitio + "\\") for r in rutas)) or any(
                        re.search(rf"\b{re.escape(n)}\b", nombre.lower()) for n in nombres)
                    apps[nombre] = {
                        "nombre": nombre, "version": str(d.get("DisplayVersion") or ""),
                        "editor": str(d.get("Publisher") or ""), "fecha": str(d.get("InstallDate") or ""),
                        "tam": int(d.get("EstimatedSize", 0)) * 1024, "origen": "Win32",
                        "estado": "Usado" if usado else "Sin registro",
                        "orden": d.get("UninstallString") or d.get("QuietUninstallString") or ""}
        except OSError:
            pass
    tienda = ps("$n=@{}; Get-StartApps | ForEach-Object { $n[($_.AppID -split '!')[0]]=$_.Name }; "
                "Get-AppxPackage | Where-Object { -not $_.IsFramework -and -not $_.NonRemovable -and $n[$_.PackageFamilyName] } | "
                "ForEach-Object { @{n=$n[$_.PackageFamilyName];v=\"$($_.Version)\";f=$_.PackageFamilyName} }")
    for a in tienda:
        usado = any(r.startswith(a["f"].lower() + "!") for r in rutas)
        apps["store:" + a["f"]] = {"nombre": a["n"], "version": a["v"], "editor": "", "fecha": "", "tam": 0,
                                   "origen": "Microsoft Store", "estado": "Usado" if usado else "Sin registro",
                                   "orden": "ms-settings:appsfeatures"}
    CACHE.clear()
    res = []
    for i, p in enumerate(apps.values()):
        CACHE[str(i)] = p.pop("orden")
        res.append({**p, "id": str(i), "desinstalable": bool(CACHE[str(i)])})
    return res

def desinstalar(ident):
    if not CACHE.get(ident):
        raise RuntimeError("Actualiza la lista de programas")
    orden = os.path.expandvars(CACHE[ident]).strip()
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
