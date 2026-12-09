"""Tests der Konfigurationsprüfung (inkl. MQTT-Auswahl je Wert)."""

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import app  # noqa: E402


class Konfig(unittest.TestCase):
    def test_standard_ist_gueltig(self):
        ok, err, _ = app.validate(copy.deepcopy(app.DEFAULT_CONFIG))
        self.assertTrue(ok, err)

    def test_auswahl_wird_bereinigt(self):
        c = copy.deepcopy(app.DEFAULT_CONFIG)
        c["mqtt"]["ausgeschlossen"] = ["/b", "/a", "/b"]
        ok, err, out = app.validate(c)
        self.assertTrue(ok, err)
        self.assertEqual(out["mqtt"]["ausgeschlossen"], ["/a", "/b"])

    def test_auswahl_ungueltig(self):
        for falsch in ("x", [1, 2], [""], ["x" * 301], None):
            c = copy.deepcopy(app.DEFAULT_CONFIG)
            c["mqtt"]["ausgeschlossen"] = falsch
            ok, err, out = app.validate(c)
            self.assertFalse(ok, falsch)
            self.assertIn("Auswahl", err)
            self.assertEqual(out["mqtt"]["ausgeschlossen"], [])

    def test_lesbare_fehlermeldung(self):
        c = copy.deepcopy(app.DEFAULT_CONFIG)
        c["gateway"]["intervall_s"] = 2
        ok, err, _ = app.validate(c)
        self.assertFalse(ok)
        self.assertIn("Intervall ungültig (erlaubt 5–3600)", err)

    def test_auswahl_aendert_sich_nicht_ueber_einstellungen(self):
        self.assertNotIn(("mqtt", "ausgeschlossen"), app.WEB_FELDER)


if __name__ == "__main__":
    unittest.main()
