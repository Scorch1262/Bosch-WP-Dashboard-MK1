#!/usr/bin/env python3
"""Simulator der lokalen REST-API des Bosch Connect-Key K 40 RF – zum Ausprobieren
und Testen des Dashboards ohne echte Wärmepumpe.

Simuliert eine Compress 5800i AW (Inneneinheit CS5800iAW 12 E, Außeneinheit AW 12 OR-T)
mit Heizkreis, Warmwasserspeicher, Energiezählern, Aufzeichnungen und einigen Signalen.
Die Werte ändern sich laufend (Heizen, Warmwasser, Abtauen, Pause im 2-Stunden-Takt).

Start:
    python tools/k40_simulator.py                 # Ports 9442/9443, HTTPS (braucht openssl)
    python tools/k40_simulator.py --http          # ohne Verschlüsselung (dann in config.json "tls": false)
    python tools/k40_simulator.py --auth-port 19442 --daten-port 19443

Zugangsdaten des Simulators:  Login  K40Login   Pass  ABCD-EFGH-IJKL
Der "Tastendruck" (WLAN + Wireless) gilt in den ersten 5 Minuten nach dem Start und
nach jedem Drücken der Enter-Taste im Simulator-Fenster als erfolgt.

Nur Python-Standardbibliothek.
"""

import argparse
import datetime as dt
import json
import math
import os
import random
import secrets
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

LOGIN = "K40Login"
PASSWORT = "ABCDEFGHIJKL"      # auf dem Aufkleber: ABCD-EFGH-IJKL
MAX_TOKENS = 8
START = time.time()


class Zustand:
    def __init__(self, knopf_immer=False, langsam_ms=0, token_datei=None):
        self.lock = threading.Lock()
        self.tokens = {}        # token -> {token_id, client_name, created_at}
        self.naechste_id = 1
        self.token_datei = token_datei
        if token_datei and os.path.exists(token_datei):
            try:
                with open(token_datei, "r", encoding="utf-8") as f:
                    self.tokens = json.load(f)
                self.naechste_id = 1 + max([int(d["token_id"]) for d in self.tokens.values()] or [0])
            except (OSError, ValueError, KeyError):
                self.tokens = {}
        self.knopf_bis = time.time() + 300
        self.knopf_immer = knopf_immer
        self.langsam_ms = langsam_ms
        self.anfragen = 0

    def knopf(self):
        self.knopf_bis = time.time() + 300

    def speichern(self):
        """Tokens überleben einen Neustart – wie beim echten Gateway."""
        if self.token_datei:
            try:
                with open(self.token_datei, "w", encoding="utf-8") as f:
                    json.dump(self.tokens, f)
            except OSError:
                pass


Z = None


# ----------------------------------------------------------------------
# Simulierte Anlage
# ----------------------------------------------------------------------
def anlage(t=None):
    t = (time.time() if t is None else t) + VERSATZ
    aussen = 4.0 + 3.0 * math.sin(2 * math.pi * (t % 86400) / 86400.0)
    ph = (t % TAKT) / float(TAKT)
    rnd = random.Random(int(t / 30))
    if ph < 0.05:
        st, anf, dz = "startup", ["ch"], 25
    elif ph < 0.55:
        st, anf, dz = "heating", ["ch"], 48 + 12 * math.sin(ph * 9)
    elif ph < 0.75:
        st, anf, dz = "heating", ["dhw"], 82
    elif ph < 0.82:
        st, anf, dz = ("defrost" if int(t / TAKT) % 2 == 0 else "heating"), ["ch"], 60
    else:
        st, anf, dz = "idle", [], 0
    dhw = anf == ["dhw"]
    abt = st == "defrost"
    if st == "idle":
        vl, rl, fl = 29.5, 28.8, 0
    elif dhw:
        vl, rl, fl = 51.5 + 2 * (ph - 0.55) * 5, 45.0 + 2 * (ph - 0.55) * 5, 1150
    elif abt:
        vl, rl, fl = 21.0, 26.5, 1000
    else:
        vl, rl, fl = 34.2 + rnd.uniform(-0.4, 0.4), 29.3 + rnd.uniform(-0.3, 0.3), 980
    if st == "startup":
        vl, rl, fl = 30.5, 28.9, 900
    p_vd = 0 if dz == 0 else round(dz * 28 + rnd.uniform(-25, 25))
    heizstab = 3000 if (dhw and ph > 0.71) else 0
    ww = 47.5 + (6.5 * (ph - 0.55) / 0.2 if dhw else -3.0 * ((ph - 0.75) % 1.0)) + (3 if heizstab else 0)
    return {
        "aussen": round(aussen, 1), "status": st, "anf": anf, "dz": round(dz), "vl": round(vl, 1), "rl": round(rl, 1),
        "fl": fl, "p_vd": p_vd, "hz": heizstab, "ww": round(ww, 1), "dhw": dhw, "abt": abt,
        "luft": round(aussen + rnd.uniform(-0.3, 0.3), 1),
        "heissgas": round(0 if dz == 0 else 62 + dz * 0.3, 1), "saug": round(aussen - 6 + rnd.uniform(-1, 1), 1),
        "hd": round(vl + 3.5, 1), "nd": round(aussen - 7.5, 1), "fluessig": round(rl + 1.8, 1),
        "verd_t": round(35 if dz == 0 else 55 + dz * 0.2, 1), "luefter": 0 if (dz == 0 or abt) else round(min(100, dz + 10)),
        "ta4": round(aussen + 1.5, 1),
    }


def zaehler(t=None):
    t = time.time() if t is None else t
    s = t - 1.7e9
    waerme = 18500 + s * 0.00058
    strom_vd = 4980 + s * 0.000150
    strom_hz = 310 + s * 0.000008
    return {"outputProduced": round(waerme, 1), "compressor": round(strom_vd, 1), "eheater": round(strom_hz, 1),
            "electricity": round(strom_vd + strom_hz, 1)}


def tag_energie(datum):
    """Pseudozufällige, aber feste Tageswerte (kWh) – im Winter mehr."""
    r = random.Random(datum.toordinal())
    winter = 0.5 + 0.5 * math.cos(2 * math.pi * (datum.timetuple().tm_yday - 15) / 365.0)
    waerme = 8 + 52 * winter + r.uniform(-4, 4)
    cop = 3.0 + 1.6 * (1 - winter) + r.uniform(-0.3, 0.3)
    strom = waerme / cop
    hz = 0.0 if r.random() > 0.15 else r.uniform(0.5, 3.0)
    ww = 6.5 + r.uniform(-1, 1)
    return {"outputProduced": waerme, "electricity": strom + hz, "compressor": strom, "eheater": hz,
            "ch_out": waerme - ww, "dhw_out": ww, "ch_el": (waerme - ww) / cop, "dhw_el": ww / (cop * 0.8)}


def fv(pfad, v, u=None, state=None, typ="floatValue"):
    d = {"id": pfad, "type": typ, "writeable": 0, "recordable": 0, "value": v}
    if u:
        d["unitOfMeasure"] = u
    if state:
        d["state"] = state
    return d


def sv(pfad, v, erlaubt=None):
    d = {"id": pfad, "type": "stringValue", "writeable": 0, "value": v}
    if erlaubt:
        d["allowedValues"] = erlaubt
    return d


SENSOR_STATE = [{"open": -3276.8}, {"short": 3276.8}]
TAKT = 7200   # simulierter Zyklus in Sekunden (Heizen, Warmwasser, Abtauen, Pause)
VERSATZ = 0   # Zeitversatz, damit der Simulator in einer bestimmten Phase startet
SIGNALE = ["SRC.OutdoorTemp", "SC.DampOutdTemp", "SRC.CUHP.HP1.DripPanTemp", "SRC.CUHP.HP1.CompressorSpeedActual",
           "SRC.CUHP.HP1.DHWValve", "SRC.SystemPumpVolumeFlow", "SC.HC1.FlowTempSetp", "SRC.CUHP.SilentModeActive",
           "SRC.CUHP.HMI.EVUActive", "SRC.CUHP.HP1.ExpansionValveActual", "GWEEBUS.Status", "SRC.Simulator.Testwert"]


def ressource(pfad):
    a = anlage()
    z = zaehler()
    hs = "/heatSources/hs1/"
    R = {
        "/gateway/brand": sv("/gateway/brand", "Bosch"),
        "/gateway/versionFirmware": sv("/gateway/versionFirmware", "15.00.01"),
        "/gateway/versionHardware": sv("/gateway/versionHardware", "K40RF_v1"),
        "/gateway/wifi/ip/ipv4": sv("/gateway/wifi/ip/ipv4", "192.0.2.40"),
        "/gateway/wifi/mac": sv("/gateway/wifi/mac", "00:00:5E:00:53:40"),
        "/gateway/wifi/ssid": {"id": "/gateway/wifi/ssid", "type": "apList", "writeable": 0,
                               "values": [{"ssid": "SGVpbW5ldHo=", "strength": "-58", "secType": "WPA2"}]},
        "/gateway/tzInfo/timeZone": sv("/gateway/tzInfo/timeZone", "Europe/Berlin"),
        "/gateway/dataProcessing/status": sv("/gateway/dataProcessing/status", "completed", ["in_progress", "completed"]),
        "/system/type": sv("/system/type", "heatpump_single"),
        "/system/bus": sv("/system/bus", "EMS2_0"),
        "/system/basicInfo": {"id": "/system/basicInfo", "type": "systeminfo", "writeable": 0, "status": "completed",
                              "timeStamp": str(int(START)), "gatewayId": "000000001", "values": [
                                  {"Tok": "8", "Id": "8", "Ver": "7.10.02-5.40", "ProductName": "Compress CS5800iAW 12 E",
                                   "ModuleSerialNumber": "00000000000000000000001", "ModuleHwIdentStr": "XCU_THH",
                                   "ProductSerialNumber": "000000000000000000000000000000001"},
                                  {"Tok": "8", "Id": "65281", "Ver": "3.10.02-5.40", "ProductName": "AW 12 OR-T",
                                   "ModuleSerialNumber": "00000000000000000000002", "ModuleHwIdentStr": "XCU_SRH",
                                   "ProductSerialNumber": "000000000000000000000000000000002"},
                                  {"Tok": "72", "Id": "17", "Ver": "15.00.01",
                                   "ModuleSerialNumber": "00000000000000000000003", "ModuleHwIdentStr": "K40RF"}]},
        "/system/sensors/temperatures/outdoor_t1": fv("/system/sensors/temperatures/outdoor_t1", a["aussen"], "C", SENSOR_STATE),
        "/heatSources/actualSupplyTemperature": fv("/heatSources/actualSupplyTemperature", -3276.8, "C", SENSOR_STATE),
        "/heatSources/currentSupplySetpoint": fv("/heatSources/currentSupplySetpoint", 52.0 if a["dhw"] else 34.5, "C"),
        "/heatSources/returnTemperature": fv("/heatSources/returnTemperature", a["rl"], "C", SENSOR_STATE),
        "/heatSources/additionalHeater/flowTemp": fv("/heatSources/additionalHeater/flowTemp", round(a["vl"] + 0.4, 1), "C", SENSOR_STATE),
        "/heatSources/actualModulation": fv("/heatSources/actualModulation", a["dz"], "%"),
        "/heatSources/actualHeatDemand": {"id": "/heatSources/actualHeatDemand", "type": "arrayData", "writeable": 0,
                                          "values": a["anf"], "allowedValues": ["", "ch", "dhw", "frost"]},
        "/heatSources/compressor/powerElecActual": fv("/heatSources/compressor/powerElecActual", a["p_vd"], "W"),
        "/heatSources/eHeater/powerElecActual": fv("/heatSources/eHeater/powerElecActual", a["hz"], "W"),
        "/heatSources/Source/eHeater/status": sv("/heatSources/Source/eHeater/status", "dhw" if a["hz"] else "off"),
        "/heatSources/systemPressure": fv("/heatSources/systemPressure", 1.62, "bar"),
        "/heatSources/numberOfStarts": fv("/heatSources/numberOfStarts", 2210 + int((time.time() - 1.79e9) / 1800)),
        "/heatSources/workingTime/totalSystem": fv("/heatSources/workingTime/totalSystem", int(9.1e6 + (time.time() - 1.79e9) * 0.62), "s"),
        "/heatSources/numberOfRefrigerantCircuitsOnline": fv("/heatSources/numberOfRefrigerantCircuitsOnline", 1, typ="integerValue"),
        "/heatSources/sensors/evaporatorTemp_tl2": fv("/heatSources/sensors/evaporatorTemp_tl2", a["luft"], "C", SENSOR_STATE),
        "/heatSources/dhw/cylinderTemperature": fv("/heatSources/dhw/cylinderTemperature", a["ww"], "C", SENSOR_STATE),
        "/heatSources/pvContactState": sv("/heatSources/pvContactState", "off"),
        "/heatSources/fallbackOperation/status": sv("/heatSources/fallbackOperation/status", "normal"),
        "/heatSources/emStatus": sv("/heatSources/emStatus", "inactive"),
        "/heatSources/emon/totalConsumption": {"id": "/heatSources/emon/totalConsumption", "type": "emonValue", "writeable": 0,
                                               "unit": "kWh", "values": [{k: v} for k, v in z.items()]},
        "/heatSources/emon/chConsumption": {"id": "/heatSources/emon/chConsumption", "type": "emonValue", "writeable": 0, "unit": "kWh",
                                            "values": [{"outputProduced": round(z["outputProduced"] * 0.83, 1)},
                                                       {"electricity": round(z["electricity"] * 0.79, 1)}]},
        "/heatSources/emon/dhwConsumption": {"id": "/heatSources/emon/dhwConsumption", "type": "emonValue", "writeable": 0, "unit": "kWh",
                                             "values": [{"outputProduced": round(z["outputProduced"] * 0.17, 1)},
                                                        {"electricity": round(z["electricity"] * 0.21, 1)}]},
        "/notifications": {"id": "/notifications", "type": "errorList", "writeable": 0,
                           "values": ([{"dcd": "A11", "ccd": 3091, "orig": "8", "dlv": "8", "fc": "4"}]
                                      if int(time.time() / 600) % 6 == 0 else [])},
        "/system/powerConstraints/silentMode/status": sv("/system/powerConstraints/silentMode/status",
                                                         "active" if time.localtime().tm_hour >= 22 or time.localtime().tm_hour < 6 else "inactive"),
        "/system/powerConstraints/externalInputs/appliancePowerBlock/status": sv("/system/powerConstraints/externalInputs/appliancePowerBlock/status", "inactive"),
        "/system/powerConstraints/externalInputs/appliancePowerLimit/status": sv("/system/powerConstraints/externalInputs/appliancePowerLimit/status", "inactive"),
        "/system/powerConstraints/lowSourceTempStopHeating/status": sv("/system/powerConstraints/lowSourceTempStopHeating/status", "inactive"),
        "/system/variableTariff/supportStatus": {"id": "/system/variableTariff/supportStatus", "type": "arrayData", "writeable": 0,
                                                 "values": ["vta_gateway"]},
        "/system/variableTariff/ch/status": sv("/system/variableTariff/ch/status", "active"),
        "/system/variableTariff/dhw/status": sv("/system/variableTariff/dhw/status", "active"),
        "/system/variableTariff/currentPriceCatagorization": fv("/system/variableTariff/currentPriceCatagorization", 2),
        # Wärmeerzeuger 1 (Außeneinheit)
        hs + "heatPumpType": sv(hs + "heatPumpType", "air_water"),
        hs + "refrigerant/status": sv(hs + "refrigerant/status", a["status"]),
        hs + "refrigerant/compressorActualSpeed": fv(hs + "refrigerant/compressorActualSpeed", a["dz"], "%", typ="integerValue"),
        hs + "refrigerant/compressorTemp": fv(hs + "refrigerant/compressorTemp", a["verd_t"], "C"),
        hs + "refrigerant/liquidPipeHeatingTemp": fv(hs + "refrigerant/liquidPipeHeatingTemp", a["fluessig"], "C"),
        hs + "refrigerant/suctionGasTemp": fv(hs + "refrigerant/suctionGasTemp", a["saug"], "C"),
        hs + "refrigerant/hotGasTemp": fv(hs + "refrigerant/hotGasTemp", a["heissgas"], "C"),
        hs + "refrigerant/highPressureTemp": fv(hs + "refrigerant/highPressureTemp", a["hd"], "C"),
        hs + "refrigerant/lowPressureTemp": fv(hs + "refrigerant/lowPressureTemp", a["nd"], "C"),
        hs + "refrigerant/heatCarrierPumpSpeed": fv(hs + "refrigerant/heatCarrierPumpSpeed", 0 if a["fl"] == 0 else 64, "%", typ="integerValue"),
        hs + "oduFanSpeed": fv(hs + "oduFanSpeed", a["luefter"], "%", typ="integerValue"),
        hs + "pumpVolumeFlow": fv(hs + "pumpVolumeFlow", a["fl"], "l/h", typ="integerValue"),
        hs + "supplyFlowCondenserTemp": fv(hs + "supplyFlowCondenserTemp", a["vl"], "C", SENSOR_STATE),
        hs + "returnFlowTemp": fv(hs + "returnFlowTemp", a["rl"], "C", SENSOR_STATE),
        hs + "safetyBoard/status": sv(hs + "safetyBoard/status", "normal"),
        hs + "numberOfStarts": {"id": hs + "numberOfStarts", "type": "emonValue", "writeable": 0,
                                "values": [{"ch": 1830}, {"dhw": 380}, {"total": 2210}]},
        # Heizkreis 1
        "/heatingCircuits/hc1/overallStatus": sv("/heatingCircuits/hc1/overallStatus", "ch_enabled"),
        "/heatingCircuits/hc1/currentSuWiMode": sv("/heatingCircuits/hc1/currentSuWiMode", "forced"),
        "/heatingCircuits/hc1/currentRoomSetpoint": fv("/heatingCircuits/hc1/currentRoomSetpoint", 21.0, "C"),
        "/heatingCircuits/hc1/roomtemperature": fv("/heatingCircuits/hc1/roomtemperature", 21.3, "C"),
        "/heatingCircuits/hc1/actualHumidity": fv("/heatingCircuits/hc1/actualHumidity", 255, "%", [{"invalid": 255}]),
        "/heatingCircuits/hc1/pumpStatus": sv("/heatingCircuits/hc1/pumpStatus", "off" if (a["dhw"] or a["status"] == "idle") else "on"),
        "/heatingCircuits/hc1/maxFlowTemp": fv("/heatingCircuits/hc1/maxFlowTemp", 45, "C"),
        # Warmwasser 1
        "/dhwCircuits/dhw1/actualTemp": fv("/dhwCircuits/dhw1/actualTemp", a["ww"], "C"),
        "/dhwCircuits/dhw1/currentSetpoint": fv("/dhwCircuits/dhw1/currentSetpoint", 50.0, "C"),
        "/dhwCircuits/dhw1/currentTemperatureLevel": sv("/dhwCircuits/dhw1/currentTemperatureLevel", "high"),
        "/dhwCircuits/dhw1/overallStatus": sv("/dhwCircuits/dhw1/overallStatus", "auto"),
        "/dhwCircuits/dhw1/tdrunningStatus": sv("/dhwCircuits/dhw1/tdrunningStatus", "off"),
        "/dhwCircuits/dhw1/chargeRemainingTime": fv("/dhwCircuits/dhw1/chargeRemainingTime", 0, "mins"),
        # Zone 1
        "/zones/zone1/name": {"id": "/zones/zone1/name", "type": "stringValue", "writeable": 1, "value": "AFcAbwBoAG4AZQBu",
                              "valueConfig": {"charset": "UTF16", "codingType": "base64", "maxLength": 49}},
        "/zones/zone1/currentRoomSetpoint": fv("/zones/zone1/currentRoomSetpoint", 21.0, "C"),
    }
    if pfad == "/signals":
        return {"id": "/signals", "type": "refEnum", "writeable": 0,
                "references": [{"id": "/signals/" + s, "uri": "http://192.0.2.40/signals/" + s} for s in SIGNALE]}
    sig = {
        "SRC.OutdoorTemp": fv("", a["aussen"], "C"), "SC.DampOutdTemp": fv("", round(a["aussen"] + 0.8, 1), "C"),
        "SRC.CUHP.HP1.DripPanTemp": fv("", a["ta4"], "C"),
        "SRC.CUHP.HP1.CompressorSpeedActual": fv("", a["dz"], "%", typ="integerValue"),
        "SRC.CUHP.HP1.DHWValve": fv("", 1 if a["dhw"] else 0, typ="integerValue"),
        "SRC.SystemPumpVolumeFlow": fv("", a["fl"], "l/h", typ="integerValue"),
        "SC.HC1.FlowTempSetp": fv("", 34 if a["status"] != "idle" else 0, "C", [{"OFF_COOL": 90}, {"OFF_HEAT": 0}], typ="integerValue"),
        "SRC.CUHP.SilentModeActive": fv("", 0, typ="integerValue"),
        "SRC.CUHP.HMI.EVUActive": fv("", 0, typ="integerValue"),
        "SRC.CUHP.HP1.ExpansionValveActual": fv("", 0 if a["dz"] == 0 else 38, "%"),
        "GWEEBUS.Status": sv("", "connected"),
        "SRC.Simulator.Testwert": fv("", 42.5, "K"),
    }
    if pfad.startswith("/signals/"):
        x = sig.get(pfad[len("/signals/"):])
        if x:
            x = dict(x, id=pfad)
        return x
    return R.get(pfad)


def aufzeichnung(pfad, q):
    """/recordings/heatSources/emon/<bereich>/<teil>?sampleRate=...&startDate=..."""
    teile = pfad.strip("/").split("/")
    if len(teile) != 5 or teile[2] != "emon":
        return None
    bereich, teil = teile[3], teile[4]
    schl = {("total", "outputProduced"): "outputProduced", ("total", "electricity"): "electricity",
            ("total", "compressor"): "compressor", ("total", "eheater"): "eheater",
            ("ch", "outputProduced"): "ch_out", ("ch", "electricity"): "ch_el",
            ("dhw", "outputProduced"): "dhw_out", ("dhw", "electricity"): "dhw_el"}.get((bereich, teil))
    if not schl:
        return None
    rate = (q.get("sampleRate") or [""])[0]
    if rate not in ("PT1H", "P1D", "P1M"):
        return "400"
    heute = dt.date.today()
    try:
        start = dt.date.fromisoformat((q.get("startDate") or [heute.isoformat()])[0])
    except ValueError:
        return "400"
    rec = []
    tz = dt.datetime.now().astimezone().strftime("%z")
    tz = tz[:3] + ":" + tz[3:]
    if rate == "P1D":
        d = start
        while d <= heute:
            v = tag_energie(d)[schl]
            if d == heute:
                v *= (time.time() - time.mktime(heute.timetuple())) / 86400.0
            rec.append({"y": round(v, 2), "c": 24})
            d += dt.timedelta(days=1)
        st = start.isoformat() + "T00:00:00" + tz
    elif rate == "P1M":
        d = start.replace(day=1)
        st = d.isoformat() + "T00:00:00" + tz
        while d <= heute:
            summe, x = 0.0, d
            while x.month == d.month and x <= heute:
                summe += tag_energie(x)[schl]
                x += dt.timedelta(days=1)
            rec.append({"y": round(summe, 1), "c": 500})
            d = x if x.month != d.month else (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    else:
        t = dt.datetime.combine(start, dt.time())
        st = t.isoformat() + tz
        jetzt = dt.datetime.now()
        while t <= jetzt:
            tag = tag_energie(t.date())[schl]
            form = 1.0 + 0.5 * math.cos(2 * math.pi * (t.hour - 5) / 24.0)
            rec.append({"y": round(tag / 24.0 * form, 3), "c": 1})
            t += dt.timedelta(hours=1)
    return {"id": pfad, "type": "yRecordingExtended", "writeable": 0, "recordingType": "actual", "unitOfMeasure": "kWh",
            "recordedResource": {"id": pfad.replace("/recordings", ""), "uri": "http://192.0.2.40" + pfad.replace("/recordings", "")},
            "values": [{"sampleRate": rate, "startTime": st, "endTime": st, "recording": rec}]}


# ----------------------------------------------------------------------
class Basis(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "K40RF-Simulator"
    disable_nagle_algorithm = True

    def log_message(self, fmt, *args):
        pass

    def _antwort(self, code, obj=None, text=None):
        if obj is not None:
            body = json.dumps(obj).encode()
            ctype = "application/json"
        else:
            body = (text or "").encode()
            ctype = "text/plain"
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _token(self):
        a = self.headers.get("Authorization") or ""
        if not a.startswith("Bearer "):
            return None
        tok = a[7:].strip()
        with Z.lock:
            return tok if tok in Z.tokens else None

    def _formular(self):
        n = int(self.headers.get("Content-Length") or 0)
        roh = self.rfile.read(n).decode() if n else ""
        return {k: v[0] for k, v in parse_qs(roh).items()}


class AuthHandler(Basis):
    def do_POST(self):
        p = urlparse(self.path).path
        if not (self.headers.get("Content-Type") or "").startswith("application/x-www-form-urlencoded"):
            return self._antwort(415, {"error": "Unsupported Media Type"})
        f = self._formular()
        if p == "/auth/token":
            if f.get("grant_type") != "password" or f.get("username") != LOGIN or f.get("password") != PASSWORT:
                return self._antwort(400, {"error": "invalid_grant"})
            if not Z.knopf_immer and time.time() > Z.knopf_bis:
                return self._antwort(412, {"error": "physical_proximity_unproven"})
            with Z.lock:
                if len(Z.tokens) >= MAX_TOKENS:
                    return self._antwort(507, {"error": "Token database full"})
                tok = secrets.token_urlsafe(32)
                Z.tokens[tok] = {"token_type": "Bearer", "token_id": str(Z.naechste_id),
                                 "client_name": f.get("client_name", ""), "created_at": int(time.time())}
                Z.naechste_id += 1
                Z.speichern()
            print(f"[Simulator] Token angelegt für „{f.get('client_name', '')}“")
            return self._antwort(200, {"access_token": tok, "token_type": "Bearer", "scope": "open_api.read"})
        if p == "/auth/revoke":
            if not self._token():
                return self._antwort(401, {"error": "Unauthorized"})
            tid = f.get("token_id")
            with Z.lock:
                weg = [t for t, d in Z.tokens.items() if d["token_id"] == tid]
                for t in weg:
                    Z.tokens.pop(t)
                Z.speichern()
            return self._antwort(200 if weg else 404, {} if weg else {"error": "not found"})
        return self._antwort(404, {"error": "not found"})

    def do_GET(self):
        if urlparse(self.path).path != "/auth/token":
            return self._antwort(403, {"error": "Forbidden"})
        if not self._token():
            return self._antwort(401, {"error": "Unauthorized"})
        with Z.lock:
            return self._antwort(200, list(Z.tokens.values()))


class DatenHandler(Basis):
    def do_GET(self):
        u = urlparse(self.path)
        Z.anfragen += 1
        if Z.langsam_ms:
            time.sleep(Z.langsam_ms / 1000.0)
        if u.path.startswith("/auth/"):
            return self._antwort(403, {"error": "Forbidden"})
        if not self._token():
            return self._antwort(401, {"error": "Unauthorized"})
        if u.path.startswith("/recordings/"):
            r = aufzeichnung(u.path, parse_qs(u.query))
            if r == "400":
                return self._antwort(400, {"error": "Bad Request"})
            return self._antwort(200, r) if r else self._antwort(404, {"error": "Not Found"})
        r = ressource(u.path)
        if r is None:
            return self._antwort(404, {"error": "Not Found"})
        return self._antwort(200, r)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def zertifikat():
    """Erzeugt ein selbstsigniertes Zertifikat mit openssl (wie beim echten Gateway)."""
    exe = shutil.which("openssl")
    if not exe:
        return None
    d = tempfile.mkdtemp(prefix="k40sim-")
    cert, key = os.path.join(d, "cert.pem"), os.path.join(d, "key.pem")
    r = subprocess.run([exe, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", key, "-out", cert,
                        "-days", "3650", "-subj", "/CN=K40RF-SIMULATOR"], capture_output=True)
    return (cert, key) if r.returncode == 0 else None


def starten(auth_port=9442, daten_port=9443, tls=True, knopf_immer=False, langsam_ms=0, bind="0.0.0.0",
            token_datei=None):
    """Startet den Simulator in Hintergrund-Threads. Liefert (auth_server, daten_server, tls_aktiv)."""
    global Z
    Z = Zustand(knopf_immer, langsam_ms, token_datei)
    a = Server((bind, auth_port), AuthHandler)
    d = Server((bind, daten_port), DatenHandler)
    tls_aktiv = False
    if tls:
        z = zertifikat()
        if z:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(*z)
            a.socket = ctx.wrap_socket(a.socket, server_side=True)
            d.socket = ctx.wrap_socket(d.socket, server_side=True)
            tls_aktiv = True
    for s in (a, d):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    return a, d, tls_aktiv


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--auth-port", type=int, default=9442)
    ap.add_argument("--daten-port", type=int, default=9443)
    ap.add_argument("--http", action="store_true", help="ohne TLS (im Dashboard dann \"tls\": false)")
    ap.add_argument("--knopf-immer", action="store_true", help="Tastendruck gilt immer als erfolgt")
    ap.add_argument("--langsam", type=int, default=0, metavar="MS", help="künstliche Antwortzeit je Anfrage")
    ap.add_argument("--phase", type=float, default=None, metavar="0..1",
                    help="Startphase des Zyklus: 0.1 Heizen, 0.6 Warmwasser, 0.78 Abtauen, 0.9 Pause")
    args = ap.parse_args()
    global VERSATZ
    if args.phase is not None:
        VERSATZ = (args.phase % 1.0) * TAKT - (time.time() % TAKT)
    a, d, tls = starten(args.auth_port, args.daten_port, not args.http, args.knopf_immer, args.langsam,
                        token_datei=os.path.join(tempfile.gettempdir(), f"k40sim_tokens_{args.daten_port}.json"))
    if not args.http and not tls:
        print("Hinweis: openssl nicht gefunden – Simulator läuft OHNE TLS. In config.json \"tls\": false setzen.")
    print(f"K40RF-Simulator läuft: Token-Port {args.auth_port}, Daten-Port {args.daten_port}, "
          f"{'HTTPS' if tls else 'HTTP'}")
    print(f"Login: {LOGIN}   Pass: ABCD-EFGH-IJKL")
    print("Tastendruck gilt 5 Minuten lang als erfolgt – Enter drücken, um ihn erneut auszulösen. Strg+C beendet.")
    try:
        while True:
            line = sys.stdin.readline()
            if not line:
                time.sleep(3600)
                continue
            Z.knopf()
            print("[Simulator] Tasten WLAN + Wireless „gedrückt“ – 5 Minuten Zeit für die Token-Anforderung")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
