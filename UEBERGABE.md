# Übergabe – Bosch-WP-Dashboard-MK1

Technische Notizen für die Weiterentwicklung. Nutzerdoku siehe `README.md`.

## Schnittstelle (K 40 RF Local API)

- Offizielle Beschreibung: `github.com/bosch-home-comfort/api-docs`, Datei `openapi/k-40-rf.yaml` (v15.00.01) und `docs/k-40-rf.md`. **Keine Pfade raten** – neue Ressourcen nur aus dieser Beschreibung übernehmen.
- Port **9442**: `POST /auth/token` (Formular: `grant_type=password`, `username`, `password` ohne Bindestriche, `client_name`) → `{"access_token", "token_type": "Bearer", "scope": "open_api.read"}`; `GET /auth/token` (Liste), `POST /auth/revoke` (`token_id`, `usage_type=private`). Vor dem Anlegen: Tasten WLAN + Wireless 1 s, danach 5 min Zeit, sonst HTTP 412.
- Port **9443**: `GET <pfad>` mit `Authorization: Bearer …`. Antworten haben `id`, `type`, `writeable` und je nach Typ `value`/`values`.
- Selbstsigniertes Zertifikat, Hostname passt nicht → `CERT_NONE`, `check_hostname=False`. Falls der Handshake scheitert, schaltet `K40Client` einmalig auf einen kompatiblen TLS-Modus (`SECLEVEL=0`, ab TLS 1.0) um (`status.tls_kompatibel`).
- Nur lesend. Das Programm schreibt nichts.
- mDNS-Dienst `_hvac-open-api._tcp.local.` – `gateways_suchen()` schickt eine PTR-Anfrage mit „Unicast-Antwort“ von einem freien Port (kein Port 5353 nötig).

### Antworttypen → `wp/werte.py`

| `type` | Behandlung |
|---|---|
| `floatValue`, `integerValue` | Zahl + Einheit; `state` (Liste oder Objekt, z. B. `{"open": -32768}`) → Sonderzustand: mit Einheit kein Messwert (`v=None`, Text), ohne Einheit Zahl bleibt + Text. Zusätzlich |Wert| ≥ 3276,7 bei Messeinheiten = kein Messwert, Luftfeuchte 255 % = kein Fühler. Laufzeit in s → h. |
| `stringValue` | Text; `valueConfig.codingType=base64` (UTF-16BE) wird dekodiert (Zonennamen); Übersetzung über `katalog.ENUMS` |
| `arrayData` | `values` → `"ch,dhw"` + übersetzter Text |
| `emonValue` | Teilwerte `pfad#teil` (`outputProduced`, `electricity`, `compressor`, `eheater`, `ch`, `dhw`, `total` …) |
| `errorList` | `/notifications#anzahl` und `#codes` (`dcd/ccd`), Liste in `extra` |
| `systeminfo` | Module (`ModuleHwIdentStr`, `ProductName`, `Ver`) → `extra` für Kopfzeile/Anlagenschema |
| `updateStatus`, `apList`, `deviceErrors` | kurz zusammengefasst |
| `yRecordingExtended` | nur in `wp/energie.py` (Aufzeichnungen) |

## Aufbau

| Datei | Inhalt |
|---|---|
| `app.py` | `APP_VERSION`, Konfiguration (`DEFAULT_CONFIG`, `RULES`, `validate`), HTTP-Server + API, MQTT-Weiterleitung `mqtt_senden()` |
| `wp/k40.py` | `K40Client` (Keep-Alive auf 9443, eine Wiederholung bei abgerissener Verbindung), Token-Funktionen, mDNS |
| `wp/katalog.py` | `GLOBAL` (feste Pfade), `FAMILIEN` + `VORLAGEN` (hs1–6, hc1–4, dhw1–2, sc1, Lüftung, zone1–16, device1–32), `SIGNAL_NAMEN`, `ENUMS`, `EMON_TEILE` |
| `wp/abfrage.py` | Thread `Abfrage`: Erkennung (`_erkennung`), Zyklus (`_zyklus`), `KERN` (Kandidatenlisten für die Übersicht), `BERECHNET`, `Verlauf` (48 h, 1 Punkt/min) |
| `wp/energie.py` | Aufzeichnungen (`P1D` 31 Tage, `P1M` 13 Monate, `PT1H` ab gestern), eigene Tageszähler als Ersatz, COP/JAZ |
| `wp/mqtt.py` | MQTT 3.1.1, nur Senden, LWT `status` |
| `wp/webui.py` | komplette Seite (CSS/HTML/JS), eigener Canvas-Chart, kein CDN |
| `wp/icons.py` | PNG-Symbole (180/512) + Manifest für „Zum Home-Bildschirm“ |
| `tools/k40_simulator.py` | HTTPS-Simulator (openssl-Zertifikat, sonst `--http`), Tokens bleiben über Neustarts erhalten |

### Ablauf der Abfrage

1. Ohne Host/Token: warten.
2. Erkennung, wenn keine bekannten Ressourcen, auf Knopfdruck oder > 24 h her: alle `GLOBAL`-Pfade, je Familie zuerst Probe-Pfade (bei Zonen/Funkgeräten Abbruch nach zwei Lücken), dann `/signals`. Ergebnis in `daten/erkennung.json`.
3. Zyklus: Stufe `schnell` jedes Mal, `langsam` nach `langsam_s`, `statisch` alle 6 h. 3× 404/400 in Folge → Ressource entfernt.
4. 401/403 → `TokenUngueltig`, Abfrage hält an, bis ein neues Token gespeichert ist.
5. Danach `_berechnen()` (Kernwerte, berechnete Werte), Verlauf, Listener (MQTT).

## Entscheidungen

- **Nur Standardbibliothek** (wie die anderen Dashboards): läuft als exe, auf Linux, Raspberry Pi und OpenWrt.
- **Port 8084** – laut Liste im Netz frei (belegt u. a. 8000, 8080–8083, 8085–8099, 5000–5003).
- **Login/Pass werden nicht gespeichert**, nur das Token. Das Token geht nie an die Webseite (nur die letzten 4 Zeichen).
- **CSRF-Schutz**: POST nur ohne `Origin` oder mit `Origin` = `Host`.
- **MQTT**: Rohwert der API auf dem Topic, deutscher Text auf `…_text`; Sonderzustände senden keine Zahl.
- **MQTT-Auswahl je Wert** (seit 1.1.0): `mqtt.ausgeschlossen` ist eine Ausschlussliste der Wert-IDs (`pfad` bzw. `pfad#teil`, `calc:…`). Neu erkannte Werte werden also automatisch gesendet. Geändert wird nur über `POST /api/mqtt_auswahl {"ids": [...], "senden": bool}` (nicht über `/api/config`). Beim Abwählen löscht `MqttPublisher.loeschen()` die retained-Nachrichten (leere Nutzlast), beim Anwählen leert `vergessen()` die Merkliste für „nur Änderungen“ und es wird sofort gesendet. `AUSWAHL_VERSION` in `/api/data` signalisiert der Seite, die Auswahl über `/api/meta` (`mqtt_aus`) neu zu laden.
- **Lüfter-Animation**: per `requestAnimationFrame` als `rotate(Winkel)` um den Ursprung der Gruppe (= Nabe). Eine CSS-Animation mit `transform-box: fill-box` drehte um die Mitte des Flügel-Umrisses, die nicht auf der Nabe liegt, deshalb eierte der Lüfter.
- **Heizleistung** = Volumenstrom (l/h) × 1,163 × (TC3 – TC0) – nur eine Schätzung, deutlich so beschriftet.
- **Keine Schreibfunktionen** – die API ist ohnehin nur lesend.

## Offen / nicht am echten Gerät geprüft

- Getestet mit dem Simulator (HTTPS und HTTP), einem MQTT-Testbroker und im Browser (Desktop und Handy). Ein echter Connect-Key K 40 RF stand nicht zur Verfügung.
- Ob das echte Gateway Keep-Alive unterstützt, ist offen. Der Client funktioniert in beiden Fällen.
- Einheiten von Signalen und von `workingTime`-Teilwerten sind in der Bosch-Beschreibung nicht festgelegt. Sie werden so übernommen, wie das Gateway sie liefert.
- Welche `hs`-Nummer die Wärmepumpe hat (hs1 oder hs2 bei Hybrid), ermittelt die Erkennung. Die Übersicht nimmt den ersten Wärmeerzeuger mit Werten.

## Tests

`python -m unittest discover -s tests -v` – Einheitentests (`test_werte.py`) und Ende-zu-Ende (`test_ende_zu_ende.py`: Simulator + Programm als eigener Prozess + MQTT-Testbroker). Der GitHub-Workflow baut nur, wenn alle Tests bestehen.
