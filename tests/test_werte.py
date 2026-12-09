"""Einheitentests: Umwandlung der API-Antworten, Katalog, Energie-Auswertung, Hilfsfunktionen.

Start:  python -m unittest discover -s tests -v
"""

import base64
import datetime as dt
import os
import struct
import sys
import tempfile
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HIER))

from wp import katalog as K  # noqa: E402
from wp.abfrage import KERN, betriebsart, eintrag_fuer_pfad  # noqa: E402
from wp.energie import Energie, cop, reihe_auswerten  # noqa: E402
from wp.k40 import _mdns_antwort_lesen, host_bereinigen, passwort_bereinigen  # noqa: E402
from wp.werte import umwandeln  # noqa: E402


def E(pfad):
    e = eintrag_fuer_pfad(pfad)
    assert e is not None, pfad
    return e


class Umwandlung(unittest.TestCase):
    def test_temperatur(self):
        w = umwandeln(E("/system/sensors/temperatures/outdoor_t1"),
                      {"id": "x", "type": "floatValue", "value": 3.4, "unitOfMeasure": "C"})
        self.assertEqual(len(w), 1)
        self.assertEqual(w[0]["v"], 3.4)
        self.assertEqual(w[0]["u"], "°C")
        self.assertEqual(w[0]["topic"], "temperatur/aussen")

    def test_fuehler_offen_ueber_state(self):
        j = {"type": "floatValue", "value": -32768, "unitOfMeasure": "C", "state": [{"open": -32768}, {"short": 32768}]}
        w = umwandeln(E("/heatSources/returnTemperature"), j)[0]
        self.assertIsNone(w["v"])
        self.assertEqual(w["t"], "Fühler offen")

    def test_state_als_einzelobjekt(self):
        j = {"type": "floatValue", "value": 32768, "unitOfMeasure": "C", "state": {"short": 32768}}
        w = umwandeln(E("/heatSources/returnTemperature"), j)[0]
        self.assertIsNone(w["v"])
        self.assertEqual(w["t"], "Kurzschluss")

    def test_ungueltiger_messwert_ohne_state(self):
        w = umwandeln(E("/heatSources/hs1/returnFlowTemp"), {"type": "floatValue", "value": -3276.8, "unitOfMeasure": "C"})[0]
        self.assertIsNone(w["v"])

    def test_state_ohne_einheit_bleibt_zahl(self):
        e = K.signal_eintrag("/signals/SC.HC1.FlowTempSetp")
        w = umwandeln(e, {"type": "integerValue", "value": 0, "state": [{"OFF_HEAT": 0}]})[0]
        self.assertEqual(w["v"], 0)
        self.assertEqual(w["t"], "aus (Heizen)")

    def test_enum_uebersetzung(self):
        w = umwandeln(E("/heatSources/hs1/refrigerant/status"), {"type": "stringValue", "value": "defrost"})[0]
        self.assertEqual(w["v"], "defrost")
        self.assertEqual(w["t"], "Abtauen")

    def test_array(self):
        w = umwandeln(E("/heatSources/actualHeatDemand"), {"type": "arrayData", "values": ["ch", "dhw"]})[0]
        self.assertEqual(w["v"], "ch,dhw")
        self.assertEqual(w["t"], "Heizen, Warmwasser")
        w = umwandeln(E("/heatSources/actualHeatDemand"), {"type": "arrayData", "values": []})[0]
        self.assertEqual(w["t"], "keine")

    def test_emon(self):
        j = {"type": "emonValue", "unit": "kWh", "values": [{"outputProduced": 100.5}, {"electricity": 30}]}
        w = umwandeln(E("/heatSources/emon/totalConsumption"), j)
        ids = {x["id"]: x for x in w}
        self.assertEqual(ids["/heatSources/emon/totalConsumption#outputProduced"]["v"], 100.5)
        self.assertEqual(ids["/heatSources/emon/totalConsumption#electricity"]["topic"], "energie/gesamt/strom_kwh")

    def test_laufzeit_sekunden_in_stunden(self):
        w = umwandeln(E("/heatSources/workingTime/totalSystem"), {"type": "floatValue", "value": 7200, "unitOfMeasure": "s"})[0]
        self.assertEqual(w["v"], 2.0)
        self.assertEqual(w["u"], "h")

    def test_meldungen(self):
        j = {"type": "errorList", "values": [{"dcd": "A11", "ccd": 3091, "orig": "8", "dlv": "8", "fc": "4"}]}
        w = umwandeln(E("/notifications"), j)
        self.assertEqual(w[0]["v"], 1)
        self.assertEqual(w[1]["v"], "A11/3091")
        self.assertEqual(w[1]["topic"], "meldungen/aktiv")
        leer = umwandeln(E("/notifications"), {"type": "errorList", "values": []})
        self.assertEqual(leer[0]["v"], 0)
        self.assertEqual(leer[1]["t"], "keine")

    def test_zonenname_base64_utf16(self):
        roh = base64.b64encode("Wohnzimmer".encode("utf-16-be")).decode()
        j = {"type": "stringValue", "value": roh, "valueConfig": {"charset": "UTF16", "codingType": "base64", "maxLength": 49}}
        w = umwandeln(E("/zones/zone1/name"), j)[0]
        self.assertEqual(w["v"], "Wohnzimmer")

    def test_module(self):
        j = {"type": "systeminfo", "values": [
            {"Tok": "8", "Id": "8", "Ver": "1.0", "ProductName": "Compress CS5800iAW 12 E", "ModuleSerialNumber": 5.7e21,
             "ModuleHwIdentStr": "XCU_THH"},
            {"Tok": "72", "Id": "17", "Ver": "15.00.01", "ModuleSerialNumber": "3", "ModuleHwIdentStr": "K40RF"}]}
        w = umwandeln(E("/system/basicInfo"), j)
        self.assertEqual(len(w), 2)
        self.assertEqual(w[0]["x"][0]["name"], "Compress CS5800iAW 12 E")
        self.assertIn("SW 15.00.01", w[1]["v"])

    def test_unbekannter_typ(self):
        self.assertEqual(umwandeln(E("/gateway/brand"), {"type": "etwasNeues", "foo": {}}), [])
        self.assertEqual(umwandeln(E("/gateway/brand"), None), [])

    def test_luftfeuchte_255(self):
        w = umwandeln(E("/heatingCircuits/hc1/actualHumidity"), {"type": "floatValue", "value": 255, "unitOfMeasure": "%"})[0]
        self.assertIsNone(w["v"])


class Katalog(unittest.TestCase):
    def test_topics_eindeutig_und_gueltig(self):
        alle = [e for e in K.GLOBAL]
        for fam, (_p, ids, *_r) in K.FAMILIEN.items():
            for fid in ids:
                alle += K.familien_eintraege(fam, fid)
        topics = [e.topic for e in alle]
        self.assertEqual(len(topics), len(set(topics)), "doppelte Topics")
        pfade = [e.pfad for e in alle]
        self.assertEqual(len(pfade), len(set(pfade)), "doppelte Pfade")
        for t in topics:
            self.assertFalse(set(t) & set("#+ "), t)
            self.assertFalse(t.startswith("/") or t.endswith("/"), t)

    def test_pfade_wiederfinden(self):
        for e in K.GLOBAL:
            self.assertIs(eintrag_fuer_pfad(e.pfad), e)
        self.assertEqual(eintrag_fuer_pfad("/heatingCircuits/hc3/roomtemperature").topic, "heizkreis3/raumtemperatur")
        self.assertIsNone(eintrag_fuer_pfad("/heatingCircuits/hc9/roomtemperature"))
        self.assertEqual(eintrag_fuer_pfad("/signals/SRC.OutdoorTemp").topic, "signale/SRC.OutdoorTemp")

    def test_kern_kandidaten_im_katalog(self):
        for key, kand in KERN.items():
            for k in kand:
                p = k.replace("{hs}", "hs1").split("#")[0]
                self.assertIsNotNone(eintrag_fuer_pfad(p), (key, p))

    def test_betriebsart(self):
        self.assertEqual(betriebsart({"status": {"v": "defrost"}}), "Abtauen")
        self.assertEqual(betriebsart({"status": {"v": "heating"}, "anforderung": {"v": "dhw"}}), "Warmwasser")
        self.assertEqual(betriebsart({"status": {"v": "heating"}, "anforderung": {"v": "ch"}}), "Heizen")
        self.assertEqual(betriebsart({"status": {"v": "idle"}}), "Bereit")
        self.assertEqual(betriebsart({"status": {"v": "heating"}, "anforderung": {"v": "ch"},
                                      "heizstab_status": {"v": "heating"}}), "Heizen + Heizstab")


class EnergieTest(unittest.TestCase):
    def test_cop(self):
        self.assertEqual(cop(30, 10), 3.0)
        self.assertIsNone(cop(30, 0))
        self.assertIsNone(cop(None, 3))

    def test_reihen(self):
        a = {"values": [{"sampleRate": "P1D", "startTime": "2026-11-30T00:00:00+01:00",
                         "recording": [{"y": 10, "c": 24}, {"y": 12.5, "c": 24}, {"y": 0, "c": 0}]},
                        {"sampleRate": "P1M", "startTime": "2025-12-01T00:00:00+01:00",
                         "recording": [{"y": 300, "c": 500}, {"y": 310, "c": 500}]}]}
        tage = reihe_auswerten(a, "P1D")
        self.assertEqual(tage[0], ("2026-11-30", 10.0))
        self.assertEqual(tage[1], ("2026-12-01", 12.5))
        self.assertEqual(tage[2], ("2026-12-02", None))
        mon = reihe_auswerten(a, "P1M")
        self.assertEqual(mon, [("2025-12", 300.0), ("2026-01", 310.0)])
        self.assertEqual(reihe_auswerten(a, "PT1H"), [])

    def test_eigene_tageszaehler(self):
        with tempfile.TemporaryDirectory() as d:
            e = Energie(os.path.join(d, "z.json"), lambda m: None)
            e.zaehler_merken({"outputProduced": 1000.0, "electricity": 300.0}, heute="2026-12-07")
            e.zaehler_merken({"outputProduced": 1040.0, "electricity": 312.0}, heute="2026-12-08")
            e.zaehler_merken({"outputProduced": 1060.0, "electricity": 318.0}, heute="2026-12-08")
            r = e.auswertung(heute=dt.date(2026, 12, 8))
            self.assertEqual(r["quelle"], "zaehler")
            self.assertEqual(r["summen"]["gestern"]["waerme"], 40.0)
            self.assertEqual(r["summen"]["heute"]["waerme"], 20.0)
            self.assertEqual(r["summen"]["heute"]["cop"], round(20 / 6, 2))
            # Datei wurde geschrieben und wird wieder gelesen
            e2 = Energie(os.path.join(d, "z.json"), lambda m: None)
            self.assertIn("2026-12-07", e2.tage)

    def test_gateway_aufzeichnungen(self):
        with tempfile.TemporaryDirectory() as d:
            e = Energie(os.path.join(d, "z.json"), lambda m: None)

            def hole(pfad):
                rate = pfad.split("sampleRate=")[1].split("&")[0]
                if "/eheater" in pfad:
                    return 404, None
                if rate == "P1D":
                    return 200, {"values": [{"sampleRate": "P1D", "startTime": "2026-12-07T00:00:00+01:00",
                                             "recording": [{"y": 30, "c": 24}, {"y": 20, "c": 12}]}]}
                if rate == "P1M":
                    return 200, {"values": [{"sampleRate": "P1M", "startTime": "2025-12-01T00:00:00+01:00",
                                             "recording": [{"y": 900, "c": 500}] * 13}]}
                return 200, {"values": [{"sampleRate": "PT1H", "startTime": "2026-12-07T00:00:00+01:00",
                                         "recording": [{"y": 1, "c": 1}] * 30}]}
            n = e.aktualisieren(hole, heute=dt.date(2026, 12, 8))
            self.assertGreaterEqual(n, 7)
            self.assertIn("/recordings/heatSources/emon/total/eheater", e.fehlend)
            r = e.auswertung(heute=dt.date(2026, 12, 8))
            self.assertEqual(r["quelle"], "gateway")
            self.assertEqual(r["summen"]["heute"]["waerme"], 20.0)
            self.assertEqual(r["summen"]["jahr"]["monate"], 12)
            self.assertEqual(r["summen"]["jahr"]["cop"], 1.0)


class Hilfen(unittest.TestCase):
    def test_host(self):
        self.assertEqual(host_bereinigen(" https://192.168.200.40:9443/gateway/brand "), "192.168.200.40")
        self.assertEqual(host_bereinigen("k40rf.local"), "k40rf.local")
        self.assertEqual(host_bereinigen("[fe80::1]:9443"), "fe80::1")

    def test_passwort(self):
        self.assertEqual(passwort_bereinigen("ABCD-EFGH-IJKL"), "ABCDEFGHIJKL")

    def test_mdns_antwort(self):
        def name(n):
            return b"".join(bytes([len(t)]) + t.encode() for t in n.split(".")) + b"\x00"
        pkt = struct.pack(">HHHHHH", 0, 0x8400, 0, 1, 0, 1)
        ziel = name("K40RF-1234._hvac-open-api._tcp.local")
        pkt += name("_hvac-open-api._tcp.local") + struct.pack(">HHIH", 12, 1, 120, len(ziel)) + ziel
        pkt += name("k40rf-1234.local") + struct.pack(">HHIH", 1, 1, 120, 4) + bytes([192, 168, 200, 40])
        ptr, a, srv = _mdns_antwort_lesen(pkt)
        self.assertEqual(ptr[0][1], "K40RF-1234._hvac-open-api._tcp.local")
        self.assertEqual(a[0][1], "192.168.200.40")


if __name__ == "__main__":
    unittest.main()
