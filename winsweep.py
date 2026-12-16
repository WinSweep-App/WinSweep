import ctypes, json, logging, os, secrets, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from logging.handlers import RotatingFileHandler
from urllib.parse import urlparse, parse_qs

def error_fatal(texto):
    ctypes.windll.user32.MessageBoxW(None, texto, "WinSweep", 0x10)

try:
    from core import system_info, scanner, cleaner, programs
except Exception as e:
    error_fatal(f"No se pudo arrancar: {e}")
    raise

WEB = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "web")
TOKEN = secrets.token_urlsafe(24)
ESTATICOS = {"/": ("index.html", "text/html"), "/styles.css": ("styles.css", "text/css"),
             "/app.js": ("app.js", "text/javascript")}
latido = time.time() + 60          # margen para que abra el navegador
ocupado = 0
cerrojo = threading.Lock()

def crear_log():
    registro = logging.getLogger("winsweep")
    registro.setLevel(logging.INFO)
    try:
        carpeta = os.path.join(os.environ["LOCALAPPDATA"], "WinSweep")
        os.makedirs(carpeta, exist_ok=True)
        salida = RotatingFileHandler(os.path.join(carpeta, "winsweep.log"), maxBytes=512 * 1024,
                                     backupCount=1, encoding="utf-8", errors="backslashreplace")
        salida.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    except (OSError, KeyError):
        salida = logging.NullHandler()      # sin log, pero la app sigue funcionando
    registro.addHandler(salida)
    return registro

LOG = crear_log()
log_en_pantalla = scanner.log

def log_con_archivo(nivel, texto):          # los avisos de la consola también van al archivo
    log_en_pantalla(nivel, texto)
    if nivel == "WARN":
        LOG.warning(texto)

scanner.log = log_con_archivo

RUTAS = {
    "/info": lambda d: system_info.obtener(),
    "/escanear": lambda d: scanner.iniciar(d),
    "/progreso": lambda d: scanner.progreso(),
    "/cancelar": lambda d: scanner.cancelar(),
    "/resultados": lambda d: scanner.resultados(d),
    "/comprobar": lambda d: cleaner.navegadores_abiertos(d.get("cats")),
    "/limpiar": lambda d: cleaner.limpiar(d),
    "/papelera": lambda d: cleaner.papelera(d.get("vaciar", False)),
    "/historial": lambda d: cleaner.historial(),
    "/abrir-ubicacion": lambda d: cleaner.abrir(d.get("id")),
    "/programas": lambda d: programs.listar(bool(d.get("forzar"))),
    "/desinstalar": lambda d: programs.desinstalar(d.get("id")),
    "/ajustes-apps": lambda d: os.startfile("ms-settings:appsfeatures"),
}

FAVICON = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#3b82f6"/><path d="M22 6l-8 11M9 17l10 6-4 4-10-6z" fill="none" stroke="#fff" stroke-width="2"/></svg>'

def cuenta_actual():
    buf, largo = ctypes.create_unicode_buffer(512), ctypes.c_ulong(512)
    ok = ctypes.windll.secur32.GetUserNameExW(2, buf, ctypes.byref(largo))     # DOMINIO\\usuario
    return buf.value if ok & 0xFF else ""

def elevar():
    args = [] if getattr(sys, "frozen", False) else [f'"{os.path.abspath(__file__)}"']
    args.append(f'"--de={cuenta_actual()}"')
    return ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(args), None, 1) > 32

def confirmar_cuenta():
    """Si se elevó con otra cuenta, avisa: se analizarían los archivos de esa cuenta."""
    origen = next((a[5:] for a in sys.argv[1:] if a.startswith("--de=")), "")
    actual = cuenta_actual()
    if not origen or not actual or origen.lower() == actual.lower():
        return True
    texto = (f"WinSweep se ha abierto como {actual}, no como {origen}.\n\n"
             "Los temporales, cachés, documentos, programas e historial que verás son los de "
             f"{actual}.\n\n¿Continuar de todas formas?")
    # Sí/No, icono de aviso, "No" por defecto, en primer plano
    return ctypes.windll.user32.MessageBoxW(None, texto, "WinSweep", 0x4 | 0x30 | 0x100 | 0x10000) == 6

class Servidor(ThreadingHTTPServer):
    def handle_error(self, request, client_address):      # sin consola, se anota en el log
        if not isinstance(sys.exc_info()[1], ConnectionError):
            LOG.warning("Error en una conexión", exc_info=True)

class Web(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def drenar(self, limite=65536):
        try:
            largo = int(self.headers.get("Content-Length") or 0)
            if 0 < largo <= limite:
                self.rfile.read(largo)
        except (ValueError, OSError):
            pass

    def enviar(self, cuerpo, tipo="application/json", codigo=200):
        datos = cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(datos)

    def host_ok(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/favicon.ico" and self.host_ok():
            return self.enviar(FAVICON, "image/svg+xml")
        sin_token = u.path == "/" and parse_qs(u.query).get("t") != [TOKEN]
        if not self.host_ok() or u.path not in ESTATICOS or sin_token:
            return self.enviar({}, codigo=403)
        nombre, tipo = ESTATICOS[u.path]
        with open(os.path.join(WEB, nombre), "rb") as f:
            self.enviar(f.read(), tipo)

    def do_POST(self):
        global latido, ocupado
        if not self.host_ok() or self.headers.get("X-Token") != TOKEN:
            self.drenar()
            return self.enviar({}, codigo=403)
        latido = time.time()
        if self.path == "/heartbeat":
            self.drenar()
            return self.enviar({})
        if self.path == "/admin":
            self.drenar()
            if cleaner.OCUPADO.locked():      # reiniciar cortaría la limpieza a medias
                return self.enviar({"error": "Espera a que termine la limpieza"}, codigo=409)
            if not elevar():
                return self.enviar({"error": "No se concedieron los permisos"}, codigo=403)
            scanner.cancelar()
            self.enviar({})
            return threading.Thread(target=self.server.shutdown).start()
        if self.path not in RUTAS:
            self.drenar()
            return self.enviar({}, codigo=404)
        try:
            largo = max(0, int(self.headers.get("Content-Length") or 0))
            datos = json.loads(self.rfile.read(largo) or b"{}")
            if not isinstance(datos, dict):
                raise ValueError("Se esperaba un objeto JSON")
        except (ValueError, UnicodeDecodeError) as e:
            return self.enviar({"error": f"Petición inválida: {e}"}, codigo=400)
        with cerrojo:
            ocupado += 1
        try:
            self.enviar(RUTAS[self.path](datos))
        except Exception as e:
            LOG.error("Fallo en %s", self.path, exc_info=True)
            self.enviar({"error": str(e)}, codigo=500)
        finally:
            with cerrojo:
                ocupado -= 1
            latido = time.time()

def vigilar(servidor):
    global latido
    anterior = time.time()
    while ocupado or time.time() - latido < 60:
        time.sleep(1)
        ahora = time.time()
        if ahora - anterior > 10:      # el equipo estuvo suspendido: otro margen de 60 s
            latido = max(latido, ahora)
        anterior = ahora
    scanner.cancelar()
    servidor.shutdown()

if __name__ == "__main__":
    try:
        if not confirmar_cuenta():
            sys.exit()
        if not os.path.isfile(os.path.join(WEB, "index.html")):
            raise FileNotFoundError("Falta la carpeta web")
        servidor = Servidor(("127.0.0.1", 0), Web)
        LOG.info("Inicio en Windows %s", ".".join(map(str, sys.getwindowsversion()[:3])))
        threading.Thread(target=vigilar, args=(servidor,), daemon=True).start()
        webbrowser.open(f"http://127.0.0.1:{servidor.server_port}/?t={TOKEN}")
        servidor.serve_forever()
        servidor.server_close()
    except Exception as e:
        LOG.critical("Error fatal", exc_info=True)
        error_fatal(str(e))