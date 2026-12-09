"""Abfrage des Gateways: Erkennung der vorhandenen Ressourcen, zyklisches Lesen,
berechnete Werte, Verlauf (48 h) und Energie-Auswertung."""

import json
import os
import re
import threading
import time
from collections import deque

from . import katalog as K
from .energie import Energie, ZAEHLER_PFAD
from .k40 import K40Client, K40Fehler
from .werte import umwandeln

ERKENNUNG_ALLE_S = 24 * 3600      # vollständige Erkennung einmal am Tag
AUFZEICHNUNG_ALLE_S = 3600        # Gateway-Aufzeichnungen stündlich
VERLAUF_ALLE_S = 60
STATISCH_ALLE_S = 6 * 3600        # Gerätedaten (Module, Firmware …) alle 6 h


class TokenUngueltig(Exception):
    pass


# ----------------------------------------------------------------------
# Pfad -> Katalogeintrag
# ----------------------------------------------------------------------
_GLOBAL = {e.pfad: e for e in K.GLOBAL}
_FAM_RE = {}
for _fam, (_pre, _ids, *_r) in K.FAMILIEN.items():
    _a, _b = _pre.split("{id}")
    _FAM_RE[_fam] = re.compile("^" + re.escape(_a) + r"(?P<id>[A-Za-z]+\d+)" + re.escape(_b) + "(?P<suf>.+)$")
_FAM_CACHE = {}


def eintrag_fuer_pfad(pfad):
    if pfad in _GLOBAL:
        return _GLOBAL[pfad]
    if pfad.startswith("/signals/"):
        return K.signal_eintrag(pfad)
    for fam, rx in _FAM_RE.items():
        m = rx.match(pfad)
        if m and m.group("id") in K.FAMILIEN[fam][1]:
            key = (fam, m.group("id"))
            if key not in _FAM_CACHE:
                _FAM_CACHE[key] = {e.pfad: e for e in K.familien_eintraege(fam, m.group("id"))}
            e = _FAM_CACHE[key].get(pfad)
            if e:
                return e
    return None


# ----------------------------------------------------------------------
# Kernwerte für die Übersicht: erster vorhandener Kandidat gewinnt.
# "{hs}" steht für alle erkannten Wärmeerzeuger (hs1 … hs6).
# ----------------------------------------------------------------------
KERN = {
    "aussen": ["/system/sensors/temperatures/outdoor_t1", "/signals/SRC.OutdoorTemp"],
    "vorlauf": ["/heatSources/actualSupplyTemperature", "/heatSources/{hs}/supplyFlowCondenserTemp",
                "/heatSources/additionalHeater/flowTemp", "/signals/SRC.IntFlowTemp"],
    "vorlauf_soll": ["/heatSources/currentSupplySetpoint", "/signals/SC.HC1.FlowTempSetp"],
    "ruecklauf": ["/heatSources/returnTemperature", "/heatSources/{hs}/returnFlowTemp",
                  "/signals/SRC.CUHP.HP1.ReturnTemp"],
    "tc3": ["/heatSources/{hs}/supplyFlowCondenserTemp"],
    "tc0": ["/heatSources/{hs}/returnFlowTemp", "/heatSources/returnTemperature", "/signals/SRC.CUHP.HP1.ReturnTemp"],
    "tc1": ["/heatSources/additionalHeater/flowTemp", "/signals/SRC.IntFlowTemp"],
    "ww": ["/dhwCircuits/dhw1/actualTemp", "/heatSources/dhw/cylinderTemperature", "/signals/SRC.IntDHW.CylTemp"],
    "ww_oben": ["/heatSources/dhw/cylinderUpperTemp"],
    "ww_soll": ["/dhwCircuits/dhw1/currentSetpoint"],
    "ww_stufe": ["/dhwCircuits/dhw1/currentTemperatureLevel"],
    "ww_status": ["/dhwCircuits/dhw1/overallStatus"],
    "ww_td": ["/dhwCircuits/dhw1/tdrunningStatus"],
    "verdichter_w": ["/heatSources/compressor/powerElecActual", "/heatSources/{hs}/refrigerant/compressorElecPowerActual"],
    "heizstab_w": ["/heatSources/eHeater/powerElecActual"],
    "heizstab_kw": ["/heatSources/eHeater/powerElecActualLowResolution"],
    "heizstab_status": ["/heatSources/Source/eHeater/status"],
    "modulation": ["/heatSources/actualModulation"],
    "drehzahl": ["/heatSources/{hs}/refrigerant/compressorActualSpeed", "/signals/SRC.CUHP.HP1.CompressorSpeedActual"],
    "ventilator": ["/heatSources/{hs}/oduFanSpeed"],
    "pumpe": ["/heatSources/{hs}/refrigerant/heatCarrierPumpSpeed", "/signals/SRC.CHPumpModulation"],
    "volumenstrom": ["/heatSources/{hs}/pumpVolumeFlow", "/signals/SRC.SystemPumpVolumeFlow"],
    "status": ["/heatSources/{hs}/refrigerant/status"],
    "anforderung": ["/heatSources/actualHeatDemand"],
    "druck": ["/heatSources/systemPressure"],
    "tl2": ["/heatSources/sensors/evaporatorTemp_tl2"],
    "tr1": ["/heatSources/{hs}/refrigerant/compressorTemp"],
    "tr3": ["/heatSources/{hs}/refrigerant/liquidPipeHeatingTemp"],
    "tr4": ["/heatSources/{hs}/refrigerant/liquidPipeCoolingTemp"],
    "tr5": ["/heatSources/{hs}/refrigerant/suctionGasTemp"],
    "tr6": ["/heatSources/{hs}/refrigerant/hotGasTemp"],
    "ph1": ["/heatSources/{hs}/refrigerant/highPressureTemp"],
    "pl1": ["/heatSources/{hs}/refrigerant/lowPressureTemp"],
    "ta4": ["/signals/SRC.CUHP.HP1.DripPanTemp"],
    "ww_ventil": ["/signals/SRC.CUHP.HP1.DHWValve"],
    "hk_raum": ["/heatingCircuits/hc1/roomtemperature", "/zones/zone1/averageCurrentTemperature"],
    "hk_raum_soll": ["/heatingCircuits/hc1/currentRoomSetpoint", "/zones/zone1/currentRoomSetpoint"],
    "hk_status": ["/heatingCircuits/hc1/overallStatus"],
    "hk_pumpe": ["/heatingCircuits/hc1/pumpStatus"],
    "hk_suwi": ["/heatingCircuits/hc1/currentSuWiMode"],
    "starts": ["/heatSources/numberOfStarts", "/heatSources/{hs}/numberOfStarts#total"],
    "betriebszeit": ["/heatSources/workingTime/totalSystem"],
    "meldungen": ["/notifications#anzahl"],
    "meldungen_codes": ["/notifications#codes"],
    "pv_kontakt": ["/heatSources/pvContactState"],
    "wp_typ": ["/heatSources/{hs}/heatPumpType"],
    "systemtyp": ["/system/type"],
    "notbetrieb": ["/heatSources/fallbackOperation/status"],
    "tarif_heizen": ["/system/variableTariff/ch/status"],
    "tarif_ww": ["/system/variableTariff/dhw/status"],
    "tarif_stufe": ["/system/variableTariff/currentPriceCatagorization"],
    "gw_firmware": ["/gateway/versionFirmware"],
    "gw_hardware": ["/gateway/versionHardware"],
    "gw_marke": ["/gateway/brand"],
}

# Berechnete Werte: id -> (bezeichnung, topic, einheit, nachkommastellen)
BERECHNET = {
    "calc:el_leistung": ("El. Leistung gesamt (Verdichter + Heizstab)", "berechnet/el_leistung_w", "W", 0),
    "calc:th_leistung": ("Heizleistung (geschätzt aus Volumenstrom × ΔT)", "berechnet/heizleistung_w", "W", 0),
    "calc:cop_aktuell": ("Momentane Arbeitszahl (geschätzt)", "berechnet/cop_aktuell", "", 2),
    "calc:spreizung": ("Spreizung Vorlauf – Rücklauf", "berechnet/spreizung_k", "K", 1),
    "calc:betrieb": ("Betriebsart", "berechnet/betriebsart", "", 0),
    "calc:waerme_heute": ("Wärme heute", "berechnet/waerme_heute_kwh", "kWh", 2),
    "calc:strom_heute": ("Strom heute", "berechnet/strom_heute_kwh", "kWh", 2),
    "calc:cop_heute": ("Arbeitszahl heute", "berechnet/cop_heute", "", 2),
    "calc:cop_gestern": ("Arbeitszahl gestern", "berechnet/cop_gestern", "", 2),
    "calc:cop_monat": ("Arbeitszahl laufender Monat", "berechnet/cop_monat", "", 2),
    "calc:cop_vormonat": ("Arbeitszahl Vormonat", "berechnet/cop_vormonat", "", 2),
    "calc:jaz": ("Jahresarbeitszahl (letzte 12 Monate)", "berechnet/jaz", "", 2),
}


# ----------------------------------------------------------------------
class Verlauf:
    FELDER = ["aussen", "vorlauf", "ruecklauf", "ww", "verdichter_w", "heizstab_w", "th_w", "modulation"]

    def __init__(self, pfad):
        self.pfad = pfad
        self.lock = threading.Lock()
        self.punkte = deque(maxlen=48 * 60 + 30)
        try:
            with open(pfad, "r", encoding="utf-8") as f:
                d = json.load(f)
            grenze = time.time() - 48 * 3600
            for p in d.get("punkte", []):
                if isinstance(p, list) and len(p) == len(self.FELDER) + 1 and p[0] >= grenze:
                    self.punkte.append(p)
        except (OSError, ValueError, AttributeError, TypeError):
            pass

    def add(self, t, werte):
        p = [int(t)]
        for f in self.FELDER:
            v = werte.get(f)
            p.append(None if v is None else round(float(v), 1))
        with self.lock:
            self.punkte.append(p)

    def get(self, stunden):
        grenze = time.time() - stunden * 3600
        with self.lock:
            return [p for p in self.punkte if p[0] >= grenze]

    def save(self):
        with self.lock:
            daten = {"felder": self.FELDER, "punkte": list(self.punkte)}
        try:
            tmp = self.pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(daten, f, separators=(",", ":"))
            os.replace(tmp, self.pfad)
        except OSError:
            pass


# ----------------------------------------------------------------------
class Abfrage(threading.Thread):
    def __init__(self, cfg_getter, log, daten_dir):
        super().__init__(daemon=True, name="Abfrage")
        self.cfg_getter = cfg_getter
        self.log = log
        self.daten_dir = daten_dir
        self.cache_pfad = os.path.join(daten_dir, "erkennung.json")
        self.lock = threading.Lock()
        self.werte = {}        # id -> {"v", "t", "ts"}
        self.meta = {}         # id -> {label, gruppe, topic, u, d, pfad, stufe, familie, index}
        self.extra = {}        # id -> Zusatzdaten (z. B. Modulliste, Meldungsliste)
        self.aktiv = {}        # pfad -> Katalogeintrag
        self.fehlzaehler = {}  # pfad -> Anzahl 404 in Folge
        self.meta_version = 1
        self.kern = {}
        self.status = {"verbunden": False, "fehler": "", "zustand": "startet", "letzte_abfrage": 0,
                       "dauer_ms": 0, "anfragen": 0, "erkennung": None, "letzte_erkennung": 0,
                       "ressourcen": 0, "token_ungueltig": False, "tls_kompatibel": False}
        self.listeners = []
        self._stop = threading.Event()
        self._reload = threading.Event()
        self._erkennen = threading.Event()
        self.client = None
        self._client_key = None
        self._cache_host = ""
        self._letzte_langsam = 0.0
        self._letzte_statisch = 0.0
        self._letzte_aufz_versuch = 0.0
        self._letzter_verlauf = 0.0
        self._letztes_speichern = time.time()
        self.verlauf = Verlauf(os.path.join(daten_dir, "verlauf.json"))
        self.energie = Energie(os.path.join(daten_dir, "tageszaehler.json"), log)
        self.energie_daten = self.energie.auswertung()

    # ------------------------------------------------------------------ Steuerung
    def stop(self):
        self._stop.set()
        self._reload.set()
        self.verlauf.save()
        if self.client:
            self.client.close()

    def reload(self):
        self._reload.set()

    def neu_erkennen(self):
        self._erkennen.set()
        self._reload.set()

    def aufzeichnungen_neu(self):
        self._letzte_aufz_versuch = 0.0
        self._reload.set()

    def _warten(self, s):
        self._reload.wait(max(0.1, s))
        self._reload.clear()

    # ------------------------------------------------------------------ Erkennungs-Cache
    def _cache_laden(self):
        try:
            with open(self.cache_pfad, "r", encoding="utf-8") as f:
                d = json.load(f)
            pfade = [p for p in d.get("pfade", []) if isinstance(p, str)]
            akt = {}
            for p in pfade:
                e = eintrag_fuer_pfad(p)
                if e:
                    akt[p] = e
            if akt:
                self.aktiv = akt
                self._cache_host = str(d.get("host") or "")
                self.status["letzte_erkennung"] = float(d.get("zeit") or 0)
                self.status["ressourcen"] = len(akt)
                self.log(f"{len(akt)} bekannte Ressourcen aus der letzten Erkennung geladen")
        except (OSError, ValueError, AttributeError):
            pass

    def _cache_speichern(self, host):
        try:
            tmp = self.cache_pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"host": host, "zeit": time.time(), "pfade": sorted(self.aktiv)}, f, indent=1)
            os.replace(tmp, self.cache_pfad)
        except OSError as e:
            self.log(f"Erkennung konnte nicht gespeichert werden: {e}")

    # ------------------------------------------------------------------ Hauptschleife
    def run(self):
        self._cache_laden()
        pause = 0.0
        while not self._stop.is_set():
            g = self.cfg_getter()["gateway"]
            if not g["host"]:
                self._zustand("Keine Gateway-Adresse eingestellt", False)
                self._warten(5)
                continue
            if not g["token"]:
                self._zustand("Kein Zugangstoken – bitte unter Einstellungen anfordern", False)
                self._warten(5)
                continue
            key = (g["host"], g["token"], g["auth_port"], g["daten_port"], g["tls"], g["timeout_s"])
            if key != self._client_key:
                if self.client:
                    self.client.close()
                self.client = K40Client(g["host"], g["token"], g["auth_port"], g["daten_port"],
                                        g["tls"], g["timeout_s"])
                self._client_key = key
                self.status["token_ungueltig"] = False
                if self._cache_host and self._cache_host != g["host"]:
                    self._alles_vergessen()
            if self.status["token_ungueltig"]:
                self._warten(30)
                continue
            try:
                faellig = (not self.aktiv or self._erkennen.is_set() or
                           time.time() - self.status["letzte_erkennung"] > ERKENNUNG_ALLE_S)
                if faellig:
                    self._erkennen.clear()
                    self._erkennung(g)
                t0 = time.time()
                self._zyklus(g)
                pause = max(1.0, float(g["intervall_s"]) - (time.time() - t0))
            except TokenUngueltig as e:
                self.status["token_ungueltig"] = True
                self._zustand(f"Token abgelehnt (HTTP {e}) – bitte neues Token anfordern", False)
                self.log(f"Gateway lehnt das Token ab (HTTP {e}). Abfrage angehalten.")
                pause = 30
            except K40Fehler as e:
                war = self.status["verbunden"]
                self._zustand(str(e), False)
                if war or self.status.get("_gemeldet") != str(e):
                    self.log(f"Gateway: {e}")
                    self.status["_gemeldet"] = str(e)
                pause = min(max(pause * 2, 5.0), 120.0) if not war else 5.0
                self.status["erkennung"] = None
            except Exception as e:  # noqa: BLE001 – Thread darf nie sterben
                self.log(f"Interner Fehler in der Abfrage: {e.__class__.__name__}: {e}")
                pause = 30
            if time.time() - self._letztes_speichern > 600:
                self.verlauf.save()
                self._letztes_speichern = time.time()
            self._warten(pause)

    def _zustand(self, text, verbunden):
        self.status["zustand"] = text
        self.status["verbunden"] = verbunden
        self.status["fehler"] = "" if verbunden else text

    def _alles_vergessen(self):
        with self.lock:
            self.aktiv = {}
            self.werte.clear()
            self.meta.clear()
            self.extra.clear()
            self.meta_version += 1
        self.status["letzte_erkennung"] = 0

    # ------------------------------------------------------------------ Lesen
    def _hole(self, pfad):
        status, j = self.client.get(pfad)
        if status in (401, 403):
            raise TokenUngueltig(status)
        return status, j

    def _uebernehmen(self, e, j):
        werte = umwandeln(e, j)
        if not werte:
            return False
        jetzt = time.time()
        with self.lock:
            for w in werte:
                wid = w["id"]
                if wid not in self.meta:
                    self.meta[wid] = {"label": w["label"], "gruppe": w["gruppe"], "topic": w["topic"],
                                      "u": w["u"], "d": w["d"], "pfad": w["pfad"], "stufe": w["stufe"],
                                      "familie": e.familie, "index": e.index, "o": e.ord}
                    self.meta_version += 1
                elif self.meta[wid]["u"] != w["u"]:
                    self.meta[wid]["u"] = w["u"]
                    self.meta_version += 1
                self.werte[wid] = {"v": w["v"], "t": w["t"], "ts": jetzt}
                if "x" in w:
                    self.extra[wid] = w["x"]
        if e.pfad == ZAEHLER_PFAD:
            teile = {}
            with self.lock:
                for k in ("outputProduced", "electricity", "compressor", "eheater"):
                    w = self.werte.get(ZAEHLER_PFAD + "#" + k)
                    if w and isinstance(w["v"], (int, float)):
                        teile[k] = w["v"]
            if teile:
                self.energie.zaehler_merken(teile)
        return True

    def _entfernen(self, pfad):
        with self.lock:
            self.aktiv.pop(pfad, None)
            for wid in [w for w in self.meta if w == pfad or w.startswith(pfad + "#")]:
                self.meta.pop(wid, None)
                self.werte.pop(wid, None)
                self.extra.pop(wid, None)
            self.meta_version += 1

    def _probe(self, pfad, e, fehler):
        """Fragt eine Ressource bei der Erkennung ab. fehler: Liste für Netzwerkfehler in Folge."""
        try:
            status, j = self._hole(pfad)
            fehler.clear()
        except K40Fehler:
            fehler.append(1)
            if len(fehler) >= 3:
                raise
            return False
        finally:
            st = self.status["erkennung"]
            if st:
                st["fertig"] += 1
        if status == 200 and isinstance(j, dict):
            return self._uebernehmen(e, j)
        return False

    def _erkennung(self, g):
        t0 = time.time()
        geschaetzt = len(K.GLOBAL) + 60
        self.status["erkennung"] = {"fertig": 0, "gesamt": geschaetzt, "schritt": "Anlagendaten"}
        self._zustand("Erkennung der vorhandenen Werte läuft …", True)
        self.log("Erkennung startet – prüfe, welche Werte die Anlage liefert …")
        gefunden = {}
        fehler = []
        for e in K.GLOBAL:
            if self._stop.is_set():
                return
            if self._probe(e.pfad, e, fehler):
                gefunden[e.pfad] = e
        for fam, (_pre, ids, _t, apre, _g, _p, frueh) in K.FAMILIEN.items():
            self.status["erkennung"]["schritt"] = apre.replace(" {n}", "").replace("{n}", "")
            fehlend = 0
            for fid in ids:
                eintr = {x.pfad: x for x in K.familien_eintraege(fam, fid)}
                treffer = False
                for pp in K.probe_pfade(fam, fid):
                    if self._probe(pp, eintr[pp], fehler):
                        gefunden[pp] = eintr[pp]
                        treffer = True
                        break
                if not treffer:
                    fehlend += 1
                    if frueh and fehlend >= 2:
                        break
                    continue
                fehlend = 0
                self.status["erkennung"]["gesamt"] += len(eintr)
                for p, x in eintr.items():
                    if p not in gefunden and self._probe(p, x, fehler):
                        gefunden[p] = x
        if g.get("signale", True):
            self.status["erkennung"]["schritt"] = "Signale"
            try:
                status, j = self._hole("/signals")
            except K40Fehler:
                status, j = 0, None
            refs = j.get("references") if (status == 200 and isinstance(j, dict)) else None
            if isinstance(refs, list):
                pfade = [r.get("id") for r in refs if isinstance(r, dict) and isinstance(r.get("id"), str)]
                pfade = [p for p in pfade if p.startswith("/signals/")]
                self.status["erkennung"]["gesamt"] += len(pfade)
                for p in pfade:
                    if self._stop.is_set():
                        return
                    e = K.signal_eintrag(p)
                    if self._probe(p, e, fehler):
                        gefunden[p] = e
        with self.lock:
            weg = [p for p in self.aktiv if p not in gefunden]
        for p in weg:
            self._entfernen(p)
        with self.lock:
            self.aktiv = gefunden
            self.meta_version += 1
        self._cache_host = g["host"]
        self._cache_speichern(g["host"])
        self.status["letzte_erkennung"] = time.time()
        self.status["ressourcen"] = len(gefunden)
        self.status["erkennung"] = None
        self._letzte_langsam = time.time()
        self._letzte_statisch = time.time()
        self.log(f"Erkennung fertig: {len(gefunden)} Ressourcen in {time.time() - t0:.0f} s "
                 f"({self.client.anfragen} Anfragen bisher)")

    def _zyklus(self, g):
        jetzt = time.time()
        langsam = jetzt - self._letzte_langsam >= float(g["langsam_s"])
        statisch = jetzt - self._letzte_statisch >= STATISCH_ALLE_S
        with self.lock:
            liste = list(self.aktiv.items())
        pfade = []
        for p, e in liste:
            if e.familie == "signal" and not g.get("signale", True):
                continue
            if e.stufe == K.S or (langsam and e.stufe == K.L) or (statisch and e.stufe == K.X):
                pfade.append((p, e))
        t0 = time.time()
        fehler = 0
        ok = 0
        for p, e in pfade:
            if self._stop.is_set() or self._reload.is_set():
                break
            try:
                status, j = self._hole(p)
            except K40Fehler:
                fehler += 1
                if fehler >= 3 and ok == 0:
                    raise
                continue
            if status == 200:
                ok += 1
                self.fehlzaehler.pop(p, None)
                self._uebernehmen(e, j)
            elif status in (400, 404):
                n = self.fehlzaehler.get(p, 0) + 1
                self.fehlzaehler[p] = n
                if n >= 3:
                    self._entfernen(p)
                    self.log(f"Ressource {p} nicht mehr vorhanden – entfernt")
        if pfade and ok == 0 and fehler:
            raise K40Fehler("Gateway antwortet nicht")
        if langsam:
            self._letzte_langsam = jetzt
        if statisch and ok:
            self._letzte_statisch = jetzt
        self.status["dauer_ms"] = int((time.time() - t0) * 1000)
        self.status["anfragen"] = self.client.anfragen
        self.status["tls_kompatibel"] = self.client.kompatibel
        self.status["letzte_abfrage"] = time.time()
        if self.status.get("_gemeldet"):
            self.log("Gateway wieder erreichbar")
            self.status["_gemeldet"] = None
        self._zustand("verbunden", True)
        self.status["ressourcen"] = len(self.aktiv)
        # Aufzeichnungen (Energie) stündlich
        if g.get("aufzeichnungen", True) and time.time() - self._letzte_aufz_versuch >= AUFZEICHNUNG_ALLE_S:
            self._letzte_aufz_versuch = time.time()
            try:
                n = self.energie.aktualisieren(self._hole)
                if n == 0 and self.energie.gateway_ok is False:
                    pass
            except K40Fehler as ex:
                self.log(f"Aufzeichnungen konnten nicht gelesen werden: {ex}")
        self.energie_daten = self.energie.auswertung()
        self._berechnen()
        if time.time() - self._letzter_verlauf >= VERLAUF_ALLE_S - 1:
            self._letzter_verlauf = time.time()
            k = self.kern
            self.verlauf.add(time.time(), {
                "aussen": _v(k, "aussen"), "vorlauf": _v(k, "vorlauf"), "ruecklauf": _v(k, "ruecklauf"),
                "ww": _v(k, "ww"), "verdichter_w": _v(k, "verdichter_w"), "heizstab_w": _heizstab_w(k),
                "th_w": self._calc("calc:th_leistung"), "modulation": _v(k, "modulation")})
        for fn in list(self.listeners):
            try:
                fn()
            except Exception as ex:  # noqa: BLE001
                self.log(f"Weitergabe fehlgeschlagen: {ex}")

    # ------------------------------------------------------------------ Kern- und berechnete Werte
    def _hs_ids(self):
        ids = sorted({e.index for e in self.aktiv.values() if e.familie == "hs"})
        return ids or ["hs1"]

    def _kern_bilden(self):
        hs = self._hs_ids()
        kern = {}
        with self.lock:
            for key, kand in KERN.items():
                pfade = []
                for k in kand:
                    pfade += [k.replace("{hs}", h) for h in hs] if "{hs}" in k else [k]
                # 1. Durchgang: erster Kandidat mit gültigem Wert, 2. Durchgang: erster mit Zustandstext
                for bedingung in (lambda w: w["v"] is not None, lambda w: w["t"] is not None):
                    for p in pfade:
                        w = self.werte.get(p)
                        if w is not None and bedingung(w):
                            m = self.meta.get(p, {})
                            kern[key] = {"v": w["v"], "t": w["t"], "u": m.get("u", ""), "id": p}
                            break
                    if key in kern:
                        break
        self.kern = kern

    def _calc(self, cid):
        w = self.werte.get(cid)
        return w["v"] if w else None

    def _berechnen(self):
        self._kern_bilden()
        k = self.kern
        r = {}
        vw = _v(k, "verdichter_w")
        hw = _heizstab_w(k)
        if vw is not None or hw is not None:
            r["calc:el_leistung"] = round((vw or 0) + (hw or 0))
        vl = _v(k, "tc3") if _v(k, "tc3") is not None else _v(k, "vorlauf")
        rl = _v(k, "tc0") if _v(k, "tc0") is not None else _v(k, "ruecklauf")
        if vl is not None and rl is not None:
            r["calc:spreizung"] = round(vl - rl, 1)
        fl = _v(k, "volumenstrom")
        if fl is not None and k.get("volumenstrom", {}).get("u") == "l/min":
            fl = fl * 60.0
        th = None
        if fl is not None and vl is not None and rl is not None:
            th = max(0.0, fl * 1.163 * (vl - rl)) if fl > 0 else 0.0
            r["calc:th_leistung"] = round(th)
        el = r.get("calc:el_leistung")
        if th is not None and el is not None and el >= 100 and th > 0:
            c = th / el
            if 0.5 <= c <= 10:
                r["calc:cop_aktuell"] = round(c, 2)
        r["calc:betrieb"] = betriebsart(k)
        s = self.energie_daten.get("summen", {})
        r["calc:waerme_heute"] = s.get("heute", {}).get("waerme")
        r["calc:strom_heute"] = s.get("heute", {}).get("strom")
        r["calc:cop_heute"] = s.get("heute", {}).get("cop")
        r["calc:cop_gestern"] = s.get("gestern", {}).get("cop")
        r["calc:cop_monat"] = s.get("monat", {}).get("cop")
        r["calc:cop_vormonat"] = s.get("vormonat", {}).get("cop")
        r["calc:jaz"] = s.get("jahr", {}).get("cop")
        jetzt = time.time()
        with self.lock:
            for cid, (lab, topic, u, d) in BERECHNET.items():
                v = r.get(cid)
                if v is None:
                    if cid in self.werte:
                        self.werte[cid] = {"v": None, "t": None, "ts": jetzt}
                    continue
                if cid not in self.meta:
                    self.meta[cid] = {"label": lab, "gruppe": "berechnet", "topic": topic, "u": u, "d": d,
                                      "pfad": "", "stufe": K.S, "familie": "calc", "index": "",
                                      "o": list(BERECHNET).index(cid)}
                    self.meta_version += 1
                self.werte[cid] = {"v": v, "t": None, "ts": jetzt}

    # ------------------------------------------------------------------ Ausgabe
    def snapshot(self):
        with self.lock:
            werte = {k: dict(v) for k, v in self.werte.items()}
            extra = {k: v for k, v in self.extra.items()}
            mv = self.meta_version
        st = {k: v for k, v in self.status.items() if not k.startswith("_")}
        if st.get("erkennung"):
            st["erkennung"] = dict(st["erkennung"])
        return {"werte": werte, "kern": self.kern, "status": st, "meta_version": mv, "extra": extra}

    def meta_liste(self):
        with self.lock:
            out = [dict(m, id=i) for i, m in self.meta.items()]
            mv = self.meta_version
        reihen = {g: n for n, g in enumerate(K.GRUPPEN_REIHENFOLGE)}
        out.sort(key=lambda m: (reihen.get(m["gruppe"], 99), m.get("familie") or "",
                                int("".join(c for c in (m.get("index") or "0") if c.isdigit()) or 0)
                                if m.get("familie") != "signal" else 0,
                                m.get("o", 0), m["label"]))
        return out, mv

    def mqtt_daten(self):
        with self.lock:
            return ([(i, dict(m)) for i, m in self.meta.items()], {k: dict(v) for k, v in self.werte.items()})


def _v(k, key):
    x = k.get(key)
    return x["v"] if x and isinstance(x.get("v"), (int, float)) and not isinstance(x.get("v"), bool) else None


def _heizstab_w(k):
    w = _v(k, "heizstab_w")
    if w is not None:
        return w
    kw = _v(k, "heizstab_kw")
    return None if kw is None else kw * 1000.0


def betriebsart(k):
    """Kurztext zum aktuellen Betrieb aus Kältekreis-Status und Wärmeanforderung."""
    st = (k.get("status") or {}).get("v")
    anf = str((k.get("anforderung") or {}).get("v") or "")
    hz = str((k.get("heizstab_status") or {}).get("v") or "")
    teile = []
    if st == "defrost" or st == "passive_defrost":
        teile.append("Abtauen")
    elif st == "heating":
        anfs = set(anf.split(","))
        dhw = any(a.startswith("dhw") for a in anfs)
        ch = any(a in ("ch", "ch_heat") for a in anfs)
        ventil = (k.get("ww_ventil") or {}).get("v")
        if ventil in (1, 1.0, "1", "on", "ON", True) or (dhw and not ch):
            teile.append("Warmwasser")
        elif dhw and ch:
            teile.append("Heizen / Warmwasser")
        else:
            teile.append("Heizen")
    elif st == "cooling":
        teile.append("Kühlen")
    elif st == "startup":
        teile.append("Anlauf")
    elif st == "alarm":
        teile.append("Störung")
    elif st == "idle" or st is None:
        if anf:
            teile.append("Anforderung: " + (k.get("anforderung") or {}).get("t", anf))
        else:
            teile.append("Bereit")
    else:
        teile.append(str((k.get("status") or {}).get("t") or st))
    if hz and hz not in ("off", "alarm"):
        teile.append("Heizstab")
    return " + ".join(teile)
