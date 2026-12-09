"""Ende-zu-Ende-Test: Gateway-Simulator + Programm (als eigener Prozess) + MQTT-Testbroker.

Prüft: Token-Anforderung (inkl. Fehlerfällen), Erkennung, Werte, berechnete Werte,
MQTT-Topics, Energie-Auswertung, Schutz vor fremden Seiten, Token widerrufen.
"""

import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path.insert(0, HIER)

from fake_broker import FakeBroker  # noqa: E402


def freier_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def lade_simulator():
    spec = importlib.util.spec_from_file_location("k40_simulator", os.path.join(WURZEL, "tools", "k40_simulator.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class EndeZuEnde(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sim = lade_simulator()
        cls.auth_port, cls.daten_port = freier_port(), freier_port()
        cls.srv_a, cls.srv_d, cls.tls = cls.sim.starten(cls.auth_port, cls.daten_port, tls=True,
                                                        knopf_immer=False, bind="127.0.0.1")
        cls.broker = FakeBroker()
        cls.tmp = tempfile.mkdtemp(prefix="bwp-test-")
        shutil.copy(os.path.join(WURZEL, "app.py"), cls.tmp)
        shutil.copytree(os.path.join(WURZEL, "wp"), os.path.join(cls.tmp, "wp"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        cls.web = freier_port()
        cfg = {"web": {"port": cls.web},
               "gateway": {"auth_port": cls.auth_port, "daten_port": cls.daten_port, "tls": cls.tls,
                           "intervall_s": 5, "langsam_s": 10},
               "mqtt": {"aktiv": True, "host": "127.0.0.1", "port": cls.broker.port, "basis_topic": "test_wp",
                        "json_topic": True}}
        with open(os.path.join(cls.tmp, "config.json"), "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        cls.log = open(os.path.join(cls.tmp, "app.log"), "w", encoding="utf-8")
        cls.proc = subprocess.Popen([sys.executable, "app.py"], cwd=cls.tmp, stdout=cls.log,
                                    stderr=subprocess.STDOUT, env=env)
        ende = time.time() + 20
        while time.time() < ende:
            try:
                cls.get("/api/data")
                break
            except OSError:
                time.sleep(0.3)

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        try:
            cls.proc.wait(10)
        except subprocess.TimeoutExpired:
            cls.proc.kill()
        cls.log.close()
        for s in (cls.srv_a, cls.srv_d):
            s.shutdown()
            s.server_close()
        cls.broker.stop()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # ------------------------------------------------------------------
    @classmethod
    def get(cls, pfad):
        with urllib.request.urlopen(f"http://127.0.0.1:{cls.web}{pfad}", timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))

    @classmethod
    def post(cls, pfad, daten, origin=None):
        kopf = {"Content-Type": "application/json"}
        if origin:
            kopf["Origin"] = origin
        req = urllib.request.Request(f"http://127.0.0.1:{cls.web}{pfad}", data=json.dumps(daten).encode(),
                                     headers=kopf, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode("utf-8"))

    def warte(self, bedingung, sek=30):
        ende = time.time() + sek
        while time.time() < ende:
            d = self.get("/api/data")
            if bedingung(d):
                return d
            time.sleep(0.5)
        self.fail("Zeitüberschreitung – Protokoll:\n" + open(os.path.join(self.tmp, "app.log"), encoding="utf-8").read())

    # ------------------------------------------------------------------
    def test_ablauf(self):
        d = self.get("/api/data")
        self.assertFalse(d["gateway"]["token"])

        # Seite und Symbole
        with urllib.request.urlopen(f"http://127.0.0.1:{self.web}/", timeout=10) as r:
            self.assertIn("Connect-Key K 40 RF", r.read().decode("utf-8"))
        with urllib.request.urlopen(f"http://127.0.0.1:{self.web}/icon-180.png", timeout=10) as r:
            self.assertEqual(r.read()[:4], b"\x89PNG")

        # Fremde Seite darf nichts ändern
        st, j = self.post("/api/config", {"web": {"titel": "X"}}, origin="http://evil.example")
        self.assertEqual(st, 403)

        # Erreichbarkeit ohne Token
        st, j = self.post("/api/test_gateway", {"host": "127.0.0.1"})
        self.assertTrue(j["ok"], j)

        # Falsches Passwort -> 400
        st, j = self.post("/api/token_anfordern", {"host": "127.0.0.1", "login": "K40Login", "passwort": "falsch"})
        self.assertFalse(j["ok"])
        self.assertEqual(j["status"], 400)

        # Tastendruck fehlt -> 412
        self.sim.Z.knopf_bis = 0
        st, j = self.post("/api/token_anfordern", {"host": "127.0.0.1", "login": "K40Login",
                                                   "passwort": "ABCD-EFGH-IJKL"})
        self.assertFalse(j["ok"])
        self.assertEqual(j["status"], 412)
        self.assertIn("WLAN", j["fehler"])

        # Tastendruck simulieren -> Token
        self.sim.Z.knopf()
        st, j = self.post("/api/token_anfordern", {"host": "127.0.0.1", "login": "K40Login",
                                                   "passwort": "ABCD-EFGH-IJKL", "client_name": "Testlauf"})
        self.assertTrue(j["ok"], j)
        self.assertEqual(j["token_id"], "1")

        # Token wird nie an die Webseite ausgeliefert
        cfg = self.get("/api/config")["config"]
        self.assertEqual(cfg["gateway"]["token"], "")
        self.assertTrue(cfg["gateway"]["token_maske"])

        # Erkennung und erste Werte
        d = self.warte(lambda d: d["status"]["verbunden"] and d["status"]["letzte_abfrage"] > 0
                       and "calc:el_leistung" in d["werte"], 40)
        k = d["kern"]
        self.assertIsNotNone(k["aussen"]["v"])
        self.assertIsNotNone(k["vorlauf"]["v"], "Vorlauf muss auf TC3 ausweichen")
        self.assertEqual(k["vorlauf"]["id"], "/heatSources/hs1/supplyFlowCondenserTemp")
        self.assertIn(k["status"]["v"], ("idle", "startup", "heating", "defrost"))
        self.assertGreater(d["status"]["ressourcen"], 60)

        meta = self.get("/api/meta")
        ids = {m["id"] for m in meta["werte"]}
        self.assertIn("/heatSources/emon/totalConsumption#outputProduced", ids)
        self.assertIn("/signals/SRC.CUHP.HP1.DripPanTemp", ids)
        self.assertNotIn("/heatSources/hs2/refrigerant/status", ids)
        topics = [m["topic"] for m in meta["werte"]]
        self.assertEqual(len(topics), len(set(topics)), "Topics müssen eindeutig sein")

        # Energie aus den Aufzeichnungen
        e = self.get("/api/energie")
        self.assertEqual(e["quelle"], "gateway")
        self.assertGreater(len(e["tage"]), 20)
        self.assertIsNotNone(e["summen"]["jahr"]["cop"])

        # MQTT
        ende = time.time() + 20
        while time.time() < ende and "test_wp/temperatur/aussen" not in self.broker.nachrichten:
            time.sleep(0.3)
        n = self.broker.nachrichten
        self.assertEqual(self.broker.retained.get("test_wp/status"), "online")
        self.assertIn("test_wp/temperatur/aussen", n)
        float(n["test_wp/temperatur/aussen"])
        self.assertIn("test_wp/erzeuger1/status", n)
        self.assertIn("test_wp/erzeuger1/status_text", n)
        self.assertIn("test_wp/energie/gesamt/waerme_kwh", n)
        self.assertIn("test_wp/berechnet/jaz", n)
        self.assertEqual(n.get("test_wp/gateway/verbunden"), "1")
        self.assertIn("test_wp/signale/SRC.CUHP.HP1.DripPanTemp", n)
        js = json.loads(n["test_wp/json"])
        self.assertIn("temperatur/aussen", js)
        self.assertNotIn("test_wp/temperatur/vorlauf", n, "Fühler offen darf nicht als Zahl gesendet werden")

        # MQTT-Auswahl: Außentemperatur abwählen -> beim Broker gelöscht, danach nicht mehr gesendet
        aussen_id = "/system/sensors/temperatures/outdoor_t1"
        self.assertNotIn(self.broker.retained.get("test_wp/temperatur/aussen"), (None, ""))
        st, j = self.post("/api/mqtt_auswahl", {"ids": [aussen_id], "senden": False})
        self.assertTrue(j["ok"], j)
        self.assertIn(aussen_id, self.get("/api/meta")["mqtt_aus"])
        ende = time.time() + 5
        while time.time() < ende and self.broker.retained.get("test_wp/temperatur/aussen") != "":
            time.sleep(0.2)
        self.assertEqual(self.broker.retained.get("test_wp/temperatur/aussen"), "", "retained nicht gelöscht")
        zyklen = self.get("/api/data")["status"]["letzte_abfrage"]
        self.warte(lambda d: d["status"]["letzte_abfrage"] > zyklen + 1, 20)
        time.sleep(1)
        self.assertEqual(self.broker.nachrichten.get("test_wp/temperatur/aussen"), "", "abgewählter Wert gesendet")
        self.assertNotIn("temperatur/aussen", json.loads(self.broker.nachrichten["test_wp/json"]))
        self.assertIn("test_wp/temperatur/ruecklauf", self.broker.nachrichten)
        # wieder anwählen -> wird sofort wieder gesendet
        st, j = self.post("/api/mqtt_auswahl", {"ids": [aussen_id], "senden": True})
        self.assertTrue(j["ok"], j)
        ende = time.time() + 10
        while time.time() < ende and self.broker.nachrichten.get("test_wp/temperatur/aussen") in (None, ""):
            time.sleep(0.2)
        float(self.broker.nachrichten["test_wp/temperatur/aussen"])
        self.assertNotIn(aussen_id, self.get("/api/meta")["mqtt_aus"])
        # ungültige Anfragen
        st, j = self.post("/api/mqtt_auswahl", {"ids": "x", "senden": False})
        self.assertFalse(j["ok"])
        st, j = self.post("/api/mqtt_auswahl", {"ids": [aussen_id], "senden": "nein"})
        self.assertFalse(j["ok"])
        st, j = self.post("/api/mqtt_auswahl", {"ids": [aussen_id], "senden": False}, origin="http://evil.example")
        self.assertEqual(st, 403)

        # Verlauf
        v = self.get("/api/verlauf?h=1")
        self.assertGreaterEqual(len(v["punkte"]), 1)

        # Token-Liste und Widerruf des eigenen Tokens
        t = self.get("/api/tokens")
        self.assertTrue(t["ok"], t)
        self.assertEqual(t["eigene_id"], "1")
        st, j = self.post("/api/token_widerrufen", {"token_id": "1"})
        self.assertTrue(j["ok"], j)
        self.assertTrue(j.get("eigenes"))
        d = self.warte(lambda d: not d["gateway"]["token"], 10)
        self.assertFalse(d["gateway"]["token"])


if __name__ == "__main__":
    unittest.main()
