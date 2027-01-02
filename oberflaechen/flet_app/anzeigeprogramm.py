# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Anzeigeprogramm: holt einmal das Programm, mit dem Flet sein Fenster zeichnet, und prüft es vor dem Auspacken."""
import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

import flet_desktop


class Anzeigeprogramm:
    """Flet lädt die Datei sonst selbst, aber ohne eine Prüfsumme zu vergleichen."""
    VERSION = "1.2.3"
    QUELLE = f"https://github.com/flet-dev/flet/releases/download/v{VERSION}/"
    # SHA-256 der Dateien, veröffentlicht von GitHub zu dieser Version
    PRUEFSUMMEN = {
        "flet-macos.tar.gz": "f9feb1874081f67fd31a5de7b1f12f98dabe217752160e66b96111fc11058eee",
        "flet-windows.zip": "ab02df21099f25d16026d29c6cd9a57660570270a0d4bcc5d41c2a174f2d7331",
        "flet-linux-debian12-light-amd64.tar.gz": "83ed6be9127bd2b05d56d61dc32a9235ab6e6e74d0ee7598db6b4ed662f7640c",
        "flet-linux-debian12-light-arm64.tar.gz": "9c1db1eb87cb5b64796294a3cb44e31da7541523520f3c48e4801d19adadb7ef",
        "flet-linux-ubuntu20.04-light-amd64.tar.gz": "a66b2092328412189b470c41310244e242155e6134c18f8eaf574920511ed544",
        "flet-linux-ubuntu22.04-light-amd64.tar.gz": "439b67380029d501a0894f1aab4e7a2847bff3a32005cb8e78b6ddcf43c9b282",
        "flet-linux-ubuntu22.04-light-arm64.tar.gz": "70ece65c26f38ded995dadb83bd835a77757943fc87ff985e42c070c51053087",
        "flet-linux-ubuntu24.04-light-amd64.tar.gz": "eaf64365c3ddb39929b10296309e06b66f2e3bcfa72b3874bf772b0f297155da",
        "flet-linux-ubuntu24.04-light-arm64.tar.gz": "ededc4d1ae66f430a12f06512736937e8260288d006c0f08b1ea4f2f0c08c095"}
    LAGER = Path.home() / ".flet" / "client"         # Dort sucht Flet selbst
    BLOCK, FRIST = 1 << 20, 30                       # Byte je Schritt, s ohne Antwort

    def __init__(self, datei=None, quelle=None, lager=None, sagen=print):
        """Die Angaben sind nur für Tests nötig. `sagen` zeigt dem Nutzer einen Satz."""
        self._datei = datei or flet_desktop.get_artifact_filename()
        self._quelle, self._lager, self._sagen = quelle or self.QUELLE, lager or self.LAGER, sagen

    @property
    def vorhanden(self):
        """Liegt das Programm schon ausgepackt auf diesem Computer?"""
        return any(self._lager.glob(f"flet-desktop-*-{self.VERSION}"))

    def bereitstellen(self):
        """Sorgt dafür, dass Flet starten kann. Lädt nur beim ersten Mal etwas aus dem Internet."""
        if self.vorhanden:
            return
        with tempfile.TemporaryDirectory() as ordner:
            archiv = Path(ordner) / self._datei
            self.laden(archiv)
            os.environ["FLET_CLIENT_URL"] = archiv.as_uri()
            try:
                flet_desktop.ensure_client_cached()  # Flet packt nur noch aus
            finally:
                del os.environ["FLET_CLIENT_URL"]

    def laden(self, ziel):
        """Lädt das Archiv und vergleicht die Prüfsumme. Bei einer Abweichung wird nichts benutzt."""
        erwartet = self.PRUEFSUMMEN.get(self._datei)
        if erwartet is None:
            raise SystemExit(f"Für dieses Betriebssystem gibt es keine geprüfte Datei ({self._datei}).")
        self._sagen(f"Erster Start mit Flet: Das Anzeigeprogramm wird einmal geladen.\n"
                    f"Von: {self._quelle}{self._datei}\nNach: {self._lager}")
        summe = hashlib.sha256()
        try:
            with urllib.request.urlopen(self._quelle + self._datei, timeout=self.FRIST) as antwort, open(ziel, "wb") as datei:
                while block := antwort.read(self.BLOCK):
                    summe.update(block)
                    datei.write(block)
        except OSError as e:
            raise SystemExit(f"Das Anzeigeprogramm ließ sich nicht laden: {e}\n"
                             "Bitte die Internetverbindung prüfen oder eine andere Oberfläche wählen.") from e
        if summe.hexdigest() != erwartet:
            raise SystemExit("Die geladene Datei ist verändert oder beschädigt. Sie wird nicht benutzt.")
        self._sagen("Geladen und geprüft.")
