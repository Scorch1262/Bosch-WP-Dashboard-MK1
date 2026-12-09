"""Wandelt Antworten der K 40 RF Local API in flache Einzelwerte um.

Jeder Einzelwert ist ein dict:
  id     eindeutiger Schlüssel (Ressourcenpfad, bei Teilwerten "pfad#teil")
  label  Bezeichnung (deutsch)
  gruppe Gruppe für die Anzeige
  topic  MQTT-Topic (ohne Basis-Topic)
  v      Wert für MQTT/Automationen (Zahl oder Rohtext der API), None = kein gültiger Wert
  t      Anzeigetext (übersetzter Zustand, Sonderzustand) oder None
  u      Einheit
  d      Nachkommastellen
"""

import base64
import json

from .katalog import ENUMS, EMON_TEILE, einheit

# Sonderzustände von Messwerten laut API ("state": [{"open": -32768}, {"short": 32768}])
SONDER_TEXT = {"open": "Fühler offen", "short": "Kurzschluss", "OFF_HEAT": "aus (Heizen)",
               "OFF_COOL": "aus (Kühlen)", "invalid": "ungültig", "notAvailable": "nicht verfügbar"}
MESS_EINHEITEN = {"°C", "K", "W", "kW", "%", "bar", "l/h", "l/min", "U/min"}


def _zahl(x):
    if isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return x
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _zustaende(j):
    """'state' kann eine Liste von Objekten oder ein einzelnes Objekt sein -> {code: name}."""
    st = j.get("state")
    eintraege = st if isinstance(st, list) else [st]
    out = {}
    for e in eintraege:
        if isinstance(e, dict):
            for name, code in e.items():
                z = _zahl(code)
                if z is not None:
                    out[z] = str(name)
    return out


def _b64_text(s, utf16=True):
    try:
        roh = base64.b64decode(s, validate=False)
    except (ValueError, TypeError):
        return s
    for kod in (("utf-16-be", "utf-8") if utf16 else ("utf-8", "utf-16-be")):
        try:
            t = roh.decode(kod).replace("\x00", "").strip()
            if t and t.isprintable():
                return t
        except UnicodeDecodeError:
            continue
    return s


def _basis(e, wert, text=None, u="", d=None, suffix_id="", suffix_label="", suffix_topic=""):
    return {"id": e.pfad + suffix_id, "label": e.label + suffix_label, "gruppe": e.gruppe,
            "topic": e.topic + suffix_topic, "v": wert, "t": text, "u": u,
            "d": e.dez if d is None else d, "pfad": e.pfad, "stufe": e.stufe}


def _uebersetzen(e, v):
    if e.enum and isinstance(v, str):
        return ENUMS.get(e.enum, {}).get(v)
    return None


def umwandeln(e, j):
    """e: katalog.Eintrag, j: JSON-Antwort. Liefert Liste von Einzelwerten (evtl. leer)."""
    if not isinstance(j, dict):
        return []
    typ = j.get("type")

    # ---------------------------------------------------------- Zahlen
    if typ in ("floatValue", "integerValue"):
        v = _zahl(j.get("value"))
        u = einheit(j.get("unitOfMeasure"))
        text = None
        zust = _zustaende(j)
        if v is not None and v in zust:
            name = zust[v]
            text = SONDER_TEXT.get(name, name)
            if u:                       # Messwert mit Sonderzustand -> kein Messwert
                v = None
        if v is not None and u in MESS_EINHEITEN and abs(v) >= 3276.7:
            v, text = None, "kein Messwert"
        if v is not None and u == "%" and v == 255 and "umidity" in e.pfad:
            v, text = None, "kein Fühler"
        # Laufzeiten in Sekunden -> Stunden
        if v is not None and u == "s" and "workingTime" in e.pfad:
            v, u = round(v / 3600.0, 1), "h"
        if isinstance(v, float) and v.is_integer() and typ == "integerValue":
            v = int(v)
        return [_basis(e, v, text, u)]

    # ---------------------------------------------------------- Text
    if typ == "stringValue" or (typ is None and "value" in j and not isinstance(j.get("value"), (dict, list))):
        v = j.get("value")
        if isinstance(v, bool):
            v = "ja" if v else "nein"
        if v is None:
            return []
        v = str(v)
        cfg = j.get("valueConfig") or j.get("stringConfig")
        if isinstance(cfg, dict) and str(cfg.get("codingType", "")).lower() == "base64":
            v = _b64_text(v, utf16=str(cfg.get("charset", "")).upper().startswith("UTF16"))
        return [_basis(e, v, _uebersetzen(e, v), einheit(j.get("unitOfMeasure")) if j.get("unitOfMeasure") else "")]

    # ---------------------------------------------------------- Liste von Texten
    if typ == "arrayData":
        vals = [str(x) for x in (j.get("values") or [])]
        uebers = ENUMS.get(e.enum, {}) if e.enum else {}
        texte = []
        for x in vals:
            t = uebers.get(x, x)
            if t and t not in texte:
                texte.append(t)
        return [_basis(e, ",".join(vals), ", ".join(texte) if texte else (uebers.get("", "keine")))]

    # ---------------------------------------------------------- Energiezähler & Co.
    if typ == "emonValue":
        u = einheit(j.get("unit") or j.get("unitOfMeasure"))
        out = []
        for teil in j.get("values") or []:
            if not isinstance(teil, dict):
                continue
            for k, roh in teil.items():
                v = _zahl(roh)
                uu = u
                if v is not None and uu in ("s",) and "workingTime" in e.pfad:
                    v, uu = round(v / 3600.0, 1), "h"
                lab, tk = EMON_TEILE.get(k, (k, "".join(c if c.isalnum() else "_" for c in k)))
                if uu == "kWh":
                    tk += "_kwh"
                elif uu == "h":
                    tk += "_h"
                out.append(_basis(e, v, None, uu, suffix_id="#" + k, suffix_label=" – " + lab,
                                  suffix_topic="/" + tk))
        return out

    # ---------------------------------------------------------- Meldungen
    if typ == "errorList":
        liste = [m for m in (j.get("values") or []) if isinstance(m, dict)]
        codes = []
        for m in liste:
            dcd, ccd = str(m.get("dcd", "")).strip(), m.get("ccd", "")
            codes.append(f"{dcd}/{ccd}" if dcd else str(ccd))
        a = _basis(e, len(liste), None, "", 0, suffix_id="#anzahl", suffix_label=" – Anzahl",
                   suffix_topic="/anzahl")
        b = _basis(e, ", ".join(codes), ", ".join(codes) if codes else "keine", "", 0, suffix_id="#codes",
                   suffix_label=" – aktiv (Anzeige-/Ursachencode)", suffix_topic="/aktiv")
        b["x"] = liste
        return [a, b]

    # ---------------------------------------------------------- Fehler von Funkgeräten
    if typ == "deviceErrors":
        aktiv = [str(m.get("errorType")) for m in (j.get("values") or [])
                 if isinstance(m, dict) and m.get("value") == "active"]
        return [_basis(e, ", ".join(aktiv), ", ".join(aktiv) if aktiv else "keine", "", 0)]

    # ---------------------------------------------------------- Module der Anlage
    if typ == "systeminfo":
        out = []
        module = []
        for m in j.get("values") or []:
            if not isinstance(m, dict):
                continue
            ident = str(m.get("ModuleHwIdentStr") or "").strip() or ("ID" + str(m.get("Id", "?")))
            name = str(m.get("ProductName") or "").strip()
            ver = str(m.get("Ver") or "").strip()
            module.append({"ident": ident, "name": name, "version": ver,
                           "seriennummer": str(m.get("ProductSerialNumber") or m.get("ModuleSerialNumber") or "")})
            key = "".join(c if c.isalnum() else "_" for c in ident.lower())
            out.append(_basis(e, (name + " · " if name else "") + "SW " + ver, None, "", 0,
                              suffix_id="#" + key, suffix_label=" – " + ident, suffix_topic="/" + key))
        if out:
            out[0]["x"] = module
        return out

    # ---------------------------------------------------------- Update-Status
    if typ == "updateStatus":
        val = j.get("value") if isinstance(j.get("value"), dict) else {}
        st = val.get("status") if isinstance(val.get("status"), dict) else {}
        v = st.get("value")
        if v is None:
            return []
        pr = val.get("progress") if isinstance(val.get("progress"), dict) else {}
        text = ENUMS["update"].get(v, v)
        if v in ("run", "download", "in_progress") and pr.get("percent") is not None:
            text += f" ({pr.get('percent')} %)"
        return [_basis(e, str(v), text, "", 0)]

    # ---------------------------------------------------------- WLAN-Name
    if typ == "apList":
        vals = [x for x in (j.get("values") or []) if isinstance(x, dict)]
        if not vals:
            return []
        ssid = _b64_text(str(vals[0].get("ssid", "")), utf16=False)
        return [_basis(e, ssid, None, "", 0)]

    return []


def anzeige(w):
    """Kurzer Anzeigetext für Protokoll/Tests."""
    if w.get("t") is not None:
        return w["t"]
    v = w.get("v")
    if v is None:
        return "–"
    if isinstance(v, float):
        return f"{v:.{w.get('d', 1)}f} {w.get('u', '')}".strip()
    return f"{v} {w.get('u', '')}".strip()


def json_kurz(x, n=200):
    try:
        s = json.dumps(x, ensure_ascii=False)
    except (TypeError, ValueError):
        s = str(x)
    return s if len(s) <= n else s[:n] + "…"
