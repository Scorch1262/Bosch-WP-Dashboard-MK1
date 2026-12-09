# Changelog

## 1.0.0 – 2026-12-09

Erstversion.

- Lokale Abfrage einer Bosch-Wärmepumpe über die *K 40 RF Local API* des Connect-Key K 40 RF (HTTPS, Ports 9442/9443, Firmware ab 15.00.01)
- Token anfordern (Tasten WLAN + Wireless), Tokens auflisten und widerrufen, Token manuell eintragen
- Gateway-Suche per mDNS, Verbindungstest
- Automatische Erkennung aller vorhandenen Ressourcen (Wärmeerzeuger, Heizkreise, Warmwasser, Zonen, Funkgeräte, Solar, Lüftung, Pool, System, Tarif, Signale)
- Webseite: Übersicht mit Anlagenschema und Verlauf (48 h), Energie mit Arbeitszahlen (Stunde/Tag/Monat, JAZ), alle Werte, Einstellungen, Protokoll
- MQTT: jeder Wert als eigenes Topic, Zustandstexte, Status mit Last Will, optional JSON
- Berechnete Werte: el. Gesamtleistung, geschätzte Heizleistung, momentane Arbeitszahl, Arbeitszahl heute/gestern/Monat/Vormonat, JAZ
- App-Symbol und Manifest für „Zum Home-Bildschirm“
- Simulator, Einheiten- und Ende-zu-Ende-Tests
- GitHub-Actions-Build (Tests, exe, ZIP, Release) und Offline-Build-Kit v1.0.0
