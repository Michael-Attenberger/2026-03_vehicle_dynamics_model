# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""Export: Messwerte, Bilder und Videos speichern."""
import logging

from ausgabe import CsvSchreiber, Ergebnisordner


class Export:
    """Schreibt Messwerte selbst. Bilder und Videos zeichnet eine `Aufnahme`, deshalb stört das Fenster nicht."""
    VORAUS = 4                   # so viele Videobilder dürfen gleichzeitig unterwegs sein
    LEER, BILD, VIDEO, ABSCHLUSS = range(4)

    def __init__(self, fahrten, wiedergabe, aufnahme, ordner, melden, geaendert):
        self._fahrten, self._wiedergabe, self._aufnahme = fahrten, wiedergabe, aufnahme
        self._ordner, self._csv = Ergebnisordner(ordner), CsvSchreiber()
        self._melden, self._geaendert = melden, geaendert
        self._was = self.LEER
        self._pfad = None
        self._nummer = self._bilder = 0
        self._zeit_davor = 0.0

    # --- Stand ---
    @property
    def laeuft(self):
        return self._was != self.LEER

    @property
    def video(self):
        """Wird gerade ein Video geschrieben?"""
        return self._was in (self.VIDEO, self.ABSCHLUSS)

    @property
    def anteil(self):
        """Fortschritt des Videos von 0 bis 1."""
        return self._nummer / max(1, self._bilder) if self.video else 0.0

    @property
    def ordner(self):
        return self._ordner.pfad

    def setzeOrdner(self, pfad):
        self._ordner = Ergebnisordner(pfad)
        self._geaendert.ausloesen("export")

    def ordnerOeffnen(self):
        """Zeigt den Ordner im Dateifenster des Betriebssystems."""
        try:
            self._ordner.oeffnen()
        except OSError as e:
            self._melden(f"Der Ordner ist nicht erreichbar: {e.strerror}", True)

    # --- Starten ---
    def _bereit(self, aufnahme=True):
        if self._fahrten.a is None or self._wiedergabe.live or self._fahrten.rechnet or self.laeuft:
            self._melden("Bitte erst eine Fahrt berechnen und warten, bis alles fertig ist.", True)
            return False
        if aufnahme and self._aufnahme is None:
            self._melden("Bilder und Videos sind in dieser Umgebung nicht verfügbar.", True)
            return False
        return True

    def _fehler(self, e):
        logging.getLogger(__name__).warning("Speichern fehlgeschlagen: %s", e.strerror)
        self._melden(f"Speichern nicht möglich: {e.strerror}. Bitte den Ordner prüfen: {self.ordner}", True)

    def _neuer_pfad(self, endung, zusatz=""):
        pfad = self._ordner.freier_pfad(self._fahrten.a.auftrag, (endung,), zusatz)
        return self._ordner.mit_endung(pfad, endung)

    def _beginne(self, was, pfad):
        self._was, self._pfad = was, pfad
        self._geaendert.ausloesen("export")
        self._geaendert.ausloesen("ablauf")

    def messwerteSpeichern(self):
        """CSV und JSON nebeneinander, bei zwei Fahrten zweimal."""
        if not self._bereit(aufnahme=False):
            return
        fahrten = [(self._fahrten.a, "")] if self._fahrten.b is None else [(self._fahrten.a, "_A"), (self._fahrten.b, "_B")]
        namen = []
        try:
            for lauf, zusatz in fahrten:
                pfad = self._ordner.freier_pfad(lauf.auftrag, (".csv", ".json"), zusatz)
                ziel = self._ordner.mit_endung(pfad, ".csv")
                self._csv.schreiben(ziel, lauf.aufzeichnung)
                self._ordner.schreibe_auftrag(pfad, lauf.auftrag)
                namen.append(ziel.name)
        except OSError as e:
            self._fehler(e)
            return
        self._melden("Gespeichert: " + " und ".join(namen) + ", dazu die Einstellungen als JSON.")

    def bildSpeichern(self, was="Ansicht", groessen=()):
        """was: "Ansicht" oder "Diagramme". Für Diagramme nennt `groessen` die gezeigten Messgrößen."""
        if not self._bereit():
            return
        self._wiedergabe.anhalten()
        try:
            pfad = self._neuer_pfad(".png", "_" + was)
        except OSError as e:
            self._fehler(e)
            return
        if was == "Diagramme":
            self._aufnahme.diagramme_png(pfad, self._fahrten.diagrammblatt(groessen))
        else:
            self._aufnahme.bild_png(pfad, self._wiedergabe.zustand)
        self._beginne(self.BILD, pfad)

    def videoStarten(self):
        """Schreibt die ganze Fahrt als MP4, in der gewählten Ansicht und im gewählten Tempo."""
        if not self._bereit():
            return
        self._wiedergabe.anhalten()
        try:
            pfad = self._neuer_pfad(".mp4")
        except OSError as e:
            self._fehler(e)
            return
        self._zeit_davor, self._nummer = self._wiedergabe.zeit, 0
        self._bilder = max(1, round(self._wiedergabe.dauer / self._wiedergabe.tempo * self._wiedergabe.BILDRATE))
        self._aufnahme.video_beginnen(pfad, self._wiedergabe.BILDRATE)
        self._beginne(self.VIDEO, pfad)

    # --- Im Takt ---
    def weiter(self):
        """Ein Schritt. Die Oberfläche ruft ihn über den Takt auf, auch wenn das Fenster minimiert ist."""
        offen, fehler = self._aufnahme.stand()
        if fehler:
            if self.video:
                self._aufnahme.video_abbrechen()
            self._ende(fehler)
        elif self._was == self.VIDEO:
            while self._nummer < self._bilder and offen < self.VORAUS:
                self._wiedergabe.setzeZeit(self._nummer / self._wiedergabe.BILDRATE * self._wiedergabe.tempo)
                self._aufnahme.video_bild(self._wiedergabe.zustand)
                self._nummer += 1
                offen += 1
                self._geaendert.ausloesen("export")
            if self._nummer >= self._bilder:
                self._aufnahme.video_abschliessen()
                self._was = self.ABSCHLUSS
        elif offen == 0:
            self._ende("")

    def abbrechen(self):
        """Bricht ein Video ab. Die angefangene Datei verschwindet."""
        if self.video:
            self._aufnahme.video_abbrechen()
            self._ende("Video abgebrochen.")

    def _ende(self, fehler):
        art = "Video" if self.video else "Bild"
        war_video, self._was = self.video, self.LEER
        if war_video:
            self._wiedergabe.setzeZeit(self._zeit_davor)
        self._melden(fehler or f"{art} gespeichert: {self._pfad.name}", bool(fehler))
        self._geaendert.ausloesen("export")
        self._geaendert.ausloesen("ablauf")
