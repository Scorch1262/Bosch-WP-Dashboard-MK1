"""Katalog der Ressourcen der K 40 RF Local API mit deutschen Bezeichnungen und MQTT-Topics.

Die Pfade stammen aus der offiziellen OpenAPI-Beschreibung "K 40 RF Local API"
(v15.00.01, Bosch Thermotechnik GmbH, Apache-2.0). Welche davon eine Anlage
tatsächlich liefert, ermittelt das Programm beim Start (Erkennung).

Stufen:  schnell  = jede Abfrage (Standard 30 s)
         langsam  = seltener (Standard 120 s)
         statisch = nur bei der Erkennung (Gerätedaten)
"""

S, L, X = "schnell", "langsam", "statisch"

import re


def _snake(name):
    """camelCase -> snake_case für MQTT-Topics (z. B. silentMode -> silent_mode)."""
    return re.sub(r"(?<=[a-z0-9])([A-Z])", r"_\1", name).lower()


# --------------------------------------------------------------------------
# Übersetzungen der Zustandswerte
# --------------------------------------------------------------------------
AN_AUS = {"on": "an", "off": "aus"}
JA_NEIN = {"yes": "ja", "no": "nein"}
AKTIV = {"active": "aktiv", "inactive": "inaktiv"}

ENUMS = {
    "an_aus": AN_AUS,
    "ja_nein": JA_NEIN,
    "aktiv": AKTIV,
    "kaeltekreis": {"idle": "Bereit", "startup": "Anlauf", "heating": "Heizen", "cooling": "Kühlen",
                    "defrost": "Abtauen", "passive_defrost": "Passives Abtauen", "shutoff": "Abgeschaltet",
                    "alarm": "Störung", "test_mode": "Testbetrieb"},
    "anforderung": {"": "keine", "ch": "Heizen", "dhw": "Warmwasser", "frost": "Frostschutz",
                    "ch_heat": "Heizen", "ch_cool": "Kühlen", "dhw_exclusive": "Warmwasser",
                    "dhw_nonexclusive": "Warmwasser (parallel)", "pool": "Pool"},
    "heizstab": {"off": "aus", "heating": "Heizen", "dhw": "Warmwasser", "pool": "Pool",
                 "pool_heat": "Pool", "defrost": "Abtauen", "alarm": "Störung"},
    "zuheizer": {"off": "aus", "on_requested": "angefordert", "alarm": "Störung"},
    "hybrid": {"none": "keiner", "heatpump_only": "nur Wärmepumpe", "appliance_only": "nur Kessel",
               "both": "Wärmepumpe + Kessel", "additionalHeater_only": "nur Zuheizer",
               "heatpump_and_additionalHeater": "Wärmepumpe + Zuheizer"},
    "em": {"notConnected": "nicht verbunden", "inactive": "inaktiv", "activeCh": "aktiv (Heizen)",
           "activeDHW": "aktiv (Warmwasser)"},
    "systemtyp": {"unknown": "unbekannt", "heatpump_cascade": "Wärmepumpen-Kaskade",
                  "heatpump_single": "Wärmepumpe", "eHybrid": "eHybrid", "hybman": "Hybrid (Hybridmanager)",
                  "hybridBoiler": "Hybrid (Kessel)", "boiler": "Kessel"},
    "bus": {"No_Bus": "kein Bus", "EMS2_0": "EMS 2.0", "Detecting": "wird erkannt"},
    "sicherheit": {"initialization": "Initialisierung", "normal": "normal", "information": "Information",
                   "alarm": "Alarm", "critical": "kritisch", "service": "Service"},
    "wp_typ": {"air_water": "Luft/Wasser", "liquid_water": "Sole/Wasser", "exhaustAir_water": "Abluft/Wasser"},
    "hk_status": {"ch_enabled": "Heizen aktiv", "ch_disabled": "Heizen aus", "emergency_mode": "Notbetrieb",
                  "floor_drying": "Estrichtrocknung", "summer_idle": "Sommerbetrieb", "boost": "Boost",
                  "away": "Abwesend", "holiday": "Urlaub", "cooling_manual_on": "Kühlen manuell an",
                  "cooling_manual_off": "Kühlen manuell aus", "heating_manual_on": "Heizen manuell an",
                  "heating_manual_off": "Heizen manuell aus"},
    "suwi": {"forced": "Heizbetrieb", "off": "Sommer (aus)", "cooling": "Kühlen"},
    "ww_status": {"dhw_enabled": "aktiv", "dhw_disabled": "aus", "floor_drying": "Estrichtrocknung",
                  "td": "Thermische Desinfektion", "extra": "Extra-Warmwasser", "away": "Abwesend",
                  "holiday": "Urlaub", "manual_on_high": "manuell Komfort", "manual_on_low": "manuell reduziert",
                  "manual_on_eco": "manuell Eco", "manual_off": "manuell aus", "auto": "Automatik"},
    "ww_stufe": {"off": "aus", "low": "reduziert", "high": "Komfort", "eco": "Eco"},
    "tarif_status": {"disabled": "deaktiviert", "paused": "pausiert", "active": "aktiv"},
    "tarif_support": {"not_supported": "nicht unterstützt", "vta_gateway": "über Gateway",
                      "in_evaluation": "in Prüfung", "blocked": "gesperrt"},
    "betriebsart": {"auto": "Automatik", "manual": "manuell", "off": "aus", "party": "Party"},
    "daten": {"in_progress": "läuft", "completed": "abgeschlossen"},
    "batterie": {"NO_BAT": "keine Batterie", "BAT_NORMAL": "in Ordnung", "BAT_FOTA_FORBIDDEN": "zu schwach für Update",
                 "BAT_LOW": "schwach", "BAT_TOO_LOW": "leer"},
    "funk": {"OFFLINE": "offline", "ONLINE": "online"},
    "funk_signal": {"NO_CONNECTION": "keine Verbindung", "POOR": "schwach", "GOOD": "gut", "VERY_GOOD": "sehr gut"},
    "funk_gekoppelt": {"NOT_PAIRED": "nicht gekoppelt", "IN_PAIRING": "koppelt", "PAIRED": "gekoppelt",
                       "EXCLUDED": "entfernt"},
    "funk_fehler": {"INVALID_CONFIGURATION": "ungültige Konfiguration", "MAX_DEVICES_REACHED": "zu viele Geräte",
                    "NO_ERROR": "kein Fehler", "PAIRING_TIMEOUT": "Kopplung abgelaufen"},
    "lueftung": {"off": "aus", "min": "minimal", "red": "reduziert", "nom": "normal", "max": "maximal",
                 "dem": "bedarfsgeführt"},
    "update": {"idle": "ruhend", "start": "gestartet", "run": "läuft", "download": "Download",
               "in_progress": "läuft", "success": "erfolgreich", "failure": "fehlgeschlagen", "done": "fertig",
               "inprogress": "läuft", "completed": "abgeschlossen", "interrupted": "abgebrochen"},
}


class Eintrag:
    __slots__ = ("pfad", "label", "gruppe", "topic", "stufe", "dez", "enum", "familie", "index", "ord")

    def __init__(self, pfad, label, gruppe, topic, stufe=S, dez=1, enum=None, familie="", index="", ord=0):
        self.pfad, self.label, self.gruppe, self.topic = pfad, label, gruppe, topic
        self.stufe, self.dez, self.enum = stufe, dez, enum
        self.familie, self.index = familie, index
        self.ord = ord  # Reihenfolge für die Anzeige


# --------------------------------------------------------------------------
# Feste Pfade (ohne Platzhalter)
#   (pfad, bezeichnung, gruppe, topic, stufe, nachkommastellen, enum)
# --------------------------------------------------------------------------
_GLOBAL = [
    # Gateway / Anlage
    ("/gateway/brand", "Gateway: Marke", "anlage", "gateway/marke", X, 0, None),
    ("/gateway/versionFirmware", "Gateway: Firmware", "anlage", "gateway/firmware", X, 0, None),
    ("/gateway/versionHardware", "Gateway: Hardware", "anlage", "gateway/hardware", X, 0, None),
    ("/gateway/eth/ip/ipv4", "Gateway: IP-Adresse LAN", "anlage", "gateway/ip_lan", X, 0, None),
    ("/gateway/eth/mac", "Gateway: MAC LAN", "anlage", "gateway/mac_lan", X, 0, None),
    ("/gateway/wifi/ip/ipv4", "Gateway: IP-Adresse WLAN", "anlage", "gateway/ip_wlan", X, 0, None),
    ("/gateway/wifi/mac", "Gateway: MAC WLAN", "anlage", "gateway/mac_wlan", X, 0, None),
    ("/gateway/wifi/ssid", "Gateway: WLAN-Name", "anlage", "gateway/wlan", L, 0, None),
    ("/gateway/tzInfo/timeZone", "Gateway: Zeitzone", "anlage", "gateway/zeitzone", X, 0, None),
    ("/gateway/dataProcessing/status", "Gateway: Datenverarbeitung", "anlage", "gateway/datenverarbeitung", L, 0, "daten"),
    ("/gateway/update/status", "Gateway: Update-Status", "anlage", "gateway/update", L, 0, "update"),
    ("/system/update/status", "Anlage: Update-Status", "anlage", "anlage/update", L, 0, "update"),
    ("/system/basicInfo", "Anlage: Module", "anlage", "anlage/module", X, 0, None),
    ("/system/type", "Anlage: Systemtyp", "anlage", "anlage/systemtyp", X, 0, "systemtyp"),
    ("/system/bus", "Anlage: Systembus", "anlage", "anlage/bus", X, 0, "bus"),

    # Wärmepumpe allgemein
    ("/system/sensors/temperatures/outdoor_t1", "Außentemperatur (T1)", "wp", "temperatur/aussen", S, 1, None),
    ("/heatSources/actualSupplyTemperature", "Vorlauftemperatur (T0)", "wp", "temperatur/vorlauf", S, 1, None),
    ("/heatSources/currentSupplySetpoint", "Vorlauf-Solltemperatur", "wp", "temperatur/vorlauf_soll", S, 1, None),
    ("/heatSources/returnTemperature", "Rücklauftemperatur", "wp", "temperatur/ruecklauf", S, 1, None),
    ("/heatSources/additionalHeater/flowTemp", "Vorlauf Zuheizer (TC1)", "wp", "temperatur/vorlauf_zuheizer", S, 1, None),
    ("/heatSources/actualModulation", "Modulation", "wp", "waermepumpe/modulation_pct", S, 0, None),
    ("/heatSources/actualHeatDemand", "Wärmeanforderung", "wp", "waermepumpe/anforderung", S, 0, "anforderung"),
    ("/heatSources/compressor/powerElecActual", "Verdichter el. Leistung", "wp", "verdichter/leistung_w", S, 0, None),
    ("/heatSources/eHeater/powerElecActual", "Heizstab el. Leistung", "wp", "heizstab/leistung_w", S, 0, None),
    ("/heatSources/eHeater/powerElecActualLowResolution", "Heizstab Leistung (grob)", "wp", "heizstab/leistung_kw", S, 1, None),
    ("/heatSources/Source/eHeater/status", "Heizstab Status", "wp", "heizstab/status", S, 0, "heizstab"),
    ("/heatSources/additionalHeater/primary/status", "Zuheizer Primärkreis", "wp", "zuheizer/status", S, 0, "zuheizer"),
    ("/heatSources/hybrid/activeHeatSource", "Aktiver Wärmeerzeuger", "wp", "waermepumpe/aktiver_erzeuger", S, 0, "hybrid"),
    ("/heatSources/flameStatus", "Brenner in Betrieb", "wp", "waermepumpe/brenner", S, 0, "an_aus"),
    ("/heatSources/systemPressure", "Systemdruck", "wp", "anlage/druck_bar", S, 2, None),
    ("/heatSources/fallbackOperation/status", "Notbetrieb", "wp", "waermepumpe/notbetrieb", L, 0, None),
    ("/heatSources/numberOfStarts", "Starts seit Installation", "wp", "waermepumpe/starts", L, 0, None),
    ("/heatSources/workingTime/totalSystem", "Betriebszeit gesamt", "wp", "waermepumpe/betriebszeit_h", L, 0, None),
    ("/heatSources/numberOfRefrigerantCircuitsOnline", "Kältekreise verbunden", "kaelte", "waermepumpe/kaeltekreise", L, 0, None),
    ("/heatSources/sensors/evaporatorTemp_tl2", "Lufteintritt Verdampfer (TL2)", "kaelte", "temperatur/luft_tl2", S, 1, None),
    ("/heatSources/sensors/evaporatorTemp_tl1", "Luft Zusatzfühler (TL1)", "kaelte", "temperatur/luft_tl1", S, 1, None),

    # Warmwasserspeicher
    ("/heatSources/dhw/cylinderTemperature", "Speicher Mitte/unten (TW1)", "ww", "speicher/temperatur", S, 1, None),
    ("/heatSources/dhw/cylinderUpperTemp", "Speicher oben", "ww", "speicher/temperatur_oben", S, 1, None),
    ("/heatSources/smartFunction/active", "Warmwasser Smart-Funktion", "ww", "speicher/smart_funktion", L, 0, "an_aus"),

    # Energie (Zähler)
    ("/heatSources/emon/totalConsumption", "Energie gesamt", "energie", "energie/gesamt", L, 1, None),
    ("/heatSources/emon/chConsumption", "Energie Heizen", "energie", "energie/heizen", L, 1, None),
    ("/heatSources/emon/dhwConsumption", "Energie Warmwasser", "energie", "energie/warmwasser", L, 1, None),
    ("/heatSources/emon/coolingConsumption", "Energie Kühlen", "energie", "energie/kuehlen", L, 1, None),
    ("/heatSources/emon/poolConsumption", "Energie Pool", "energie", "energie/pool", L, 1, None),

    # Pool
    ("/pool/currentTemp", "Pooltemperatur", "pool", "pool/temperatur", S, 1, None),

    # Meldungen
    ("/notifications", "Meldungen", "meldungen", "meldungen", S, 0, None),

    # System: Eingänge, EVU, PV, Smart Grid
    ("/heatSources/pvContactState", "PV-Kontakt", "system", "system/pv_kontakt", S, 0, "an_aus"),
    ("/heatSources/emStatus", "Energiemanager", "system", "system/energiemanager", L, 0, "em"),
    ("/heatSources/externalInputs/status/coolingBlock", "Kühlsperre (ext. Eingang)", "system", "system/kuehlsperre", L, 0, "ja_nein"),
    ("/system/powerGuard/active", "Power Guard", "system", "system/power_guard", L, 0, "an_aus"),
    ("/system/powerLimitation/active", "Leistungsbegrenzung", "system", "system/leistungsbegrenzung", L, 0, "an_aus"),

    # Variabler Stromtarif
    ("/system/variableTariff/supportStatus", "Tarif: Unterstützung", "tarif", "tarif/unterstuetzung", L, 0, "tarif_support"),
    ("/system/variableTariff/tariffId", "Tarif: Kennung", "tarif", "tarif/kennung", L, 0, None),
    ("/system/variableTariff/currentPriceCatagorization", "Tarif: Preisstufe", "tarif", "tarif/preisstufe", L, 0, None),
    ("/system/variableTariff/ch/status", "Tarif Heizen: Status", "tarif", "tarif/heizen/status", L, 0, "tarif_status"),
    ("/system/variableTariff/ch/optimization", "Tarif Heizen: Optimierung", "tarif", "tarif/heizen/optimierung", L, 0, "an_aus"),
    ("/system/variableTariff/ch/currentSetpoint", "Tarif Heizen: aktueller Sollwert", "tarif", "tarif/heizen/sollwert", L, 1, None),
    ("/system/variableTariff/ch/midPriceSetpoint", "Tarif Heizen: Sollwert mittlerer Preis", "tarif", "tarif/heizen/soll_mittel", L, 1, None),
    ("/system/variableTariff/ch/highPriceDelta", "Tarif Heizen: Absenkung hoher Preis", "tarif", "tarif/heizen/delta_hoch", L, 1, None),
    ("/system/variableTariff/ch/lowPriceDelta", "Tarif Heizen: Anhebung niedriger Preis", "tarif", "tarif/heizen/delta_niedrig", L, 1, None),
    ("/system/variableTariff/dhw/status", "Tarif Warmwasser: Status", "tarif", "tarif/warmwasser/status", L, 0, "tarif_status"),
    ("/system/variableTariff/dhw/optimization", "Tarif Warmwasser: Optimierung", "tarif", "tarif/warmwasser/optimierung", L, 0, "an_aus"),
    ("/system/variableTariff/dhw/currentOpmode", "Tarif Warmwasser: Stufe", "tarif", "tarif/warmwasser/stufe", L, 0, "ww_stufe"),
    ("/system/variableTariff/dhw/highPriceEnable", "Tarif Warmwasser: bei hohem Preis", "tarif", "tarif/warmwasser/hoher_preis", L, 0, "ja_nein"),
    ("/system/variableTariff/dhw/lowPriceEnable", "Tarif Warmwasser: bei niedrigem Preis", "tarif", "tarif/warmwasser/niedriger_preis", L, 0, "ja_nein"),
]

for _i in (1, 2, 3, 4):
    _GLOBAL.append((f"/heatSources/externalInputs/input{_i}/state", f"Externer Eingang {_i}", "system",
                    f"system/eingang{_i}", L, 0, "an_aus"))

# Einschränkungen (welche Ursache betrifft welchen Bereich)
for _k, _lab in (("ch", "Heizen"), ("dhw", "Warmwasser"), ("cooling", "Kühlen"), ("pool", "Pool"),
                 ("refrigerantCircuit", "Kältekreis"), ("additionalHeaterCh", "Zuheizer Heizen"),
                 ("additionalHeaterDhwTank", "Zuheizer Warmwasser"),
                 ("additionalHeaterPrimaryCircuit", "Zuheizer Primärkreis")):
    _GLOBAL.append((f"/system/powerConstraints/affectedDomain/{_k}", f"Einschränkung {_lab}", "system",
                    f"einschraenkung/{_snake(_k)}", L, 0, None))

_BEGRENZUNGEN = [
    ("dhwReduceTempOnAlarm", "WW-Temperatur bei Alarm reduziert"),
    ("externalInputs/additionalHeaterBlock", "Zuheizer extern gesperrt"),
    ("externalInputs/appliancePowerBlock", "Gerät extern gesperrt (EVU)"),
    ("externalInputs/appliancePowerLimit", "Leistung extern begrenzt"),
    ("externalInputs/coolingBlock", "Kühlen extern gesperrt"),
    ("externalInputs/dhwBlock", "Warmwasser extern gesperrt"),
    ("externalInputs/heatingBlock", "Heizen extern gesperrt"),
    ("externalInputs/pv", "PV-Eingang"),
    ("highSourceTempStopCooling", "Kühlstopp: Quelle zu warm"),
    ("highSourceTempStopHeating", "Heizstopp: Quelle zu warm"),
    ("lowSourceTempStopCooling", "Kühlstopp: Quelle zu kalt"),
    ("lowSourceTempStopHeating", "Heizstopp: Quelle zu kalt"),
    ("maintenanceMode", "Wartungsmodus"),
    ("powerElecDesired", "Gewünschte el. Leistung"),
    ("powerElecLimitation", "El. Leistungsbegrenzung"),
    ("powerGuard", "Power Guard"),
    ("silentMode", "Flüsterbetrieb"),
    ("userAdditionalHeaterBlock", "Zuheizer vom Benutzer gesperrt"),
]
for _k, _lab in _BEGRENZUNGEN:
    _t = _snake(_k.replace("externalInputs/", "extern_"))
    _GLOBAL.append((f"/system/powerConstraints/{_k}/status", f"Begrenzung: {_lab}", "system",
                    f"begrenzung/{_t}", L, 0, "aktiv"))

GLOBAL = [Eintrag(*g, ord=i) for i, g in enumerate(_GLOBAL)]

# --------------------------------------------------------------------------
# Pfade mit Platzhalter (Familien)
# --------------------------------------------------------------------------
FAMILIEN = {
    # name: (pfad-präfix, ids, topic-präfix, anzeige-präfix, gruppe, probe-pfade, früh abbrechen)
    "hs": ("/heatSources/{id}/", [f"hs{i}" for i in range(1, 7)], "erzeuger{n}/", "Wärmeerzeuger {n}", "kaelte",
           ["heatPumpType", "refrigerant/status", "returnFlowTemp", "numberOfStarts"], False),
    "hc": ("/heatingCircuits/{id}/", [f"hc{i}" for i in range(1, 5)], "heizkreis{n}/", "Heizkreis {n}", "hk",
           ["overallStatus", "pumpStatus", "currentRoomSetpoint"], False),
    "dhw": ("/dhwCircuits/{id}/", ["dhw1", "dhw2"], "warmwasser{n}/", "Warmwasser {n}", "ww",
            ["actualTemp", "overallStatus", "currentSetpoint"], False),
    "sc": ("/solarCircuits/{id}/", ["sc1"], "solar/", "Solar", "solar", ["collectorTemperature"], False),
    "vent": ("/ventilation/{id}/", ["zone1"], "lueftung/", "Lüftung", "lueftung",
             ["sensors/outdoorTemp", "applianceRunTime", "exhaustFanLevel"], False),
    "zone": ("/zones/{id}/", [f"zone{i}" for i in range(1, 17)], "zone{n}/", "Zone {n}", "raum",
             ["currentRoomSetpoint", "name"], True),
    "dev": ("/devices/{id}/", [f"device{i}" for i in range(1, 33)], "funk{n}/", "Funkgerät {n}", "raum",
            ["type", "name"], True),
}

# (suffix, bezeichnung, topic-suffix, stufe, nachkommastellen, enum, gruppe-abweichend)
VORLAGEN = {
    "hs": [
        ("heatPumpType", "Wärmepumpentyp", "typ", X, 0, "wp_typ", None),
        ("refrigerant/status", "Betriebszustand", "status", S, 0, "kaeltekreis", None),
        ("refrigerant/compressorElecPowerActual", "Verdichter el. Leistung", "verdichter/leistung_w", S, 0, None, None),
        ("refrigerant/compressorActualSpeed", "Verdichterdrehzahl", "verdichter/drehzahl_pct", S, 0, None, None),
        ("refrigerant/compressorTemp", "Verdichter (TR1)", "temperatur/verdichter_tr1", S, 1, None, None),
        ("refrigerant/liquidPipeHeatingTemp", "Flüssigkeitsleitung Heizen (TR3)", "temperatur/fluessig_tr3", S, 1, None, None),
        ("refrigerant/liquidPipeCoolingTemp", "Flüssigkeitsleitung Kühlen (TR4)", "temperatur/fluessig_tr4", S, 1, None, None),
        ("refrigerant/suctionGasTemp", "Sauggas (TR5)", "temperatur/sauggas_tr5", S, 1, None, None),
        ("refrigerant/hotGasTemp", "Heißgas (TR6)", "temperatur/heissgas_tr6", S, 1, None, None),
        ("refrigerant/highPressureTemp", "Hochdruck-Temperatur (PH1)", "temperatur/hochdruck_ph1", S, 1, None, None),
        ("refrigerant/lowPressureTemp", "Niederdruck-Temperatur (PL1)", "temperatur/niederdruck_pl1", S, 1, None, None),
        ("refrigerant/heatCarrierPumpSpeed", "Heizungspumpe Drehzahl", "pumpe_pct", S, 0, None, None),
        ("oduFanSpeed", "Ventilator Außeneinheit", "ventilator_pct", S, 0, None, None),
        ("pumpVolumeFlow", "Volumenstrom (PC0)", "volumenstrom_lh", S, 0, None, None),
        ("supplyFlowCondenserTemp", "Vorlauf Kondensator (TC3)", "temperatur/vorlauf_tc3", S, 1, None, None),
        ("returnFlowTemp", "Rücklauf (TC0)", "temperatur/ruecklauf_tc0", S, 1, None, None),
        ("safetyBoard/status", "Sicherheitsplatine", "sicherheitsplatine", L, 0, "sicherheit", None),
        ("numberOfStarts", "Starts", "starts", L, 0, None, None),
        ("workingTime", "Laufzeit", "laufzeit", L, 1, None, None),
        ("emon/totalConsumption", "Energie gesamt", "energie/gesamt", L, 1, None, "energie"),
        ("emon/chConsumption", "Energie Heizen", "energie/heizen", L, 1, None, "energie"),
        ("emon/dhwConsumption", "Energie Warmwasser", "energie/warmwasser", L, 1, None, "energie"),
        ("brineCircuit/collectorInflowTemp", "Sole Eintritt", "sole/eintritt", S, 1, None, None),
        ("brineCircuit/collectorOutflowTemp", "Sole Austritt", "sole/austritt", S, 1, None, None),
        ("brineCircuit/pressure", "Sole Druck", "sole/druck_bar", S, 2, None, None),
        ("brineCircuit/pumpSpeed", "Solepumpe Drehzahl", "sole/pumpe_pct", S, 0, None, None),
        ("brineCircuit/volumeFlow", "Sole Volumenstrom", "sole/volumenstrom_lh", S, 0, None, None),
    ],
    "hc": [
        ("overallStatus", "Status", "status", S, 0, "hk_status", None),
        ("currentSuWiMode", "Sommer/Winter", "sommer_winter", L, 0, "suwi", None),
        ("roomtemperature", "Raumtemperatur", "raumtemperatur", S, 1, None, None),
        ("currentRoomSetpoint", "Raum-Solltemperatur", "raum_soll", S, 1, None, None),
        ("actualHumidity", "Luftfeuchte", "luftfeuchte_pct", S, 0, None, None),
        ("pumpStatus", "Heizkreispumpe", "pumpe", S, 0, "an_aus", None),
        ("mixerPosition", "Mischer", "mischer_pct", S, 0, None, None),
        ("maxFlowTemp", "max. Vorlauftemperatur", "vorlauf_max", L, 0, None, None),
        ("boostRemainingTime", "Boost Restzeit", "boost_restzeit_min", L, 0, None, None),
        ("openWindowDetection/status", "Fenster-offen-Erkennung", "fenster_offen", L, 0, None, None),
    ],
    "dhw": [
        ("actualTemp", "Ist-Temperatur", "temperatur", S, 1, None, None),
        ("currentSetpoint", "Solltemperatur", "soll", S, 1, None, None),
        ("currentTemperatureLevel", "Temperaturstufe", "stufe", S, 0, "ww_stufe", None),
        ("overallStatus", "Status", "status", S, 0, "ww_status", None),
        ("tdrunningStatus", "Thermische Desinfektion", "desinfektion", L, 0, "an_aus", None),
        ("chargeRemainingTime", "Extra-Warmwasser Restzeit", "extra_restzeit_min", L, 0, None, None),
        ("outTemp", "Auslauftemperatur", "auslauf", S, 1, None, None),
        ("volumeFlow", "Zapfmenge", "zapfmenge_lmin", S, 1, None, None),
        ("currentFriwaSupplyTemperature", "Frischwasserstation Vorlauf", "friwa_vorlauf", S, 1, None, None),
        ("friwaPrimaryPumpModulation", "Frischwasserstation Pumpe", "friwa_pumpe_pct", S, 0, None, None),
    ],
    "sc": [
        ("collectorTemperature", "Kollektortemperatur", "kollektor", S, 1, None, None),
        ("dhwTankBottomTemperature", "Speicher unten", "speicher_unten", S, 1, None, None),
        ("pumpModulation", "Solarpumpe", "pumpe_pct", S, 0, None, None),
        ("solarYield", "Ertrag letzte Stunde", "ertrag_stunde_wh", L, 0, None, None),
    ],
    "vent": [
        ("exhaustFanLevel", "Lüfterstufe", "stufe", S, 0, "lueftung", None),
        ("exhaustFanPower", "Abluftventilator", "abluft_pct", S, 0, None, None),
        ("exhaustFanSpeed", "Abluftventilator Drehzahl", "abluft_drehzahl", S, 0, None, None),
        ("supplyFanPower", "Zuluftventilator", "zuluft_pct", S, 0, None, None),
        ("sensors/supplyFanRotation", "Zuluftventilator Drehzahl", "zuluft_drehzahl", S, 0, None, None),
        ("sensors/outdoorTemp", "Außenluft", "temperatur/aussenluft", S, 1, None, None),
        ("sensors/supplyTemp", "Zuluft", "temperatur/zuluft", S, 1, None, None),
        ("sensors/extractTemp", "Abluft", "temperatur/abluft", S, 1, None, None),
        ("sensors/exhaustTemp", "Fortluft", "temperatur/fortluft", S, 1, None, None),
        ("sensors/internalHumidity", "Feuchte innen", "feuchte_innen_pct", S, 0, None, None),
        ("sensors/externalHumidity", "Feuchte außen", "feuchte_aussen_pct", S, 0, None, None),
        ("sensors/internalAirQuality", "Luftqualität innen", "luftqualitaet_innen", S, 0, None, None),
        ("sensors/externalAirQuality", "Luftqualität außen", "luftqualitaet_aussen", S, 0, None, None),
        ("maxIndoorAirQuality", "Luftqualität max.", "luftqualitaet_max", S, 0, None, None),
        ("maxRelativeHumidity", "Feuchte max.", "feuchte_max_pct", S, 0, None, None),
        ("summerBypass/flapPower", "Sommer-Bypass", "bypass_pct", S, 0, None, None),
        ("elAuxHeaterPower", "Elektro-Vorheizer", "vorheizer_pct", S, 0, None, None),
        ("electricalAuxHeaterPower", "Elektro-Nachheizer", "nachheizer_pct", S, 0, None, None),
        ("filter/remainingTime", "Filter Restzeit", "filter_restzeit_min", L, 0, None, None),
        ("applianceRunTime", "Laufzeit", "laufzeit_min", L, 0, None, None),
    ],
    "zone": [
        ("name", "Name", "name", X, 0, None, None),
        ("averageCurrentTemperature", "Raumtemperatur", "raumtemperatur", S, 1, None, None),
        ("averageActualHumidity", "Luftfeuchte", "luftfeuchte_pct", S, 0, None, None),
        ("currentRoomSetpoint", "Raum-Solltemperatur", "raum_soll", S, 1, None, None),
        ("heating/operationMode", "Betriebsart Heizen", "heizen/betriebsart", L, 0, "betriebsart", None),
        ("heating/manualRoomSetpoint", "Heizen manuell Soll", "heizen/soll_manuell", L, 1, None, None),
        ("heating/temporaryRoomSetpoint", "Heizen vorübergehend Soll", "heizen/soll_temporaer", L, 1, None, None),
        ("cooling/operationMode", "Betriebsart Kühlen", "kuehlen/betriebsart", L, 0, "betriebsart", None),
        ("cooling/manualRoomSetpoint", "Kühlen manuell Soll", "kuehlen/soll_manuell", L, 1, None, None),
        ("cooling/temporaryRoomSetpoint", "Kühlen vorübergehend Soll", "kuehlen/soll_temporaer", L, 1, None, None),
        ("childLock", "Kindersicherung", "kindersicherung", L, 0, "aktiv", None),
    ],
    "dev": [
        ("name", "Name", "name", X, 0, None, None),
        ("type", "Gerätetyp", "typ", X, 0, None, None),
        ("roomtemperature", "Raumtemperatur", "raumtemperatur", S, 1, None, None),
        ("actualHumidity", "Luftfeuchte", "luftfeuchte_pct", S, 0, None, None),
        ("currentRoomSetpoint", "Raum-Solltemperatur", "raum_soll", S, 1, None, None),
        ("operationMode", "Betriebsart", "betriebsart", L, 0, "betriebsart", None),
        ("actuatorModulation", "Stellantrieb Modulation", "stellantrieb_pct", S, 0, None, None),
        ("actuatorPower", "Stellantrieb Leistung", "stellantrieb_leistung_pct", S, 0, None, None),
        ("battery", "Batterie", "batterie", L, 0, "batterie", None),
        ("signal", "Funksignal", "signal_db", L, 0, None, None),
        ("signalIcon", "Funkqualität", "signal", L, 0, "funk_signal", None),
        ("rfConnectionStatus", "Funkverbindung", "verbindung", L, 0, "funk", None),
        ("rfPairedStatus", "Kopplung", "kopplung", L, 0, "funk_gekoppelt", None),
        ("rfErrorCause", "Funkfehler", "funkfehler", L, 0, "funk_fehler", None),
        ("rfTimeofConnectionLost", "Verbindung zuletzt verloren", "verbindung_verloren", L, 0, None, None),
        ("assignedHC", "Heizkreis", "heizkreis", X, 0, None, None),
        ("zoneId", "Zone", "zone", X, 0, None, None),
        ("versionFirmware", "Firmware", "firmware", X, 0, None, None),
        ("errors", "Fehler", "fehler", L, 0, None, None),
    ],
}


def familien_eintraege(familie, fid):
    """Alle Katalogeinträge einer Familie für eine ID (z. B. 'hc', 'hc1')."""
    praefix, _ids, tpre, apre, gruppe, _probe, _frueh = FAMILIEN[familie]
    n = "".join(ch for ch in fid if ch.isdigit()) or "1"
    pfad0 = praefix.format(id=fid)
    out = []
    for i, (suf, lab, tsuf, stufe, dez, enum, gr) in enumerate(VORLAGEN[familie]):
        out.append(Eintrag(pfad0 + suf, apre.format(n=n) + " · " + lab, gr or gruppe,
                           tpre.format(n=n) + tsuf, stufe, dez, enum, familie, fid, ord=1000 + i))
    return out


def probe_pfade(familie, fid):
    praefix, _ids, _t, _a, _g, probe, _f = FAMILIEN[familie]
    return [praefix.format(id=fid) + p for p in probe]


# --------------------------------------------------------------------------
# Signale (/signals/<ID>): die IDs liefert das Gateway selbst. Bekannte IDs
# bekommen einen deutschen Namen, alle übrigen erscheinen mit ihrer ID.
# --------------------------------------------------------------------------
SIGNAL_NAMEN = {
    "SRC.OutdoorTemp": "Außentemperatur",
    "SC.DampOutdTemp": "Gedämpfte Außentemperatur",
    "SRC.IntFlowTemp": "Vorlauftemperatur (TC1)",
    "SRC.CUHP.HP1.ReturnTemp": "Rücklauftemperatur (TC0)",
    "SRC.CUHP.HP1.DripPanTemp": "Kondensatwanne (TA4)",
    "SRC.CUHP.HP1.DripPanHeater": "Kondensatwannenheizung",
    "SRC.CUHP.HP1.CompressorPower": "Verdichterleistung",
    "SRC.CUHP.HP1.CompressorSpeedActual": "Verdichterdrehzahl",
    "SRC.CUHP.HP1.CompressorSpeedMax": "Verdichterdrehzahl max.",
    "SRC.CUHP.HP1.CompressorStatus": "Verdichter Status",
    "SRC.CUHP.HP1.CompressorStartTemp": "Verdichter Starttemperatur",
    "SRC.CUHP.HP1.CompressorExtBlocked": "Verdichter extern gesperrt",
    "SRC.CUHP.HP1.CrankcaseHeater": "Kurbelwannenheizung",
    "SRC.CUHP.HP1.InverterOverheated": "Inverter überhitzt",
    "SRC.CUHP.HP1.ElectricalHeaterStep1": "Heizstab Stufe 1",
    "SRC.CUHP.HP1.ElectricalHeaterStep2": "Heizstab Stufe 2",
    "SRC.CUHP.HP1.ElectricalHeaterStep3": "Heizstab Stufe 3",
    "SRC.CUHP.HP1.ElectricalHeaterStep4": "Heizstab Stufe 4",
    "SRC.CUHP.HP1.DHWHeater": "Warmwasser-Heizstab",
    "SRC.CUHP.HP1.DHWValve": "Umschaltventil Warmwasser",
    "SRC.CUHP.HP1.FourwayValve": "4-Wege-Ventil",
    "SRC.CUHP.HP1.ExpansionValveActual": "Expansionsventil",
    "SRC.CUHP.HP1.ReceiverValveActual": "Sammlerventil",
    "SRC.CUHP.HP1.CHPumpRelay": "Heizungspumpe Relais",
    "SRC.CUHP.HP1.CHPumpSpeed": "Heizungspumpe Drehzahl",
    "SRC.CUHP.HP1.HeatUpSequence": "Aufheizsequenz",
    "SRC.CUHP.HP1.HeatingCable": "Heizkabel",
    "SRC.CUHP.HP1.Timer.CompressorRestart": "Wartezeit Verdichter-Neustart",
    "SRC.CUHP.HP1.Timer.TDWarmKeeping": "Warmhaltezeit Desinfektion",
    "SRC.CUHP.HP1.LowOutdoorTempStopHeating": "Heizstopp: Außentemperatur zu niedrig",
    "SRC.CUHP.HP1.HighOutdoorTempStopHeating": "Heizstopp: Außentemperatur zu hoch",
    "SRC.CUHP.HP1.LowOutdoorTempStopCooling": "Kühlstopp: Außentemperatur zu niedrig",
    "SRC.CUHP.HP1.HighOutdoorTempStopCooling": "Kühlstopp: Außentemperatur zu hoch",
    "SRC.CUHP.HP1.HighestPermittedAirTemp": "Höchste zulässige Lufttemperatur",
    "SRC.CUHP.HP1.LowestPermittedAirTemp": "Niedrigste zulässige Lufttemperatur",
    "SRC.CUHP.HP1.HighestPermittedTemp": "Höchste zulässige Temperatur",
    "SRC.CUHP.HP1.LowestPermittedFlowTemp": "Niedrigste zulässige Vorlauftemperatur",
    "SRC.CUHP.HP1.MinCoolingTempSetpoint": "Kühlen: min. Solltemperatur",
    "SRC.CUHP.HP1.Stats.CompressorCH": "Verdichter Heizen (Statistik)",
    "SRC.CUHP.HP1.Stats.CompressorDHW": "Verdichter Warmwasser (Statistik)",
    "SRC.CUHP.HP1.Stats.CompressorCooling": "Verdichter Kühlen (Statistik)",
    "SRC.CUHP.HP1.Stats.CompStartsCooling": "Verdichterstarts Kühlen (Statistik)",
    "SRC.CUHP.Stats.ControlUnit": "Regeleinheit (Statistik)",
    "SRC.CUHP.HP1.G3Relay": "Relais G3",
    "SRC.CUHP.HP1.Additional.AlarmInput": "Zuheizer Alarmeingang",
    "SRC.CUHP.HP1.BrineTempHeatingLow": "Soletemperatur Heizen niedrig",
    "SRC.CUHP.HP1.CollectorCircuitPressureSwitch": "Kollektorkreis Druckschalter",
    "SRC.CUHP.CH.HeatingSystemVolumeFlowLow": "Volumenstrom Heizung zu niedrig",
    "SRC.CUHP.CH.ExternBlocked": "Heizen extern gesperrt",
    "SRC.CUHP.DHW.ExternBlocked": "Warmwasser extern gesperrt",
    "SRC.CUHP.Additional.ExternBlocked": "Zuheizer extern gesperrt",
    "SRC.CUHP.CH.GSOState": "Heizen Betriebszustand",
    "SRC.CUHP.CH.HC1PumpRelay": "Heizkreis 1 Pumpe Relais",
    "SRC.CUHP.Cooling.Active": "Kühlen aktiv",
    "SRC.CUHP.Dehum.Active": "Entfeuchtung aktiv",
    "SRC.CUHP.Dehum.Request": "Entfeuchtung angefordert",
    "SRC.CUHP.SilentModeActive": "Flüsterbetrieb aktiv",
    "SRC.CUHP.SmartGridMode": "Smart-Grid-Modus",
    "SRC.CUHP.StartUpCheck": "Anlaufprüfung",
    "SRC.CUHP.HMI.EVUActive": "EVU-Sperre aktiv",
    "SRC.CUHP.HMI.CompressorActive": "Verdichter aktiv",
    "SRC.CUHP.HMI.AddElectricActive": "Elektro-Zuheizer aktiv",
    "SRC.CUHP.HMI.BuzzerActive": "Summer aktiv",
    "SRC.CUHP.EM.UsedUpperFlowTempSetp": "Energiemanager: obere Vorlauf-Solltemp.",
    "SRC.CUHP.EM.UsedLowerFlowTempSetp": "Energiemanager: untere Vorlauf-Solltemp.",
    "SRC.CUHP.PC0ConnectedToLIN": "Pumpe PC0 am LIN-Bus",
    "SRC.CUHP.PC1ConnectedToLIN": "Pumpe PC1 am LIN-Bus",
    "SRC.CUHP.PC2ConnectedToLIN": "Pumpe PC2 am LIN-Bus",
    "SRC.CUHP.GroundWater.PumpRelay": "Grundwasserpumpe Relais",
    "SRC.SystemPumpVolumeFlow": "Volumenstrom Primärkreis (PC0)",
    "SRC.CHPumpModulation": "Heizungspumpe Modulation",
    "SRC.AirPurgeModeActive": "Entlüftungsprogramm aktiv",
    "SRC.RelativeTime": "Relativzeit Wärmeerzeuger",
    "SRC.IntDHW.CylTemp": "Warmwasserspeicher",
    "SRC.IntDHW.HeatUpActive": "Warmwasser-Aufheizung aktiv",
    "SRC.IntDHW.ExtraActive": "Extra-Warmwasser aktiv",
    "SRC.IntDHW.DHURunning": "Warmwasserladung läuft",
    "SRC.IntDHW.CircPumpStatus": "Zirkulationspumpe",
    "SRC.HC1.FlowCtrl.PumpVolumeFlow": "Heizkreis 1 Volumenstrom (PC1)",
    "SRC.HC1.FlowCtrl.ReqFlowTemp": "Heizkreis 1 angeforderte Vorlauftemp.",
    "SRC.HC1.FlowCtrl.PumpRequest": "Heizkreis 1 Pumpenanforderung",
    "SC.HC1.FlowTempSetp": "Heizkreis 1 Vorlauf-Solltemp.",
    "SC.HC1.MaxFlowTempSetp": "Heizkreis 1 max. Vorlauf-Solltemp.",
    "SC.HC1.DewPointTemperature": "Heizkreis 1 Taupunkt",
    "SC.HC1.RTSD.CurrentRoomTempSetp": "Heizkreis 1 Raum-Solltemp.",
    "SC.HC1.RTSD.PreventionEcoModeActive": "Heizkreis 1 Eco-Sperre",
    "SC.HC1.FPD.Active": "Heizkreis 1 Frostschutz aktiv",
    "SC.HC1.HolidayMode": "Heizkreis 1 Urlaubsmodus",
    "SC.HC1.CurrentOpStatus": "Heizkreis 1 Betriebsstatus",
    "SC.DHW1.SD.ExtraActive": "Warmwasser 1 Extra-Ladung aktiv",
    "SC.DHW1.HolidayAutoTD": "Warmwasser 1 Desinfektion im Urlaub",
    "SC.DHW1.HolidayModeNew": "Warmwasser 1 Urlaubsmodus",
    "SC.IntRoomTemp": "Raumtemperatur (Bedieneinheit)",
    "SC.SeasonOpt.Mode": "Saisonoptimierung",
    "SC.SeasonOpt.TimerStopHeatingSeason": "Saisonoptimierung: Ende Heizperiode in",
    "SC.RTC.RelativeTimer": "Relativzeit Regler",
    "SC.InstallationDate.Day": "Installationsdatum Tag",
    "SC.InstallationDate.Month": "Installationsdatum Monat",
    "SC.InstallationDate.Year": "Installationsdatum Jahr",
    "GWEEBUS.Status": "EEBUS Status",
    "GWEEBUS.CommissioningStatus": "EEBUS Inbetriebnahme",
    "GWEEBUS.CEM.ID": "EEBUS Energiemanager-ID",
    "GWEEBUS.CEM.SKI": "EEBUS Energiemanager-SKI",
    "GWRF.HmIP.IsAnyRFDOnline": "Funkgerät online",
}

# Signale, die bei jeder Abfrage gelesen werden (schnell ändernde Werte)
SIGNAL_SCHNELL = {
    "SRC.CUHP.HP1.CompressorPower", "SRC.CUHP.HP1.CompressorSpeedActual", "SRC.SystemPumpVolumeFlow",
    "SRC.CUHP.HP1.DHWValve", "SRC.CUHP.HP1.FourwayValve", "SRC.CUHP.HMI.CompressorActive",
    "SRC.CUHP.HMI.AddElectricActive", "SRC.CUHP.HP1.DripPanTemp", "SRC.CUHP.HP1.ReturnTemp",
    "SRC.IntFlowTemp", "SRC.CHPumpModulation", "SRC.HC1.FlowCtrl.PumpVolumeFlow",
}


def signal_eintrag(pfad):
    sid = pfad.split("/signals/", 1)[-1]
    name = SIGNAL_NAMEN.get(sid)
    label = ("Signal · " + name + " (" + sid + ")") if name else ("Signal · " + sid)
    topic = "signale/" + "".join(ch if (ch.isalnum() or ch in "._-") else "_" for ch in sid)
    return Eintrag(pfad, label, "signale", topic, S if sid in SIGNAL_SCHNELL else L, 1, None, "signal", sid, 5000)


# Bezeichnungen der Teilwerte von Energie-/Zähler-Ressourcen (emonValue)
EMON_TEILE = {
    "outputProduced": ("Wärme erzeugt", "waerme"),
    "electricity": ("Strom gesamt", "strom"),
    "compressor": ("Strom Verdichter", "verdichter"),
    "eheater": ("Strom Heizstab", "heizstab"),
    "burner": ("Brenner", "brenner"),
    "solar": ("Solar", "solar"),
    "ventilation": ("Lüftung", "lueftung"),
    "ventilationHeatRecovered": ("Lüftung Wärmerückgewinnung", "lueftung_rueckgewinnung"),
    "ch": ("Heizen", "heizen"),
    "dhw": ("Warmwasser", "warmwasser"),
    "pool": ("Pool", "pool"),
    "cooling": ("Kühlen", "kuehlen"),
    "total": ("gesamt", "gesamt"),
}

GRUPPEN = {
    "wp": "Wärmepumpe", "kaelte": "Kältekreis", "ww": "Warmwasser", "hk": "Heizkreise",
    "energie": "Energie", "system": "System", "tarif": "Stromtarif", "anlage": "Anlage",
    "raum": "Räume", "solar": "Solar", "lueftung": "Lüftung", "pool": "Pool",
    "signale": "Signale", "meldungen": "Meldungen", "berechnet": "Berechnet",
}
GRUPPEN_REIHENFOLGE = ["wp", "kaelte", "ww", "hk", "energie", "berechnet", "system", "tarif", "raum",
                       "solar", "lueftung", "pool", "meldungen", "anlage", "signale"]

# Einheiten der API -> Anzeige
EINHEITEN = {"C": "°C", "mins": "min", "db": "dB", "wh": "Wh", 'rpm"': "U/min", "rpm": "U/min",
             "1/min": "U/min"}


def einheit(u):
    if u is None:
        return ""
    u = str(u).strip()
    return EINHEITEN.get(u, u)
