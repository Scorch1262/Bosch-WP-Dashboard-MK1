"""Client für die lokale REST-API des Bosch Connect-Key K 40 RF (auch Buderus MX400,
IVT/Vulcano/Worcester K 40 RF).

Grundlage ist die offizielle Beschreibung der Bosch Home Comfort Group
(https://github.com/bosch-home-comfort/api-docs, Gateway-Firmware ab 15.00.01):

- Port 9442: Zugangstoken anlegen, auflisten, widerrufen (HTTPS, Formular-Daten)
- Port 9443: Ressourcen lesen (HTTPS GET, "Authorization: Bearer <token>")
- Das Gateway hat ein selbstsigniertes Zertifikat -> keine Zertifikatsprüfung
  (die Verbindung bleibt verschlüsselt, nur die Identität wird nicht geprüft).
- Die API ist nur lesend. Dieses Programm schreibt nichts ins Gateway.

Nur Python-Standardbibliothek.
"""

import http.client
import json
import socket
import ssl
import struct
import threading
import time
from urllib.parse import urlencode

AUTH_PORT = 9442
DATEN_PORT = 9443
MDNS_DIENST = "_hvac-open-api._tcp.local"


class K40Fehler(Exception):
    """Fehler beim Gespräch mit dem Gateway. status = HTTP-Status oder None."""

    def __init__(self, text, status=None):
        super().__init__(text)
        self.status = status


def host_bereinigen(host):
    """Entfernt http(s)://, Pfad und Port aus einer Eingabe."""
    h = (host or "").strip()
    for p in ("https://", "http://"):
        if h.lower().startswith(p):
            h = h[len(p):]
    h = h.split("/")[0]
    if h.startswith("[") and "]" in h:          # IPv6 in Klammern
        return h[1:h.index("]")]
    if h.count(":") == 1:                         # Port abschneiden
        h = h.split(":")[0]
    return h.strip()


def passwort_bereinigen(pw):
    """Laut Bosch: alle Bindestriche aus 'Pass' vom Typenschild entfernen."""
    return (pw or "").replace("-", "").replace(" ", "").strip()


def _ssl_kontext(kompatibel=False):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    if kompatibel:
        # Für ältere Gateway-Firmware: ältere Verfahren zulassen
        try:
            ctx.minimum_version = ssl.TLSVersion.TLSv1
        except (AttributeError, ValueError):
            pass
        try:
            ctx.set_ciphers("DEFAULT:@SECLEVEL=0")
        except ssl.SSLError:
            pass
    return ctx


# Fehlertexte laut Bosch-Dokumentation (Abschnitt "HTTP errors")
HTTP_TEXT = {
    400: "Login oder Passwort falsch (invalid_grant). Bindestriche im Passwort werden automatisch entfernt.",
    401: "Token ungültig oder widerrufen – bitte ein neues Token anfordern.",
    403: "Zugriff verweigert (falscher Port oder fehlende Berechtigung des Tokens).",
    404: "Ressource nicht vorhanden.",
    412: "Tastendruck nicht erkannt (physical_proximity_unproven). Am Gateway die Tasten WLAN und "
         "Wireless gleichzeitig 1 Sekunde drücken (LEDs blinken kurz blau) und innerhalb von 5 Minuten erneut anfordern.",
    415: "Falsches Datenformat der Anfrage.",
    507: "Token-Speicher des Gateways ist voll – zuerst nicht mehr benötigte Tokens widerrufen.",
}


class K40Client:
    """Hält eine Verbindung zum Daten-Port offen (Keep-Alive) und liest Ressourcen."""

    def __init__(self, host, token="", auth_port=AUTH_PORT, daten_port=DATEN_PORT,
                 tls=True, timeout=10.0):
        self.host = host_bereinigen(host)
        self.token = (token or "").strip()
        self.auth_port = int(auth_port)
        self.daten_port = int(daten_port)
        self.tls = bool(tls)
        self.timeout = float(timeout)
        self.kompatibel = False
        self._conn = None
        self._lock = threading.Lock()
        self.anfragen = 0
        self.letzte_dauer_ms = 0

    # ------------------------------------------------------------------
    def _neue_verbindung(self, port, timeout=None):
        t = self.timeout if timeout is None else timeout
        if not self.tls:
            return http.client.HTTPConnection(self.host, port, timeout=t)
        return http.client.HTTPSConnection(self.host, port, timeout=t,
                                           context=_ssl_kontext(self.kompatibel))

    def close(self):
        with self._lock:
            self._schliessen()

    def _schliessen(self):
        if self._conn is not None:
            try:
                self._conn.close()
            except Exception:  # noqa: BLE001
                pass
        self._conn = None

    def _anfrage(self, conn, methode, pfad, body=None, headers=None):
        conn.request(methode, pfad, body=body, headers=headers or {})
        r = conn.getresponse()
        daten = r.read()
        return r.status, daten, r.will_close

    @staticmethod
    def _json(daten):
        if not daten:
            return None
        try:
            return json.loads(daten.decode("utf-8", "replace"))
        except ValueError:
            return None

    # ------------------------------------------------------------------
    def get(self, pfad):
        """GET auf Port 9443. Liefert (status, json). Netzwerkfehler -> K40Fehler(status=None)."""
        if not self.host:
            raise K40Fehler("Keine Gateway-Adresse eingestellt")
        if not pfad.startswith("/"):
            pfad = "/" + pfad
        kopf = {"Accept": "application/json", "Connection": "keep-alive"}
        if self.token:
            kopf["Authorization"] = "Bearer " + self.token
        with self._lock:
            t0 = time.time()
            for versuch in (1, 2):
                try:
                    if self._conn is None:
                        self._conn = self._neue_verbindung(self.daten_port)
                    status, daten, schliessen = self._anfrage(self._conn, "GET", pfad, headers=kopf)
                    if schliessen:
                        self._schliessen()
                    self.anfragen += 1
                    self.letzte_dauer_ms = int((time.time() - t0) * 1000)
                    return status, self._json(daten)
                except ssl.SSLError as e:
                    self._schliessen()
                    if self.tls and not self.kompatibel:
                        # einmalig auf den kompatiblen TLS-Modus umschalten
                        self.kompatibel = True
                        continue
                    raise K40Fehler(f"TLS-Fehler: {e}") from e
                except (http.client.RemoteDisconnected, http.client.CannotSendRequest,
                        http.client.ResponseNotReady, http.client.BadStatusLine,
                        ConnectionResetError, BrokenPipeError, ConnectionAbortedError) as e:
                    # Gateway hat eine offene Verbindung geschlossen -> einmal neu verbinden
                    self._schliessen()
                    if versuch == 2:
                        raise K40Fehler(f"Verbindung abgebrochen: {e.__class__.__name__}") from e
                except socket.timeout as e:
                    self._schliessen()
                    raise K40Fehler("Zeitüberschreitung – Gateway antwortet nicht") from e
                except OSError as e:
                    self._schliessen()
                    raise K40Fehler(f"Gateway nicht erreichbar ({e.strerror or e})") from e
            raise K40Fehler("Verbindung fehlgeschlagen")

    # ------------------------------------------------------------------
    def _auth(self, methode, pfad, formular=None, mit_token=False):
        if not self.host:
            raise K40Fehler("Keine Gateway-Adresse eingestellt")
        kopf = {"Accept": "application/json"}
        body = None
        if formular is not None:
            body = urlencode(formular)
            kopf["Content-Type"] = "application/x-www-form-urlencoded"
        if mit_token:
            if not self.token:
                raise K40Fehler("Kein Token vorhanden")
            kopf["Authorization"] = "Bearer " + self.token
        for versuch in (1, 2):
            conn = self._neue_verbindung(self.auth_port, timeout=max(self.timeout, 15))
            try:
                status, daten, _ = self._anfrage(conn, methode, pfad, body=body, headers=kopf)
                return status, self._json(daten), daten
            except ssl.SSLError as e:
                if self.tls and not self.kompatibel and versuch == 1:
                    self.kompatibel = True
                    continue
                raise K40Fehler(f"TLS-Fehler: {e}") from e
            except socket.timeout as e:
                raise K40Fehler(f"Zeitüberschreitung (Port {self.auth_port})") from e
            except OSError as e:
                raise K40Fehler(f"Gateway nicht erreichbar auf Port {self.auth_port} ({e.strerror or e})") from e
            finally:
                try:
                    conn.close()
                except Exception:  # noqa: BLE001
                    pass
        raise K40Fehler("Verbindung fehlgeschlagen")

    def token_anfordern(self, login, passwort, client_name):
        """Legt ein neues Zugangstoken an (vorher Tasten WLAN + Wireless 1 s drücken)."""
        formular = {"grant_type": "password", "username": (login or "").strip(),
                    "password": passwort_bereinigen(passwort), "client_name": (client_name or "").strip()}
        status, j, roh = self._auth("POST", "/auth/token", formular=formular)
        if status == 200 and isinstance(j, dict) and j.get("access_token"):
            return j
        text = HTTP_TEXT.get(status) or f"Unerwartete Antwort HTTP {status}"
        detail = ""
        if isinstance(j, dict):
            detail = str(j.get("error_description") or j.get("error") or "")
        elif roh:
            detail = roh[:120].decode("utf-8", "replace")
        raise K40Fehler(text + (f" [{detail}]" if detail and detail not in text else ""), status)

    def tokens_auflisten(self):
        status, j, _ = self._auth("GET", "/auth/token", mit_token=True)
        if status != 200:
            raise K40Fehler(HTTP_TEXT.get(status) or f"HTTP {status}", status)
        roh = j if isinstance(j, list) else (j.get("tokens", []) if isinstance(j, dict) else [])
        out = []
        for t in roh if isinstance(roh, list) else []:
            if not isinstance(t, dict):
                continue
            tid = t.get("token_id", t.get("id"))
            if tid is None:
                continue
            try:
                erstellt = int(float(t.get("created_at") or 0))
            except (TypeError, ValueError):
                erstellt = 0
            out.append({"token_id": str(tid), "client_name": str(t.get("client_name") or "?"),
                        "erstellt": erstellt, "usage_type": str(t.get("usage_type") or "private")})
        return out

    def token_widerrufen(self, token_id, usage_type="private"):
        status, j, _ = self._auth("POST", "/auth/revoke",
                                  formular={"token_id": str(token_id), "usage_type": usage_type or "private"},
                                  mit_token=True)
        if status in (200, 204):
            return True
        raise K40Fehler(HTTP_TEXT.get(status) or f"HTTP {status}", status)


# ----------------------------------------------------------------------
# Gateway im Netzwerk suchen (mDNS-Dienst "_hvac-open-api._tcp.local.")
# ----------------------------------------------------------------------
def _dns_name(buf, pos, tiefe=0):
    teile = []
    sprung_ende = None
    while True:
        if pos >= len(buf) or tiefe > 20:
            raise ValueError("ungültiger Name")
        n = buf[pos]
        if n == 0:
            pos += 1
            break
        if n & 0xC0 == 0xC0:
            ziel = ((n & 0x3F) << 8) | buf[pos + 1]
            if sprung_ende is None:
                sprung_ende = pos + 2
            pos = ziel
            tiefe += 1
            continue
        teile.append(buf[pos + 1:pos + 1 + n].decode("utf-8", "replace"))
        pos += 1 + n
    return ".".join(teile), (sprung_ende if sprung_ende is not None else pos)


def _mdns_antwort_lesen(buf):
    """Liefert (ptr_namen, a_adressen, srv) aus einem DNS-Paket."""
    ptr, a, srv = [], [], []
    if len(buf) < 12:
        return ptr, a, srv
    _id, _flags, qd, an, ns, ar = struct.unpack(">HHHHHH", buf[:12])
    pos = 12
    for _ in range(qd):
        _, pos = _dns_name(buf, pos)
        pos += 4
    for _ in range(an + ns + ar):
        name, pos = _dns_name(buf, pos)
        typ, _kl, _ttl, rdlen = struct.unpack(">HHIH", buf[pos:pos + 10])
        pos += 10
        rd = pos
        if typ == 12:      # PTR
            ziel, _ = _dns_name(buf, rd)
            ptr.append((name, ziel))
        elif typ == 1 and rdlen == 4:   # A
            a.append((name, socket.inet_ntoa(buf[rd:rd + 4])))
        elif typ == 33:    # SRV
            _prio, _gew, port = struct.unpack(">HHH", buf[rd:rd + 6])
            ziel, _ = _dns_name(buf, rd + 6)
            srv.append((name, ziel, port))
        pos = rd + rdlen
    return ptr, a, srv


def gateways_suchen(dauer=3.0):
    """Sucht Gateways per mDNS. Liefert Liste {ip, name}. Fehler werden still ignoriert."""
    frage = struct.pack(">HHHHHH", 0, 0, 1, 0, 0, 0)
    for teil in MDNS_DIENST.split("."):
        b = teil.encode()
        frage += bytes([len(b)]) + b
    frage += b"\x00" + struct.pack(">HH", 12, 0x8001)   # PTR, IN + "unicast response"
    gefunden = {}
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    except OSError:
        return []
    try:
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
        s.bind(("", 0))
        s.settimeout(0.3)
        ende = time.time() + dauer
        naechste = 0.0
        while time.time() < ende:
            if time.time() >= naechste:
                try:
                    s.sendto(frage, ("224.0.0.251", 5353))
                except OSError:
                    pass
                naechste = time.time() + 1.0
            try:
                daten, (ip, _p) = s.recvfrom(9000)
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                ptr, a, srv = _mdns_antwort_lesen(daten)
            except (ValueError, struct.error, IndexError):
                continue
            passt = any(n.rstrip(".").lower() == MDNS_DIENST for n, _ in ptr) or \
                any(MDNS_DIENST in n.lower() for n, _, _ in srv)
            if not passt:
                continue
            name = ""
            for _n, ziel in ptr:
                name = ziel.split("." + "_hvac")[0]
            adr = [x for _n, x in a] or [ip]
            for x in adr:
                gefunden.setdefault(x, {"ip": x, "name": name})
    finally:
        s.close()
    return sorted(gefunden.values(), key=lambda g: g["ip"])
