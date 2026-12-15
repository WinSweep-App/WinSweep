import ctypes, platform, shutil, sys, winreg
from ctypes import wintypes

def reg(ruta, nombre):
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, ruta) as k:
            return str(winreg.QueryValueEx(k, nombre)[0]).strip()
    except OSError:
        return ""

class Memoria(ctypes.Structure):
    _fields_ = [("largo", wintypes.DWORD), ("carga", wintypes.DWORD)] + [
        (n, ctypes.c_ulonglong) for n in ("total", "libre", "a", "b", "c", "d", "e")]

def discos():
    k32, buf, res = ctypes.windll.kernel32, ctypes.create_unicode_buffer(512), []
    largo = k32.GetLogicalDriveStringsW(511, buf)
    for unidad in buf[:largo].split("\0"):
        if unidad and k32.GetDriveTypeW(unidad) == 3:
            try:
                u = shutil.disk_usage(unidad)
                res.append({"letra": unidad[:2], "total": u.total, "libre": u.free})
            except OSError:
                pass
    return res

def obtener():
    m = Memoria(largo=ctypes.sizeof(Memoria))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    tick = ctypes.windll.kernel32.GetTickCount64
    tick.restype = ctypes.c_ulonglong
    build = sys.getwindowsversion().build
    clase = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
    gpus = {reg(f"{clase}\\{i:04}", "DriverDesc") for i in range(8)} - {""}
    nombre_os = "Windows 11" if build >= 22000 else "Windows " + platform.release()
    return {"equipo": platform.node(), "os": f"{nombre_os} (build {build})",
            "cpu": reg(r"HARDWARE\DESCRIPTION\System\CentralProcessor\0", "ProcessorNameString"),
            "gpu": ", ".join(sorted(gpus)), "ram": m.total, "ram_usada": m.total - m.libre,
            "horas": round(tick() / 3600000, 1), "discos": discos(),
            "admin": bool(ctypes.windll.shell32.IsUserAnAdmin())}
