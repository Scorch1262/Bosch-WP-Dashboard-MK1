"""Energie-Auswertung: Tages-, Monats- und Stundenwerte, Arbeitszahlen (COP/JAZ).

Quelle 1 – Aufzeichnungen des Gateways (/recordings/heatSources/emon/...):
  sampleRate=PT1H (Stunden), P1D (Tage), P1M (Monate); Werte als Summen in kWh.
Quelle 2 – eigene Tageszähler: Stand der Energiezähler (/heatSources/emon/totalConsumption)
  zu Beginn jedes Tages. Wird genutzt, wenn das Gateway keine Aufzeichnungen liefert.
"""

import calendar
import datetime as dt
import json
import os
import threading

# (bereich, teil) -> Schlüssel
REIHEN = [
    ("total", "outputProduced", "waerme"),
    ("total", "electricity", "strom"),
    ("total", "compressor", "verdichter"),
    ("total", "eheater", "heizstab"),
    ("ch", "outputProduced", "heizen_waerme"),
    ("ch", "electricity", "heizen_strom"),
    ("dhw", "outputProduced", "ww_waerme"),
    ("dhw", "electricity", "ww_strom"),
]
STUNDEN_REIHEN = ("waerme", "strom")
ZAEHLER_PFAD = "/heatSources/emon/totalConsumption"


def cop(waerme, strom):
    if waerme is None or strom is None or strom <= 0.05 or waerme < 0:
        return None
    return round(waerme / strom, 2)


def _monat_plus(jahr, monat, n):
    m = monat - 1 + n
    return jahr + m // 12, m % 12 + 1


def reihe_auswerten(antwort, rate):
    """Aus einer Aufzeichnungs-Antwort die Reihe zur Abtastrate holen -> Liste (schluessel, y)."""
    if not isinstance(antwort, dict):
        return []
    gruppen = [g for g in (antwort.get("values") or []) if isinstance(g, dict)]
    g = next((x for x in gruppen if x.get("sampleRate") == rate), None)
    if g is None:
        return []
    start = str(g.get("startTime") or "").replace("Z", "+00:00")
    rec = g.get("recording") or []
    out = []
    try:
        if rate == "PT1H":
            t0 = dt.datetime.fromisoformat(start)
            for i, p in enumerate(rec):
                t = (t0 + dt.timedelta(hours=i)).astimezone()
                out.append((t.strftime("%Y-%m-%d %H"), _y(p)))
        elif rate == "P1D":
            d0 = dt.date.fromisoformat(start[:10])
            for i, p in enumerate(rec):
                out.append(((d0 + dt.timedelta(days=i)).isoformat(), _y(p)))
        elif rate == "P1M":
            j, m = int(start[:4]), int(start[5:7])
            for i, p in enumerate(rec):
                jj, mm = _monat_plus(j, m, i)
                out.append((f"{jj:04d}-{mm:02d}", _y(p)))
    except (ValueError, TypeError):
        return []
    return out


def _y(p):
    if not isinstance(p, dict):
        return None
    y = p.get("y")
    if isinstance(y, bool) or not isinstance(y, (int, float)):
        return None
    if p.get("c") == 0:
        return None
    return round(float(y), 3)


class Energie:
    def __init__(self, pfad_zaehler, log):
        self.pfad = pfad_zaehler
        self.log = log
        self.lock = threading.Lock()
        self.reihen = {}          # schluessel -> {"P1D": {datum: y}, "P1M": {...}, "PT1H": {...}}
        self.gateway_ok = None    # None = unbekannt, True/False
        self.letzte = 0
        self.fehler = ""
        self.fehlend = set()      # Pfade, die 404/400 liefern
        self.tage = {}            # eigene Tageszähler: datum -> {teil: kWh}
        self.aktuell = {}         # aktueller Zählerstand {teil: kWh}
        self._laden()

    # ---------------------------------------------------------------- Dateien
    def _laden(self):
        try:
            with open(self.pfad, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d.get("tage"), dict):
                self.tage = {k: v for k, v in d["tage"].items() if isinstance(v, dict)}
        except (OSError, ValueError, AttributeError):
            self.tage = {}

    def speichern(self):
        with self.lock:
            daten = {"tage": dict(sorted(self.tage.items())[-430:])}
        try:
            tmp = self.pfad + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(daten, f, ensure_ascii=False)
            os.replace(tmp, self.pfad)
        except OSError as e:
            self.log(f"Tageszähler konnten nicht gespeichert werden: {e}")

    # ---------------------------------------------------------------- eigene Zähler
    def zaehler_merken(self, teile, heute=None):
        """teile: {"outputProduced": kWh, "electricity": kWh, ...} vom Gesamtzähler."""
        heute = heute or dt.date.today().isoformat()
        geaendert = False
        with self.lock:
            self.aktuell = dict(teile)
            if heute not in self.tage:
                self.tage[heute] = dict(teile)
                geaendert = True
        if geaendert:
            self.speichern()

    def _eigene_tage(self):
        """Tagesverbrauch aus den eigenen Zählerständen."""
        with self.lock:
            tage = sorted(self.tage.items())
            aktuell = dict(self.aktuell)
        out = {}
        for i, (datum, stand) in enumerate(tage):
            ende = tage[i + 1][1] if i + 1 < len(tage) else aktuell
            if not ende:
                continue
            w = {}
            for teil, schl in (("outputProduced", "waerme"), ("electricity", "strom"),
                               ("compressor", "verdichter"), ("eheater", "heizstab")):
                a, b = stand.get(teil), ende.get(teil)
                if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b >= a:
                    w[schl] = round(b - a, 3)
            if w:
                out[datum] = w
        return out

    # ---------------------------------------------------------------- Gateway-Aufzeichnungen
    def aktualisieren(self, hole, heute=None):
        """hole(pfad) -> (status, json). Fragt alle Reihen ab. Liefert Anzahl erfolgreicher Reihen."""
        heute = heute or dt.date.today()
        tag_start = (heute - dt.timedelta(days=30)).isoformat()
        j, m = _monat_plus(heute.year, heute.month, -12)
        monat_start = f"{j:04d}-{m:02d}-01"
        std_start = (heute - dt.timedelta(days=1)).isoformat()
        ok = 0
        neu = {}
        for bereich, teil, schl in REIHEN:
            basis = f"/recordings/heatSources/emon/{bereich}/{teil}"
            if basis in self.fehlend:
                continue
            raten = [("P1D", tag_start), ("P1M", monat_start)]
            if schl in STUNDEN_REIHEN:
                raten.append(("PT1H", std_start))
            eintrag = {}
            for rate, start in raten:
                status, antwort = hole(f"{basis}?sampleRate={rate}&startDate={start}")
                if status in (400, 404):
                    if rate == "P1D":
                        self.fehlend.add(basis)
                        break
                    continue
                if status != 200:
                    continue
                werte = reihe_auswerten(antwort, rate)
                if werte:
                    eintrag[rate] = dict(werte)
            if eintrag:
                neu[schl] = eintrag
                ok += 1
        with self.lock:
            if neu:
                self.reihen.update(neu)
            self.gateway_ok = ok > 0
            self.letzte = dt.datetime.now().timestamp()
        return ok

    # ---------------------------------------------------------------- Auswertung
    def auswertung(self, heute=None):
        heute = heute or dt.date.today()
        with self.lock:
            reihen = {k: {r: dict(v) for r, v in d.items()} for k, d in self.reihen.items()}
            gw = bool(self.gateway_ok) and "waerme" in reihen and "strom" in reihen
        quelle = "gateway" if gw else "zaehler"
        tage, monate, stunden = [], [], []
        if gw:
            alle_tage = sorted(set().union(*[set(d.get("P1D", {})) for d in reihen.values()]))
            for datum in alle_tage[-31:]:
                z = {"datum": datum}
                for schl, d in reihen.items():
                    z[schl] = d.get("P1D", {}).get(datum)
                z["cop"] = cop(z.get("waerme"), z.get("strom"))
                tage.append(z)
            alle_monate = sorted(set().union(*[set(d.get("P1M", {})) for d in reihen.values()]))
            for monat in alle_monate[-13:]:
                z = {"monat": monat}
                for schl, d in reihen.items():
                    z[schl] = d.get("P1M", {}).get(monat)
                z["cop"] = cop(z.get("waerme"), z.get("strom"))
                monate.append(z)
            alle_std = sorted(set(reihen.get("waerme", {}).get("PT1H", {})) |
                              set(reihen.get("strom", {}).get("PT1H", {})))
            for s in alle_std[-48:]:
                w = reihen.get("waerme", {}).get("PT1H", {}).get(s)
                e = reihen.get("strom", {}).get("PT1H", {}).get(s)
                stunden.append({"stunde": s, "waerme": w, "strom": e})
        else:
            eigene = self._eigene_tage()
            for datum in sorted(eigene)[-31:]:
                z = dict(eigene[datum])
                z["datum"] = datum
                z["cop"] = cop(z.get("waerme"), z.get("strom"))
                tage.append(z)
            proMonat = {}
            for datum, w in eigene.items():
                mm = datum[:7]
                acc = proMonat.setdefault(mm, {})
                for k, v in w.items():
                    acc[k] = round(acc.get(k, 0.0) + v, 3)
            for mm in sorted(proMonat)[-13:]:
                z = dict(proMonat[mm])
                z["monat"] = mm
                z["cop"] = cop(z.get("waerme"), z.get("strom"))
                monate.append(z)

        def tag(d):
            return next((x for x in tage if x["datum"] == d), {})

        def monat(m):
            return next((x for x in monate if x["monat"] == m), {})

        h = tag(heute.isoformat())
        g = tag((heute - dt.timedelta(days=1)).isoformat())
        dm = monat(heute.strftime("%Y-%m"))
        vj, vm = _monat_plus(heute.year, heute.month, -1)
        vmo = monat(f"{vj:04d}-{vm:02d}")
        # Jahresarbeitszahl: letzte 12 vollständige Monate (ohne den laufenden)
        voll = [x for x in monate if x["monat"] < heute.strftime("%Y-%m")][-12:]
        jw = sum(x.get("waerme") or 0 for x in voll)
        js = sum(x.get("strom") or 0 for x in voll)
        # Tage im laufenden Monat für Hochrechnung
        tage_monat = calendar.monthrange(heute.year, heute.month)[1]
        summen = {
            "heute": {"waerme": h.get("waerme"), "strom": h.get("strom"), "cop": h.get("cop")},
            "gestern": {"waerme": g.get("waerme"), "strom": g.get("strom"), "cop": g.get("cop")},
            "monat": {"waerme": dm.get("waerme"), "strom": dm.get("strom"), "cop": dm.get("cop"),
                      "tage_im_monat": tage_monat},
            "vormonat": {"waerme": vmo.get("waerme"), "strom": vmo.get("strom"), "cop": vmo.get("cop")},
            "jahr": {"waerme": round(jw, 1) if voll else None, "strom": round(js, 1) if voll else None,
                     "cop": cop(jw, js) if voll else None, "monate": len(voll)},
        }
        return {"quelle": quelle, "tage": tage, "monate": monate, "stunden": stunden, "summen": summen,
                "letzte": self.letzte, "gateway_ok": self.gateway_ok}
