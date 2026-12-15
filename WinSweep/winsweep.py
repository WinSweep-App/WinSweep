import ctypes, json, os, secrets, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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

RUTAS = {
    "/info": lambda d: system_info.obtener(),
    "/escanear": lambda d: scanner.iniciar(d),
    "/progreso": lambda d: scanner.progreso(),
    "/cancelar": lambda d: scanner.cancelar(),
    "/resultados": lambda d: scanner.resultados(d),
    "/comprobar": lambda d: cleaner.navegadores_abiertos(),
    "/limpiar": lambda d: cleaner.limpiar(d),
    "/papelera": lambda d: cleaner.papelera(d.get("vaciar", False)),
    "/historial": lambda d: cleaner.historial(),
    "/abrir-ubicacion": lambda d: cleaner.abrir(d["id"]),
    "/programas": lambda d: programs.listar(),
    "/desinstalar": lambda d: programs.desinstalar(d["id"]),
    "/ajustes-apps": lambda d: os.startfile("ms-settings:appsfeatures"),
}

FAVICON = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#3b82f6"/><path d="M22 6l-8 11M9 17l10 6-4 4-10-6z" fill="none" stroke="#fff" stroke-width="2"/></svg>'

def elevar():
    args = "" if getattr(sys, "frozen", False) else f'"{os.path.abspath(__file__)}"'
    return ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, args, None, 1) > 32

class Web(BaseHTTPRequestHandler):
    def log_message(self, *a):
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
            return self.enviar({}, codigo=403)
        latido = time.time()
        if self.path == "/heartbeat":
            return self.enviar({})
        if self.path == "/admin":
            if not elevar():
                return self.enviar({"error": "No se concedieron los permisos"}, codigo=403)
            self.enviar({})
            return threading.Thread(target=self.server.shutdown).start()
        if self.path not in RUTAS:
            return self.enviar({}, codigo=404)
        with cerrojo:
            ocupado += 1
        try:
            datos = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            self.enviar(RUTAS[self.path](datos))
        except Exception as e:
            self.enviar({"error": str(e)}, codigo=500)
        finally:
            with cerrojo:
                ocupado -= 1
            latido = time.time()

def vigilar(servidor):
    while ocupado or time.time() - latido < 60:
        time.sleep(1)
    scanner.cancelar()
    servidor.shutdown()

if __name__ == "__main__":
    try:
        if not os.path.isfile(os.path.join(WEB, "index.html")):
            raise FileNotFoundError("Falta la carpeta web")
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), Web)
        threading.Thread(target=vigilar, args=(servidor,), daemon=True).start()
        webbrowser.open(f"http://127.0.0.1:{servidor.server_port}/?t={TOKEN}")
        servidor.serve_forever()
        servidor.server_close()
    except Exception as e:
        error_fatal(str(e))
