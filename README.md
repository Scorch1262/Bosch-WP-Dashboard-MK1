# Bosch-WP-Dashboard-MK1

Liest eine **Bosch-Wärmepumpe** über den **Connect-Key K 40 RF** aus, zeigt alle Werte auf einer Webseite im Heimnetz und sendet **jeden Wert als eigenes MQTT-Topic** an einen Broker.

Gebaut und getestet für die **Compress 5800i AW** mit Außeneinheit **AW 12 OR-T** und Connect-Key **K40RF_v1**. Es funktioniert aber mit jeder Anlage, die der Connect-Key K 40 RF (bzw. Buderus MX400, IVT/Vulcano/Worcester K 40 RF) unterstützt. Welche Werte es gibt, erkennt das Programm selbst.

![Übersicht](docs/screenshot-uebersicht.png)

<sub>Bilder mit Daten des mitgelieferten Simulators.</sub>

---

## Was es kann

- **Direkt im Heimnetz, ohne Cloud.** Das Programm nutzt die offizielle *K 40 RF Local API* von Bosch (HTTPS, Ports 9442/9443). Internet und Bosch-Konto braucht es nicht.
- **Webseite** im Design der übrigen Dashboards (dunkel, Amber/Teal), im ganzen Netz erreichbar auf Port **8084**:
  - **Übersicht:** Kennzahlen, ein Anlagenschema (Außeneinheit, Inneneinheit, Heizkreis, Warmwasser) mit Strömungsanzeige, Kältekreis (TR1–TR6, PH1/PL1, TL2, TC0/TC3 …) und ein Verlauf bis 48 h. Dazu kommen Heizkreise, Warmwasser, System mit Einschränkungen (EVU, PV, Flüsterbetrieb, variabler Stromtarif), Meldungen und die Module der Anlage.
  - **Energie:** Wärme, Strom und Arbeitszahl je Stunde, Tag und Monat. Dazu kommen die Jahresarbeitszahl (JAZ) der letzten 12 Monate und die Zählerstände.
  - **Werte:** alle Werte mit MQTT-Topic und API-Quelle, durchsuchbar. Hier legst du **für jeden einzelnen Wert fest, ob er per MQTT gesendet wird**.
  - **Einstellungen:** Gateway suchen (mDNS), Token anfordern, Tokens verwalten, Abfrage, MQTT und Webseite.
- **MQTT:** jeder Wert als eigenes Topic, z. B. `bosch_wp/temperatur/aussen` oder `bosch_wp/erzeuger1/status`. Welche Werte gesendet werden, ist je Wert wählbar. Zustände gibt es zusätzlich als deutschen Text (`…_text`). Dazu kommen `status` (online/offline, Last Will), `gateway/verbunden` und wahlweise alles als JSON.
- **Berechnet:** elektrische Gesamtleistung, geschätzte Heizleistung (Volumenstrom × Spreizung), momentane Arbeitszahl, Arbeitszahl heute, gestern, im Monat und im Vormonat sowie die JAZ.
- **Als App auf dem iPad/iPhone:** In Safari „Zum Home-Bildschirm“ wählen. Die Seite öffnet dann mit eigenem Symbol und ohne Browserleiste.
- **Nur lesen:** Die Schnittstelle von Bosch ist schreibgeschützt. Das Programm kann an der Wärmepumpe nichts verstellen.
- **Eine exe, keine Installation:** Das Programm nutzt nur die Python-Standardbibliothek und läuft deshalb auch unter Linux, auf dem Raspberry Pi oder auf OpenWrt-Routern.

| Energie | Handy | Einstellungen |
|---|---|---|
| ![Energie](docs/screenshot-energie.png) | ![Handy](docs/screenshot-handy.png) | ![Einstellungen](docs/screenshot-einstellungen.png) |

![Werte und MQTT-Auswahl](docs/screenshot-werte.png)

---

## Voraussetzungen

- **Connect-Key K 40 RF** mit **Firmware 15.00.01 oder neuer**. Erst ab dieser Version gibt es die lokale Schnittstelle. Der Connect-Key aktualisiert sich normalerweise selbst, wenn er mit der App *Bosch HomeCom Easy* eingerichtet ist und Updates erlaubt sind.
- Connect-Key und Rechner im **selben Netzwerk**.
- **Login** und **Pass** vom Aufkleber des Connect-Key bzw. vom beiliegenden Infoblatt mit den Zugangsdaten.
- Einmalig **Zugang zum Connect-Key**, um zwei Tasten zu drücken.

## Schnellstart

1. Die ZIP aus den *Releases* entpacken und `Bosch-WP-Dashboard-MK1.exe` starten. Daneben entstehen `config.json` und der Ordner `daten`.
2. Im Browser `http://<IP-des-Rechners>:8084/` öffnen. Die Adresse steht auch im Konsolenfenster. Fragt Windows nach der Firewall, „Private Netzwerke“ erlauben.
3. **Einstellungen → Gateway:** Die IP-Adresse des Connect-Key eintragen. **„Im Netzwerk suchen“** findet ihn meist selbst (mDNS-Dienst `_hvac-open-api._tcp`). Sonst steht die IP in der Geräteliste des Routers. Mit **„Verbindung testen“** prüfen.
4. **Zugang einrichten** (nur einmal):
   1. **Login** und **Pass** eintragen. Bindestriche im Pass dürfen bleiben.
   2. Am Connect-Key die Tasten **WLAN** und **Wireless** gleichzeitig **1 Sekunde** drücken. Die LEDs blinken kurz blau.
   3. Innerhalb von **5 Minuten** auf **„Token anfordern“** klicken.

   Das Programm speichert nur das Token, nicht Login und Pass. Danach erkennt es, welche Werte die Anlage liefert. Das dauert je nach Anlage 30 Sekunden bis 2 Minuten, der Fortschritt steht oben auf der Seite.
5. **Einstellungen → MQTT:** Broker eintragen, „MQTT aktiv“ anhaken, **Speichern**.

> Das Gateway kann nur eine begrenzte Zahl Tokens speichern. Ein Token läuft nicht ab. Unter **„Tokens auf dem Gateway“** lassen sich alle Tokens anzeigen und nicht mehr benötigte widerrufen. Meldet das Gateway „Token-Speicher voll“ (HTTP 507), dort aufräumen.

### Fehlermeldungen beim Token

| Meldung | Bedeutung |
|---|---|
| Tastendruck nicht erkannt (412) | Tasten WLAN + Wireless erneut 1 s drücken und innerhalb von 5 Minuten anfordern |
| Login oder Passwort falsch (400) | Login/Pass vom Aufkleber prüfen |
| Token-Speicher voll (507) | alte Tokens unter „Tokens auf dem Gateway“ widerrufen |
| Gateway nicht erreichbar | IP-Adresse prüfen, Firmware ab 15.00.01? Gast-/Client-Isolation im WLAN? |
| Token abgelehnt (401) | Token wurde widerrufen oder das Gateway zurückgesetzt – neues Token anfordern |

---

## Welche Werte?

Die Schnittstelle liefert je nach Anlage unterschiedlich viel. Das Programm fragt beim ersten Start alle bekannten Ressourcen ab und merkt sich, welche vorhanden sind (`daten/erkennung.json`). Diese Erkennung wiederholt es einmal am Tag oder auf Knopfdruck. Fehlt ein Wert, liefert ihn die Anlage nicht.

- **Schnelle Werte** (Standard alle 30 s): Temperaturen, Leistungen, Drehzahlen, Zustände, Meldungen.
- **Langsame Werte** (Standard alle 120 s): Energiezähler, Starts, Laufzeiten, Einschränkungen, Tarif, Signale.
- **Gerätedaten** (alle 6 h): Module, Firmware, Netzwerk.
- **Aufzeichnungen** (stündlich): Wärme und Strom je Stunde, Tag und Monat aus dem Energiemonitoring der Wärmepumpe. Liefert das Gateway keine Aufzeichnungen, merkt sich das Programm die Zählerstände selbst (`daten/tageszaehler.json`) und rechnet die Tageswerte daraus.
- **Signale** (`/signals`): zusätzliche Rohwerte der Regelung, z. B. Kondensatwanne (TA4), Umschaltventil Warmwasser, EVU-Sperre. Bekannte Signale haben einen deutschen Namen, alle anderen erscheinen mit ihrer ID.

Fühler mit Sonderzustand (offen, Kurzschluss, „kein Messwert“) zeigt die Webseite als Text. Per MQTT wird dafür keine Zahl gesendet.

**Heizleistung und momentane Arbeitszahl** sind eine **Schätzung** aus Volumenstrom × Spreizung (Vorlauf TC3 – Rücklauf TC0). Die Arbeitszahlen für Tag, Monat und Jahr stammen dagegen aus den Energiezählern der Wärmepumpe.

---

## MQTT

Alle Topics liegen unter dem Basis-Topic, Standard `bosch_wp`, z. B. `bosch_wp/temperatur/aussen`. Das Basis-Topic darf auch leer sein. Zahlen werden mit Punkt als Dezimaltrenner gesendet, Zustände als Rohwert der API (z. B. `heating`).

- `…/status`: `online` / `offline` (Last Will, retained)
- `…/gateway/verbunden`: `1` / `0`
- `…/<topic>_text`: deutscher Text zu Zuständen, z. B. `erzeuger1/status_text` = `Heizen` (abschaltbar)
- `…/signale/<ID>`: Signale, z. B. `signale/SRC.CUHP.HP1.DripPanTemp` (abschaltbar)
- `…/json`: alle Werte in einem JSON-Objekt (wahlweise)
- Option „Nur Änderungen senden“: Unveränderte Werte werden erst nach „Senden erzwingen nach (s)“ erneut gesendet.

### Welche Werte gesendet werden

Auf der Seite **Werte** hat jede Zeile ein Häkchen in der Spalte **MQTT**:

- **Haken an:** Der Wert wird gesendet (Standard, auch für neu erkannte Werte).
- **Haken aus:** Der Wert wird nicht mehr gesendet, auch nicht im JSON-Topic. Mit „Retain setzen“ löscht das Programm den letzten Wert zusätzlich beim Broker (leere retained-Nachricht), damit dort nichts Veraltetes stehen bleibt.
- Das Häkchen in der Gruppenzeile schaltet eine ganze Gruppe, z. B. alle Signale.
- **„Angezeigte senden“ / „Angezeigte nicht senden“** gelten für alle Zeilen, die der Filter gerade zeigt. Ein Beispiel: Filter `temperatur` eingeben und alle Temperaturen auf einmal ab- oder anwählen.
- Die Auswahl „nur gesendete“ / „nur nicht gesendete“ zeigt, was gerade ausgewählt ist.

Änderungen gelten sofort. Ein wieder angewählter Wert wird sofort gesendet. Die Auswahl steht in `config.json` unter `mqtt` → `ausgeschlossen`. Ist unter Einstellungen „Signale senden“ aus, sind die Signale gesperrt, unabhängig von ihren Häkchen.

Weitere Bereiche, sofern vorhanden: `heizkreis2…4/…`, `warmwasser2/…`, `erzeuger2…6/…`, `zone1…16/…`, `funk1…32/…` (Raumregler/Thermostate), `solar/…`, `lueftung/…`, `pool/…`, `system/…`, `begrenzung/…`, `einschraenkung/…`, `tarif/…`, `gateway/…`, `anlage/…`. Die genaue Liste der eigenen Anlage steht auf der Seite **Werte**.

| Bereich | Topic (nach Basis-Topic) | Bedeutung | Quelle (API) |
|---|---|---|---|
| Wärmepumpe | `temperatur/aussen` | Außentemperatur (T1) | `/system/sensors/temperatures/outdoor_t1` |
| Wärmepumpe | `temperatur/vorlauf` | Vorlauftemperatur (T0) | `/heatSources/actualSupplyTemperature` |
| Wärmepumpe | `temperatur/vorlauf_soll` | Vorlauf-Solltemperatur | `/heatSources/currentSupplySetpoint` |
| Wärmepumpe | `temperatur/ruecklauf` | Rücklauftemperatur | `/heatSources/returnTemperature` |
| Wärmepumpe | `temperatur/vorlauf_zuheizer` | Vorlauf Zuheizer (TC1) | `/heatSources/additionalHeater/flowTemp` |
| Wärmepumpe | `waermepumpe/modulation_pct` | Modulation | `/heatSources/actualModulation` |
| Wärmepumpe | `waermepumpe/anforderung` | Wärmeanforderung | `/heatSources/actualHeatDemand` |
| Wärmepumpe | `verdichter/leistung_w` | Verdichter el. Leistung | `/heatSources/compressor/powerElecActual` |
| Wärmepumpe | `heizstab/leistung_w` | Heizstab el. Leistung | `/heatSources/eHeater/powerElecActual` |
| Wärmepumpe | `heizstab/leistung_kw` | Heizstab Leistung (grob) | `/heatSources/eHeater/powerElecActualLowResolution` |
| Wärmepumpe | `heizstab/status` | Heizstab Status | `/heatSources/Source/eHeater/status` |
| Wärmepumpe | `zuheizer/status` | Zuheizer Primärkreis | `/heatSources/additionalHeater/primary/status` |
| Wärmepumpe | `waermepumpe/aktiver_erzeuger` | Aktiver Wärmeerzeuger | `/heatSources/hybrid/activeHeatSource` |
| Wärmepumpe | `waermepumpe/brenner` | Brenner in Betrieb | `/heatSources/flameStatus` |
| Wärmepumpe | `anlage/druck_bar` | Systemdruck | `/heatSources/systemPressure` |
| Wärmepumpe | `waermepumpe/notbetrieb` | Notbetrieb | `/heatSources/fallbackOperation/status` |
| Wärmepumpe | `waermepumpe/starts` | Starts seit Installation | `/heatSources/numberOfStarts` |
| Wärmepumpe | `waermepumpe/betriebszeit_h` | Betriebszeit gesamt | `/heatSources/workingTime/totalSystem` |
| Kältekreis | `waermepumpe/kaeltekreise` | Kältekreise verbunden | `/heatSources/numberOfRefrigerantCircuitsOnline` |
| Kältekreis | `temperatur/luft_tl2` | Lufteintritt Verdampfer (TL2) | `/heatSources/sensors/evaporatorTemp_tl2` |
| Kältekreis | `temperatur/luft_tl1` | Luft Zusatzfühler (TL1) | `/heatSources/sensors/evaporatorTemp_tl1` |
| Warmwasser | `speicher/temperatur` | Speicher Mitte/unten (TW1) | `/heatSources/dhw/cylinderTemperature` |
| Warmwasser | `speicher/temperatur_oben` | Speicher oben | `/heatSources/dhw/cylinderUpperTemp` |
| Warmwasser | `speicher/smart_funktion` | Warmwasser Smart-Funktion | `/heatSources/smartFunction/active` |
| Energie | `energie/gesamt/…` | Energie gesamt (Teilwerte) | `/heatSources/emon/totalConsumption` |
| Energie | `energie/heizen/…` | Energie Heizen (Teilwerte) | `/heatSources/emon/chConsumption` |
| Energie | `energie/warmwasser/…` | Energie Warmwasser (Teilwerte) | `/heatSources/emon/dhwConsumption` |
| Energie | `energie/kuehlen/…` | Energie Kühlen (Teilwerte) | `/heatSources/emon/coolingConsumption` |
| Energie | `energie/pool/…` | Energie Pool (Teilwerte) | `/heatSources/emon/poolConsumption` |
| Meldungen | `meldungen/anzahl` | Anzahl aktiver Meldungen | `/notifications` |
| Meldungen | `meldungen/aktiv` | aktive Codes (Anzeige-/Ursachencode) | `/notifications` |
| Wärmeerzeuger 1 | `erzeuger1/typ` | Wärmepumpentyp | `/heatSources/hs1/heatPumpType` |
| Wärmeerzeuger 1 | `erzeuger1/status` | Betriebszustand | `/heatSources/hs1/refrigerant/status` |
| Wärmeerzeuger 1 | `erzeuger1/verdichter/leistung_w` | Verdichter el. Leistung | `/heatSources/hs1/refrigerant/compressorElecPowerActual` |
| Wärmeerzeuger 1 | `erzeuger1/verdichter/drehzahl_pct` | Verdichterdrehzahl | `/heatSources/hs1/refrigerant/compressorActualSpeed` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/verdichter_tr1` | Verdichter (TR1) | `/heatSources/hs1/refrigerant/compressorTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/fluessig_tr3` | Flüssigkeitsleitung Heizen (TR3) | `/heatSources/hs1/refrigerant/liquidPipeHeatingTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/fluessig_tr4` | Flüssigkeitsleitung Kühlen (TR4) | `/heatSources/hs1/refrigerant/liquidPipeCoolingTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/sauggas_tr5` | Sauggas (TR5) | `/heatSources/hs1/refrigerant/suctionGasTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/heissgas_tr6` | Heißgas (TR6) | `/heatSources/hs1/refrigerant/hotGasTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/hochdruck_ph1` | Hochdruck-Temperatur (PH1) | `/heatSources/hs1/refrigerant/highPressureTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/niederdruck_pl1` | Niederdruck-Temperatur (PL1) | `/heatSources/hs1/refrigerant/lowPressureTemp` |
| Wärmeerzeuger 1 | `erzeuger1/pumpe_pct` | Heizungspumpe Drehzahl | `/heatSources/hs1/refrigerant/heatCarrierPumpSpeed` |
| Wärmeerzeuger 1 | `erzeuger1/ventilator_pct` | Ventilator Außeneinheit | `/heatSources/hs1/oduFanSpeed` |
| Wärmeerzeuger 1 | `erzeuger1/volumenstrom_lh` | Volumenstrom (PC0) | `/heatSources/hs1/pumpVolumeFlow` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/vorlauf_tc3` | Vorlauf Kondensator (TC3) | `/heatSources/hs1/supplyFlowCondenserTemp` |
| Wärmeerzeuger 1 | `erzeuger1/temperatur/ruecklauf_tc0` | Rücklauf (TC0) | `/heatSources/hs1/returnFlowTemp` |
| Wärmeerzeuger 1 | `erzeuger1/sicherheitsplatine` | Sicherheitsplatine | `/heatSources/hs1/safetyBoard/status` |
| Wärmeerzeuger 1 | `erzeuger1/starts/…` | Starts (Teilwerte) | `/heatSources/hs1/numberOfStarts` |
| Wärmeerzeuger 1 | `erzeuger1/laufzeit/…` | Laufzeit (Teilwerte) | `/heatSources/hs1/workingTime` |
| Wärmeerzeuger 1 | `erzeuger1/energie/gesamt/…` | Energie gesamt (Teilwerte) | `/heatSources/hs1/emon/totalConsumption` |
| Wärmeerzeuger 1 | `erzeuger1/energie/heizen/…` | Energie Heizen (Teilwerte) | `/heatSources/hs1/emon/chConsumption` |
| Wärmeerzeuger 1 | `erzeuger1/energie/warmwasser/…` | Energie Warmwasser (Teilwerte) | `/heatSources/hs1/emon/dhwConsumption` |
| Heizkreis 1 | `heizkreis1/status` | Status | `/heatingCircuits/hc1/overallStatus` |
| Heizkreis 1 | `heizkreis1/sommer_winter` | Sommer/Winter | `/heatingCircuits/hc1/currentSuWiMode` |
| Heizkreis 1 | `heizkreis1/raumtemperatur` | Raumtemperatur | `/heatingCircuits/hc1/roomtemperature` |
| Heizkreis 1 | `heizkreis1/raum_soll` | Raum-Solltemperatur | `/heatingCircuits/hc1/currentRoomSetpoint` |
| Heizkreis 1 | `heizkreis1/luftfeuchte_pct` | Luftfeuchte | `/heatingCircuits/hc1/actualHumidity` |
| Heizkreis 1 | `heizkreis1/pumpe` | Heizkreispumpe | `/heatingCircuits/hc1/pumpStatus` |
| Heizkreis 1 | `heizkreis1/mischer_pct` | Mischer | `/heatingCircuits/hc1/mixerPosition` |
| Heizkreis 1 | `heizkreis1/vorlauf_max` | max. Vorlauftemperatur | `/heatingCircuits/hc1/maxFlowTemp` |
| Heizkreis 1 | `heizkreis1/boost_restzeit_min` | Boost Restzeit | `/heatingCircuits/hc1/boostRemainingTime` |
| Heizkreis 1 | `heizkreis1/fenster_offen` | Fenster-offen-Erkennung | `/heatingCircuits/hc1/openWindowDetection/status` |
| Warmwasser 1 | `warmwasser1/temperatur` | Ist-Temperatur | `/dhwCircuits/dhw1/actualTemp` |
| Warmwasser 1 | `warmwasser1/soll` | Solltemperatur | `/dhwCircuits/dhw1/currentSetpoint` |
| Warmwasser 1 | `warmwasser1/stufe` | Temperaturstufe | `/dhwCircuits/dhw1/currentTemperatureLevel` |
| Warmwasser 1 | `warmwasser1/status` | Status | `/dhwCircuits/dhw1/overallStatus` |
| Warmwasser 1 | `warmwasser1/desinfektion` | Thermische Desinfektion | `/dhwCircuits/dhw1/tdrunningStatus` |
| Warmwasser 1 | `warmwasser1/extra_restzeit_min` | Extra-Warmwasser Restzeit | `/dhwCircuits/dhw1/chargeRemainingTime` |
| Warmwasser 1 | `warmwasser1/auslauf` | Auslauftemperatur | `/dhwCircuits/dhw1/outTemp` |
| Warmwasser 1 | `warmwasser1/zapfmenge_lmin` | Zapfmenge | `/dhwCircuits/dhw1/volumeFlow` |
| Berechnet | `berechnet/el_leistung_w` | El. Leistung gesamt (Verdichter + Heizstab) | `–` |
| Berechnet | `berechnet/heizleistung_w` | Heizleistung (geschätzt aus Volumenstrom × ΔT) | `–` |
| Berechnet | `berechnet/cop_aktuell` | Momentane Arbeitszahl (geschätzt) | `–` |
| Berechnet | `berechnet/spreizung_k` | Spreizung Vorlauf – Rücklauf | `–` |
| Berechnet | `berechnet/betriebsart` | Betriebsart | `–` |
| Berechnet | `berechnet/waerme_heute_kwh` | Wärme heute | `–` |
| Berechnet | `berechnet/strom_heute_kwh` | Strom heute | `–` |
| Berechnet | `berechnet/cop_heute` | Arbeitszahl heute | `–` |
| Berechnet | `berechnet/cop_gestern` | Arbeitszahl gestern | `–` |
| Berechnet | `berechnet/cop_monat` | Arbeitszahl laufender Monat | `–` |
| Berechnet | `berechnet/cop_vormonat` | Arbeitszahl Vormonat | `–` |
| Berechnet | `berechnet/jaz` | Jahresarbeitszahl (letzte 12 Monate) | `–` |

Energie-Teilwerte (`…/…`): `waerme_kwh` (Wärme erzeugt), `strom_kwh` (Strom gesamt), `verdichter_kwh`, `heizstab_kwh`; bei Starts/Laufzeiten `heizen`, `warmwasser`, `gesamt`.

---

## Konfiguration (`config.json`)

Fast alles lässt sich auf der Webseite einstellen. Die Datei liegt neben der exe bzw. neben `app.py`.

| Bereich | Schlüssel | Bedeutung |
|---|---|---|
| `web` | `port`, `titel` | Port der Webseite (Standard 8084), Titel |
| `gateway` | `host` | IP-Adresse oder Name des Connect-Key |
| | `token`, `token_id`, `client_name` | werden bei „Token anfordern“ gesetzt |
| | `intervall_s`, `langsam_s`, `timeout_s` | Abfragezeiten |
| | `signale`, `aufzeichnungen` | Signale bzw. Energie-Aufzeichnungen lesen |
| | `auth_port`, `daten_port`, `tls` | nur für den Simulator ändern (Standard 9442, 9443, `true`) |
| `mqtt` | `aktiv`, `host`, `port`, `benutzer`, `passwort`, `client_id` | Broker |
| | `basis_topic`, `retain`, `nur_aenderungen`, `erzwingen_s` | Topic-Aufbau und Sendeverhalten |
| | `texte`, `signale`, `json_topic` | `…_text`-Topics, Signale, JSON-Topic |
| | `ausgeschlossen` | Werte, die **nicht** gesendet werden (Liste der IDs, wird über die Seite **Werte** gepflegt) |

> `config.json` enthält das Zugangstoken zum Gateway. Die Datei also nicht weitergeben. Die Webseite zeigt das Token nie an, nur die letzten vier Zeichen.

Die Webseite hat keine Anmeldung. Sie gehört deshalb nur ins Heimnetz und sollte nicht per Portweiterleitung ins Internet freigegeben werden. Änderungen über fremde Webseiten (CSRF) blockiert das Programm.

---

## Linux, Raspberry Pi, OpenWrt

Python 3.8 oder neuer mit dem Modul `ssl` genügt. Weitere Pakete braucht es nicht:

```sh
python3 app.py
```

- **systemd** (Raspberry Pi, Debian): Vorlage `tools/linux/bosch-wp-dashboard.service`
- **OpenWrt** (z. B. GL.iNet Brume 2): Vorlage `tools/openwrt/bosch-wp-dashboard`. Das Paket `python3` installieren. Es enthält auch `python3-openssl`, das für die verschlüsselte Verbindung zum Gateway nötig ist.

## Ohne Wärmepumpe ausprobieren – Simulator

`tools/k40_simulator.py` simuliert einen Connect-Key K 40 RF mit einer Compress 5800i AW. Die Werte ändern sich laufend: Heizen, Warmwasser, Abtauen und Pause im 2-Stunden-Takt. Energie-Aufzeichnungen, Meldungen und Signale sind auch dabei.

```sh
python tools/k40_simulator.py --auth-port 19442 --daten-port 19443
```

In `config.json` dann `"auth_port": 19442, "daten_port": 19443` eintragen (ohne openssl zusätzlich `"tls": false` und den Simulator mit `--http` starten). Auf der Webseite als Adresse `127.0.0.1` und als Login `K40Login` / Pass `ABCD-EFGH-IJKL` verwenden. Der Tastendruck gilt in den ersten 5 Minuten und nach jedem Enter im Simulator-Fenster als erfolgt.

---

## Selbst bauen

### GitHub Actions

Der Workflow `.github/workflows/build-exe.yml` läuft bei jedem Push:

1. Tests, darunter ein Ende-zu-Ende-Test mit Simulator und MQTT-Testbroker
2. Build der exe mit PyInstaller 6.22.3 (`--onefile`, eigenes Symbol)
3. ZIP mit exe, README, `config.beispiel.json`, Simulator und Ordner `daten`, als Artefakt unter *Actions*
4. Steht in `app.py` eine neue `APP_VERSION`, entsteht automatisch ein Release `v<Version>` mit der ZIP.

Der Ordner `.github` ist versteckt. Beim Hochladen über die GitHub-Weboberfläche wird er leicht vergessen, deshalb besser per `git push` oder GitHub Desktop hochladen.

### Offline-Build-Kit (Mac lädt, Win10 baut)

Im Ordner `offline_build_kit` liegt ein Kit, mit dem ein Windows-10-PC **ohne Internet** dieselbe exe baut:

1. Mac: `offline_build_kit/1_mac_pakete_herunterladen.sh` lädt PyInstaller für Windows / Python 3.11.
2. Projektordner auf den Win10-PC kopieren → `2_win10_pakete_installieren.bat`
3. `3_win10_exe_bauen.bat` → `offline_build_kit\fertige_exe\Bosch-WP-Dashboard-MK1-v<Version>-windows\` und dieselbe ZIP wie im Release

Details und Fehlerbehebung: [`offline_build_kit/ANLEITUNG.md`](offline_build_kit/ANLEITUNG.md). Das Kit steckt auch in der „Source code (zip)“ jedes Releases.

### Tests

```sh
python -m unittest discover -s tests -v
```

---

## Dateien

| Datei / Ordner | Inhalt |
|---|---|
| `app.py` | Programmstart, Webserver, API, Einstellungen, MQTT-Weiterleitung |
| `wp/k40.py` | Client für die K 40 RF Local API (Token, Lesen, mDNS-Suche) |
| `wp/katalog.py` | alle Ressourcen mit deutschen Namen, Topics und Übersetzungen |
| `wp/werte.py` | Umwandlung der API-Antworten in Einzelwerte |
| `wp/abfrage.py` | Erkennung, Abfrage, Kernwerte, berechnete Werte, Verlauf |
| `wp/energie.py` | Aufzeichnungen, Tageszähler, Arbeitszahlen |
| `wp/mqtt.py` | MQTT-Client |
| `wp/webui.py`, `wp/icons.py` | Webseite und App-Symbol |
| `tools/` | Simulator, Dienstvorlagen für Linux/OpenWrt |
| `tests/` | Einheiten- und Ende-zu-Ende-Tests |
| `offline_build_kit/` | Offline-Build-Kit |
| `daten/` | Verlauf, Tageszähler, Erkennung (entsteht beim Start) |

---

## Hinweise

- Dieses Projekt ist kein Produkt von Bosch und wird von Bosch nicht unterstützt. „Bosch“, „Compress“, „Connect-Key“ und „HomeCom“ sind Marken ihrer Inhaber.
- Grundlage der Schnittstelle ist die öffentliche Dokumentation der Bosch Home Comfort Group: [github.com/bosch-home-comfort/api-docs](https://github.com/bosch-home-comfort/api-docs) (OpenAPI „K 40 RF Local API“ v15.00.01, Apache-2.0).
- Das Gateway nutzt ein selbstsigniertes Zertifikat. Die Verbindung ist verschlüsselt, die Identität des Gateways wird aber, wie von Bosch beschrieben, nicht geprüft.
