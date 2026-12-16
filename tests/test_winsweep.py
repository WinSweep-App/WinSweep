import ctypes
import http.client
import json
import os
import tempfile
import threading
import time
import unittest
from unittest import mock

import winsweep
from core import cleaner, programs, scanner


class TestScanner(unittest.TestCase):
    def setUp(self):
        with scanner.CERROJO:
            self.items_previos = dict(scanner.ITEMS)
            self.estado_previo = dict(scanner.ESTADO)
            scanner.ITEMS.clear()
        scanner.parar.clear()

    def tearDown(self):
        with scanner.CERROJO:
            scanner.ITEMS.clear()
            scanner.ITEMS.update(self.items_previos)
            scanner.ESTADO.clear()
            scanner.ESTADO.update(self.estado_previo)
        scanner.parar.clear()

    def test_entero_y_flotante(self):
        self.assertEqual(scanner.entero("15.9", 10), 15)
        self.assertEqual(scanner.entero("-3", 10, minimo=1), 1)
        self.assertEqual(scanner.entero("abc", 180), 180)
        self.assertEqual(scanner.entero(None, 7), 7)

        self.assertEqual(scanner.flotante("2.5"), 2.5)
        self.assertEqual(scanner.flotante("-10", minimo=0.0), 0.0)
        self.assertEqual(scanner.flotante("abc", 1.0), 1.0)
        self.assertEqual(scanner.flotante("nan", 0.0), 0.0)
        self.assertEqual(scanner.flotante("inf", 0.0), 0.0)

    def test_recorrer_omite_git_y_propias(self):
        with tempfile.TemporaryDirectory() as tmp:
            normal = os.path.join(tmp, "normal.txt")
            protegido = os.path.join(tmp, "protegido.txt")
            repo = os.path.join(tmp, "mi_repo")
            os.makedirs(os.path.join(repo, ".git"))
            inside_repo = os.path.join(repo, "codigo.py")
            for p in (normal, protegido, inside_repo):
                with open(p, "wb") as f:
                    f.write(b"x")

            with mock.patch.object(scanner, "PROPIAS", {os.path.normcase(os.path.abspath(protegido))}):
                encontrados = {f.path for f, _ in scanner.recorrer(tmp)}

        self.assertEqual(encontrados, {normal})

    def test_escanear_duplicados_exactos_y_filtros(self):
        with tempfile.TemporaryDirectory() as tmp:
            dir_temp = os.path.join(tmp, "temp")
            dir_desc = os.path.join(tmp, "descargas")
            os.makedirs(dir_temp)
            os.makedirs(dir_desc)

            ahora_real = time.time()
            ahora_sim = ahora_real + 205 * 86400

            # Temporales: uno viejo (creado en ahora_real) y uno reciente (mtime en ahora_sim)
            t_viejo = os.path.join(dir_temp, "viejo.tmp")
            t_nuevo = os.path.join(dir_temp, "nuevo.tmp")
            with open(t_viejo, "wb") as f:
                f.write(b"123")
            with open(t_nuevo, "wb") as f:
                f.write(b"456")
            os.utime(t_nuevo, (ahora_sim, ahora_sim))

            # Instaladores > 1 MB: dos idénticos y uno con el mismo tamaño pero distinto contenido
            tam_grande = (1 << 20) + 128
            dup1 = os.path.join(dir_desc, "dup1.zip")
            dup2 = os.path.join(dir_desc, "dup2.zip")
            diff = os.path.join(dir_desc, "diff.zip")
            with open(dup1, "wb") as f:
                f.write(b"A" * tam_grande)
            with open(dup2, "wb") as f:
                f.write(b"A" * tam_grande)
            with open(diff, "wb") as f:
                f.write(b"B" * tam_grande)

            cats_fake = {
                "temp": ("Temporales", [dir_temp], None, "permanente"),
                "instaladores": ("Instaladores antiguos", [dir_desc], (".zip",), "papelera"),
                "sin_uso": ("Archivos sin uso probable", [dir_desc], None, "papelera"),
            }
            with mock.patch.object(scanner, "categorias", return_value=cats_fake), \
                 mock.patch("os.listdir", side_effect=OSError("sin recent")), \
                 mock.patch.object(scanner.time, "time", return_value=ahora_sim):
                scanner.escanear({"dias": 180, "dias_temp": 1})

            self.assertFalse(scanner.progreso()["activo"])
            self.assertEqual(scanner.progreso()["estado"], "Completado")

            items = scanner.obtener_items()
            rutas_temp = [x["ruta"] for x in items if x["cat"] == "temp"]
            self.assertEqual(rutas_temp, [t_viejo])

            # dup1/dup2/diff no deben duplicarse en sin_uso porque ya los capturó instaladores
            self.assertEqual([x for x in items if x["cat"] == "sin_uso"], [])

            por_ruta = {x["ruta"]: x for x in items}
            self.assertIn("Duplicado exacto", por_ruta[dup1]["marcas"])
            self.assertIn("Duplicado exacto", por_ruta[dup2]["marcas"])
            self.assertNotIn("Duplicado exacto", por_ruta[diff]["marcas"])

            # resultados() debe tolerar min_mb inválido y texto=None sin lanzar excepción
            res = scanner.resultados({"cat": "instaladores", "min_mb": "abc", "texto": None, "ext": None})
            self.assertEqual(res["total"], 3)

    def test_categorias_shaders_y_dev(self):
        with tempfile.TemporaryDirectory() as tmp:
            local = os.path.join(tmp, "local")
            roaming = os.path.join(tmp, "roaming")
            d3d = os.path.join(local, "D3DSCache")
            nv = os.path.join(local, "NVIDIA", "DXCache")
            pip_c = os.path.join(local, "pip", "Cache")
            uv_c = os.path.join(local, "uv", "cache")
            npm_r = os.path.join(roaming, "npm-cache")
            for carpeta in (d3d, nv, pip_c, uv_c, npm_r):
                os.makedirs(carpeta)

            with mock.patch.object(scanner, "L", local), \
                 mock.patch.object(scanner, "R", roaming):
                cats = scanner.categorias()

            self.assertEqual(cats["shaders"][3], "permanente")
            self.assertEqual(set(cats["shaders"][1]), {d3d, nv})
            self.assertEqual(cats["dev"][3], "permanente")
            self.assertEqual(set(cats["dev"][1]), {pip_c, uv_c, npm_r})


class TestCleaner(unittest.TestCase):
    def test_navegadores_abiertos_selectivo(self):
        with mock.patch("subprocess.run") as m_run:
            self.assertEqual(cleaner.navegadores_abiertos([]), [])
            self.assertEqual(cleaner.navegadores_abiertos(["temp", "errores"]), [])
            m_run.assert_not_called()

        salida = '"chrome.exe","123","Console","1","100 K"\n"Teams.exe","456","Console","1","80 K"\n'
        with mock.patch("subprocess.run", return_value=mock.Mock(stdout=salida)):
            self.assertEqual(cleaner.navegadores_abiertos(["navegadores"]), ["chrome"])
            self.assertEqual(cleaner.navegadores_abiertos(["apps"]), ["teams"])
            self.assertEqual(cleaner.navegadores_abiertos(["navegadores", "apps"]), ["chrome", "teams"])

    def test_historial_corrupto_y_limite_50(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist = os.path.join(tmp, "historial.json")
            with mock.patch.object(cleaner, "DATOS", tmp), \
                 mock.patch.object(cleaner, "HISTORIAL", hist):
                with open(hist, "w", encoding="utf-8") as f:
                    f.write("{corrupto")

                self.assertEqual(cleaner.historial(), [])
                self.assertTrue(os.path.exists(hist + ".bak"))

                for i in range(55):
                    cleaner.guardar({"idx": i, "cantidad": 1, "liberado": 10, "reciclado": 0, "archivos": [], "fallos": []})
                leido = cleaner.historial()
                self.assertEqual(len(leido), 50)
                self.assertEqual(leido[0]["idx"], 54)

    def test_ruta_win32(self):
        corta = os.path.join("C:\\", "tmp", "archivo.txt")
        self.assertEqual(cleaner._ruta_win32(corta), os.path.abspath(corta))

        larga = os.path.join("C:\\", "a" * 260, "archivo.txt")
        self.assertEqual(cleaner._ruta_win32(larga), "\\\\?\\" + larga)

        unc_larga = "\\\\servidor\\recurso\\" + ("b" * 250) + "\\archivo.txt"
        self.assertEqual(cleaner._ruta_win32(unc_larga), "\\\\?\\UNC\\servidor\\recurso\\" + ("b" * 250) + "\\archivo.txt")

    def test_crear_shell_item_fallback_ruta_larga(self):
        ruta_larga = os.path.join("C:\\", "carpeta_" * 35, "archivo.txt")
        short_con_prefijo = r"\\?\C:\CARPET~1\archivo.txt"

        def fake_short(src, dst, size):
            if dst is None:
                return len(short_con_prefijo) + 1
            dst.value = short_con_prefijo
            return len(short_con_prefijo)

        with mock.patch.object(ctypes.windll.shell32, "SHCreateItemFromParsingName",
                               side_effect=[-2147024690, -1]) as m_sh, \
             mock.patch.object(ctypes.windll.kernel32, "GetShortPathNameW", side_effect=fake_short):
            cleaner._crear_shell_item(ruta_larga)

        self.assertEqual(m_sh.call_count, 2)
        self.assertEqual(m_sh.call_args_list[0][0][0].value, ruta_larga)
        self.assertEqual(m_sh.call_args_list[1][0][0].value, r"C:\CARPET~1\archivo.txt")

    def test_ejecutar_limpieza_y_proteccion_propias(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist = os.path.join(tmp, "historial.json")
            f_temp = os.path.join(tmp, "borrar.tmp")
            f_pap = os.path.join(tmp, "viejo.zip")
            f_propio = os.path.join(tmp, "winsweep.py")
            for p in (f_temp, f_pap, f_propio):
                with open(p, "wb") as f:
                    f.write(b"1234")

            with scanner.CERROJO:
                prev = dict(scanner.ITEMS)
                scanner.ITEMS.clear()
                scanner.ITEMS["1"] = {"id": "1", "cat": "temp", "modo": "permanente", "ruta": f_temp, "tam": 4, "dias": 5, "marcas": []}
                scanner.ITEMS["2"] = {"id": "2", "cat": "instaladores", "modo": "papelera", "ruta": f_pap, "tam": 4, "dias": 200, "marcas": []}
                scanner.ITEMS["3"] = {"id": "3", "cat": "temp", "modo": "permanente", "ruta": f_propio, "tam": 4, "dias": 5, "marcas": []}

            try:
                with mock.patch.object(cleaner, "DATOS", tmp), \
                     mock.patch.object(cleaner, "HISTORIAL", hist), \
                     mock.patch.object(cleaner, "papelera_lote", return_value={}) as m_lote, \
                     mock.patch.object(scanner, "PROPIAS", {os.path.normcase(os.path.abspath(f_propio))}):
                    reg = cleaner.ejecutar({"ids": ["2"], "cats": ["temp"]})

                self.assertEqual(reg["cantidad"], 2)
                self.assertEqual(reg["liberado"], 4)
                self.assertEqual(reg["reciclado"], 4)
                self.assertEqual(len(reg["fallos"]), 1)
                self.assertFalse(os.path.exists(f_temp))
                self.assertTrue(os.path.exists(f_propio))
                m_lote.assert_called_once_with([f_pap])
            finally:
                with scanner.CERROJO:
                    scanner.ITEMS.clear()
                    scanner.ITEMS.update(prev)

    def test_ejecutar_papelera_lote_parcial(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist = os.path.join(tmp, "historial.json")
            f_ok = os.path.join(tmp, "ok.zip")
            f_cancel = os.path.join(tmp, "cancelado.zip")
            for p in (f_ok, f_cancel):
                with open(p, "wb") as f:
                    f.write(b"12345")

            with scanner.CERROJO:
                prev = dict(scanner.ITEMS)
                scanner.ITEMS.clear()
                scanner.ITEMS["1"] = {"id": "1", "cat": "instaladores", "modo": "papelera", "ruta": f_ok, "tam": 5, "dias": 200, "marcas": []}
                scanner.ITEMS["2"] = {"id": "2", "cat": "instaladores", "modo": "papelera", "ruta": f_cancel, "tam": 5, "dias": 200, "marcas": []}

            try:
                with mock.patch.object(cleaner, "DATOS", tmp), \
                     mock.patch.object(cleaner, "HISTORIAL", hist), \
                     mock.patch.object(cleaner, "papelera_lote",
                                       return_value={f_cancel: "cancelado, el archivo se conserva"}) as m_lote:
                    reg = cleaner.ejecutar({"ids": ["1", "2"], "cats": []})

                m_lote.assert_called_once_with([f_ok, f_cancel])
                self.assertEqual(reg["cantidad"], 1)
                self.assertEqual(reg["reciclado"], 5)
                self.assertEqual(len(reg["fallos"]), 1)
                self.assertIn("cancelado, el archivo se conserva", reg["fallos"][0])
                self.assertEqual({x["id"] for x in scanner.obtener_items()}, {"2"})
            finally:
                with scanner.CERROJO:
                    scanner.ITEMS.clear()
                    scanner.ITEMS.update(prev)


class TestPrograms(unittest.TestCase):
    def test_ejecutado_userassist(self):
        vacio = bytes(68)
        self.assertFalse(programs.ejecutado(vacio))

        con_contador = bytearray(68)
        con_contador[4] = 1
        self.assertTrue(programs.ejecutado(bytes(con_contador)))

        con_fecha = bytearray(68)
        con_fecha[60] = 1
        self.assertTrue(programs.ejecutado(bytes(con_fecha)))

    def test_leer_programa_ignora_raiz_disco(self):
        datos = {
            "DisplayName": "MiPrograma",
            "DisplayVersion": "1.0",
            "InstallLocation": "D:\\",
            "EstimatedSize": 1024,
            "UninstallString": "D:\\MiPrograma\\uninstall.exe",
        }
        k_mock = mock.MagicMock()
        k_mock.__enter__.return_value = k_mock
        with mock.patch("winreg.OpenKey", return_value=k_mock), \
             mock.patch.object(programs, "valores", return_value=list(datos.items())):
            app = programs.leer_programa(mock.Mock(), "sub", {"d:\\otro\\app.exe"}, {"otro"}, {"c:"})

        self.assertIsNotNone(app)
        self.assertEqual(app["estado"], "Sin registro")
        self.assertEqual(app["tam"], 1024 * 1024)

    def test_desinstalar_normaliza_msi(self):
        programs.CACHE["abc"] = "MsiExec.exe /I {1234-5678}"
        try:
            with mock.patch("ctypes.windll.shell32.ShellExecuteW", return_value=42) as m_exec:
                programs.desinstalar("abc")
            m_exec.assert_called_once_with(None, None, "MsiExec.exe", "/X{1234-5678}", None, 1)
        finally:
            programs.CACHE.pop("abc", None)

    def test_listar_usa_cache_y_forzar(self):
        with programs.CERROJO:
            prev_inv = programs.INVENTARIO
            prev_cache = dict(programs.CACHE)
            programs.INVENTARIO = None
            programs.CACHE.clear()
        try:
            tienda_fake = [{"n": "AppUno", "v": "1.0", "f": "AppUno.Fam"}]
            with mock.patch.object(programs, "usos_registro", return_value=(set(), set())) as m_usos, \
                 mock.patch.object(programs, "consultar_ps", return_value=([], tienda_fake)) as m_ps, \
                 mock.patch("winreg.OpenKey", side_effect=OSError("sin registro")):
                primera = programs.listar()
                segunda = programs.listar()
                tercera = programs.listar(forzar=True)

            self.assertEqual(len(primera), 1)
            self.assertEqual(primera[0]["nombre"], "AppUno")
            self.assertEqual(segunda, primera)
            self.assertEqual(m_usos.call_count, 2)
            self.assertEqual(m_ps.call_count, 2)
            self.assertNotEqual(tercera[0]["id"], primera[0]["id"])
        finally:
            with programs.CERROJO:
                programs.INVENTARIO = prev_inv
                programs.CACHE.clear()
                programs.CACHE.update(prev_cache)


class TestServidorWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = winsweep.Servidor(("127.0.0.1", 0), winsweep.Web)
        cls.puerto = cls.servidor.server_port
        cls.hilo = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()
        cls.hilo.join(timeout=3)

    def peticion(self, metodo, ruta, cuerpo=None, headers=None, host=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=5)
        try:
            if host is not None:
                conn.putrequest(metodo, ruta, skip_host=True)
                conn.putheader("Host", host)
            else:
                conn.putrequest(metodo, ruta)
            for k, v in (headers or {}).items():
                conn.putheader(k, v)
            datos = cuerpo.encode("utf-8") if isinstance(cuerpo, str) else cuerpo
            if datos is not None:
                conn.putheader("Content-Length", str(len(datos)))
            conn.endheaders(datos)
            resp = conn.getresponse()
            return resp.status, resp.read().decode("utf-8")
        finally:
            conn.close()

    def test_seguridad_token_y_host(self):
        st, _ = self.peticion("GET", "/")
        self.assertEqual(st, 403)

        st, body = self.peticion("GET", f"/?t={winsweep.TOKEN}")
        self.assertEqual(st, 200)
        self.assertIn("WinSweep", body)

        st, _ = self.peticion("POST", "/heartbeat", "{}")
        self.assertEqual(st, 403)

        st, _ = self.peticion("POST", "/heartbeat", "{}", headers={"X-Token": winsweep.TOKEN}, host="evil.example")
        self.assertEqual(st, 403)

    def test_validacion_json_y_rutas(self):
        hdr = {"X-Token": winsweep.TOKEN}

        st, _ = self.peticion("POST", "/comprobar", "{mal", headers=hdr)
        self.assertEqual(st, 400)

        st, _ = self.peticion("POST", "/comprobar", "[]", headers=hdr)
        self.assertEqual(st, 400)

        st, _ = self.peticion("POST", "/no-existe", "{}", headers=hdr)
        self.assertEqual(st, 404)

        st, body = self.peticion("POST", "/comprobar", json.dumps({"cats": ["temp"]}), headers=hdr)
        self.assertEqual(st, 200)
        self.assertEqual(json.loads(body), [])

        with mock.patch.object(programs, "listar", return_value=[]) as m_prog:
            st, body = self.peticion("POST", "/programas", json.dumps({"forzar": True}), headers=hdr)
            self.assertEqual(st, 200)
            self.assertEqual(json.loads(body), [])
            m_prog.assert_called_once_with(True)


if __name__ == "__main__":
    unittest.main()