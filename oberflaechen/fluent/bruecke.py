# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""FluentBruecke: macht die Steuerung für QML sichtbar. Übersetzt nur, rechnet nichts."""
from PySide6.QtCore import Property, QEvent, QObject, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QKeySequence

from steuerung import Gestaltung
from szene import DiagrammBruecke


class FluentBruecke(QObject):
    """Aus jedem Wort des Ereignisses `geaendert` wird ein Signal, zum Beispiel `zeitGeaendert`."""
    einstellungGeaendert = Signal()
    manoeverGeaendert = Signal()
    fahrtGeaendert = Signal()
    ablaufGeaendert = Signal()
    zeitGeaendert = Signal()
    meldungGeaendert = Signal()
    exportGeaendert = Signal()
    anzeigeGeaendert = Signal()
    knopfGeaendert = Signal()
    TAKT = 4                     # Pause zwischen zwei Rechenstücken in ms

    def __init__(self, steuerung, szene, eltern=None):
        super().__init__(eltern)
        self._st, self._szene = steuerung, szene
        self.diagramme = DiagrammBruecke(steuerung.fahrten.diagramm, steuerung.wiedergabe.ablesen, self)
        # Beim Rechnen und Speichern kommt der Takt von der Uhr. Bilder gibt es bei minimiertem Fenster nicht.
        self._uhr = QTimer(self, interval=self.TAKT)
        self._uhr.timeout.connect(lambda: self._st.takt(self.TAKT / 1000))
        steuerung.geaendert.verbinden(self._melden)
        self._melden("ablauf")
        self._melden("zeit")

    def trennen(self):
        self._uhr.stop()
        self._st.geaendert.trennen(self._melden)

    def _melden(self, wort):
        st = self._st
        if wort in ("diagramm", "fahrt"):
            self.diagramme.neueDaten()
        if wort == "diagramm":
            return
        if wort in ("zeit", "anzeige", "fahrt") and not st.export.video:
            self._szene.setzen(st.wiedergabe.zustand)
            self.diagramme.setzeZeit(st.wiedergabe.zeit, st.wiedergabe.live)
        if wort in ("ablauf", "export", "fahrt"):
            self._uhr.start() if st.braucht_takt else self._uhr.stop()
        getattr(self, wort + "Geaendert").emit()
        if wort in ("ablauf", "manoever"):
            self.knopfGeaendert.emit()

    def eventFilter(self, ziel, ereignis):
        """Fängt beim freien Fahren die Fahrtasten ab, egal welches Feld gerade aktiv ist."""
        art = ereignis.type()
        if not self._st.live.laeuft:
            return False
        if art == QEvent.Type.FocusOut:
            self._st.live.loslassen()
        elif art in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease, QEvent.Type.ShortcutOverride):
            name = QKeySequence(ereignis.key()).toString(QKeySequence.SequenceFormat.PortableText)
            if name not in self._st.tastatur.FAHREN and name not in ("R", "Esc"):
                return False
            if art == QEvent.Type.ShortcutOverride:
                ereignis.accept()
            elif not ereignis.isAutoRepeat():
                self._st.tastatur.taste(name, art == QEvent.Type.KeyPress)
            return True
        return False

    # --- Ablauf ---
    @Slot(float)
    def bild(self, dt):
        """Ein Schritt je Bildschirmbild, während die Animation oder die freie Fahrt läuft."""
        self._szene.melde_bildzeit(dt)
        self._st.takt(dt)

    @Slot(str)
    def taste(self, name):
        self._st.tastatur.taste(name)

    @Slot()
    def hauptknopf(self):
        self._st.hauptknopf()

    @Slot()
    def berechneB(self):
        self._st.berechne("B")

    @Slot()
    def entferneB(self):
        self._st.fahrten.entferneB()

    @Slot()
    def umschalten(self):
        self._st.umschalten()

    @Slot(float)
    def setzeZeit(self, t):
        self._st.setzeZeit(t)

    @Slot(int)
    def einzelbild(self, richtung):
        self._st.einzelbild(richtung)

    @Slot(int)
    def setzeTempo(self, nummer):
        self._st.wiedergabe.setzeTempo(Gestaltung.TEMPI[nummer][0])

    # --- Einstellungen ---
    @Slot(str)
    def setzeFahrzeug(self, name):
        self._st.einstellungen.setzeFahrzeug(name)

    @Slot(str, str)
    def setzeRegler(self, schluessel, text):
        self._st.einstellungen.setzeRegler(schluessel, text)

    @Slot(int)
    def setzeAntrieb(self, nummer):
        self._st.einstellungen.setzeRegler("antrieb", self._st.einstellungen.antriebe[nummer])

    @Slot()
    def setzeAusgangswerte(self):
        self._st.einstellungen.setzeAusgangswerte()

    @Slot(str)
    def sichereFahrzeug(self, name):
        self._st.einstellungen.sichereFahrzeug(name)

    @Slot(str, str)
    def setzeFahrbahn(self, seite, belag):
        self._st.einstellungen.setzeFahrbahn(seite, belag)

    @Slot(int)
    def setzeManoever(self, nummer):
        self._st.einstellungen.setzeManoever(nummer)

    @Slot(str, str)
    def setzeParameter(self, schluessel, text):
        self._st.einstellungen.setzeParameter(schluessel, text)

    @Slot(bool)
    def setzeAbs(self, an):
        self._st.einstellungen.setzeAbs(an)

    @Slot(bool)
    def setzeLenkradAuto(self, an):
        self._st.einstellungen.setzeLenkradAuto(an)

    # --- Anzeige ---
    @Slot(str, bool)
    def schalte(self, was, an):
        """was: Kraefte, Schwimmwinkel, Spur, Instrumente, Bordcomputer, Momentanpolachse, DrehtMit oder Vier."""
        getattr(self._st.anzeige, "setze" + was)(an)

    @Slot(int)
    def setzeVerstaerkung(self, faktor):
        self._st.anzeige.setzeVerstaerkung(faktor)

    @Slot(int, int)
    def waehleKamera(self, bild, nummer):
        """`bild` zählt die gezeigten Bilder."""
        anzeige = self._st.anzeige
        anzeige.waehleKamera(bild if anzeige.vier else anzeige.gross, nummer)

    @Slot(int)
    def zoomeBild(self, bild):
        self._st.anzeige.umschalten(bild)

    @Slot(int, result=bool)
    def istFrei(self, bild):
        return self._st.anzeige.ist_frei(bild)

    @Slot(float, float)
    def drehen(self, dx, dy):
        self._st.anzeige.drehen(dx, dy)

    @Slot(float)
    def zoomen(self, stufen):
        self._st.anzeige.zoomen(stufen)

    # --- Dateien ---
    @Slot()
    def messwerteSpeichern(self):
        self._st.export.messwerteSpeichern()

    @Slot()
    def ansichtSpeichern(self):
        self._st.export.bildSpeichern()

    @Slot("QStringList")
    def diagrammeSpeichern(self, groessen):
        self._st.export.bildSpeichern("Diagramme", groessen)

    @Slot()
    def videoStarten(self):
        self._st.export.videoStarten()

    @Slot()
    def videoAbbrechen(self):
        self._st.export.abbrechen()

    @Slot(QUrl)
    def lade(self, adresse):
        self._st.lade(adresse.toLocalFile())

    @Slot(QUrl)
    def setzeOrdner(self, adresse):
        self._st.export.setzeOrdner(adresse.toLocalFile())

    @Slot()
    def ordnerOeffnen(self):
        self._st.export.ordnerOeffnen()

    # --- Werte für QML ---
    @staticmethod
    def _liste(groessen):
        return [{"schluessel": k, "name": g.name, "einheit": g.einheit, "min": g.kleinster, "max": g.groesster,
                 "schritt": g.schritt, "stellen": g.stellen} for k, g in groessen.items()]

    def _antrieb(self):
        """Nummer der Antriebsart, -1 wenn sie beim gewählten Fahrzeug fest ist."""
        antrieb = self._st.einstellungen.regler.get("antrieb")
        return self._st.einstellungen.antriebe.index(antrieb) if antrieb else -1

    def _tempo(self):
        """Nummer des Eintrags, der am besten zum Tempo passt."""
        return min(range(len(Gestaltung.TEMPI)), key=lambda i: abs(Gestaltung.TEMPI[i][0] - self._st.wiedergabe.tempo))

    def _fahrt(self, welche):
        text = self._st.fahrten.text(welche)
        return text._asdict() if text else {}

    def _messgroessen(self):
        return [{"name": name, "text": text} for name, text in self._st.fahrten.messgroessen.items()]

    def _kameras(self):
        anzeige = self._st.anzeige
        return [{"nummer": n, "frei": anzeige.ist_frei(i)} for i, n in enumerate(anzeige.gezeigt)]

    fahrzeuge = Property("QStringList", lambda s: s._st.einstellungen.fahrzeuge, notify=einstellungGeaendert)
    fahrzeug = Property(str, lambda s: s._st.einstellungen.fahrzeug, notify=einstellungGeaendert)
    reglerListe = Property("QVariantList", lambda s: s._liste(s._st.einstellungen.reglerListe), notify=manoeverGeaendert)
    reglerWerte = Property("QVariantMap", lambda s: s._st.einstellungen.regler, notify=einstellungGeaendert)
    antriebe = Property("QStringList", lambda s: list(Gestaltung.ANTRIEBSNAMEN.values()), constant=True)
    antrieb = Property(int, lambda s: s._antrieb(), notify=einstellungGeaendert)
    belaege = Property("QStringList", lambda s: s._st.einstellungen.belaege, constant=True)
    links = Property(str, lambda s: s._st.einstellungen.links, notify=einstellungGeaendert)
    rechts = Property(str, lambda s: s._st.einstellungen.rechts, notify=einstellungGeaendert)
    seiten = Property("QStringList", lambda s: list(s._st.einstellungen.seiten), notify=manoeverGeaendert)
    manoever = Property("QStringList", lambda s: s._st.einstellungen.manoever, constant=True)
    manoeverNummer = Property(int, lambda s: s._st.einstellungen.manoeverNummer, notify=manoeverGeaendert)
    parameterListe = Property("QVariantList", lambda s: s._liste(s._st.einstellungen.parameterListe),
                              notify=manoeverGeaendert)
    parameterWerte = Property("QVariantMap", lambda s: s._st.einstellungen.parameter, notify=einstellungGeaendert)
    hatAbs = Property(bool, lambda s: s._st.einstellungen.art.hat_abs, notify=manoeverGeaendert)
    textWinkel = Property(str, lambda s: s._st.einstellungen.textWinkel, notify=manoeverGeaendert)
    absAn = Property(bool, lambda s: s._st.einstellungen.abs_an, notify=einstellungGeaendert)
    lenkradAuto = Property(bool, lambda s: s._st.einstellungen.lenkrad_auto, notify=einstellungGeaendert)

    frei = Property(bool, lambda s: not s._st.beschaeftigt, notify=ablaufGeaendert)
    live = Property(bool, lambda s: s._st.live.laeuft, notify=ablaufGeaendert)
    spielt = Property(bool, lambda s: s._st.wiedergabe.spielt, notify=ablaufGeaendert)
    tempo = Property(int, lambda s: s._tempo(), notify=ablaufGeaendert)
    tempi = Property("QStringList", lambda s: [name for _, name in Gestaltung.TEMPI], constant=True)
    dauer = Property(float, lambda s: s._st.wiedergabe.dauer, notify=fahrtGeaendert)
    zeit = Property(float, lambda s: s._st.wiedergabe.zeit, notify=zeitGeaendert)
    zeitText = Property(str, lambda s: Gestaltung.zeit_text(s._st.wiedergabe.zeit), notify=zeitGeaendert)
    dauerText = Property(str, lambda s: Gestaltung.zeit_text(s._st.wiedergabe.dauer), notify=fahrtGeaendert)
    textA = Property(str, lambda s: s._st.text_a, notify=knopfGeaendert)
    textB = Property(str, lambda s: s._st.text_b, notify=knopfGeaendert)
    fahrtA = Property("QVariantMap", lambda s: s._fahrt("A"), notify=fahrtGeaendert)
    fahrtB = Property("QVariantMap", lambda s: s._fahrt("B"), notify=fahrtGeaendert)
    meldung = Property(str, lambda s: s._st.meldung, notify=meldungGeaendert)
    fehler = Property(bool, lambda s: s._st.fehler, notify=meldungGeaendert)
    video = Property(bool, lambda s: s._st.export.video, notify=exportGeaendert)
    exportAnteil = Property(float, lambda s: s._st.export.anteil, notify=exportGeaendert)
    ordner = Property(str, lambda s: str(s._st.export.ordner), notify=exportGeaendert)

    kameranamen = Property("QStringList", lambda s: s._st.anzeige.namen, constant=True)
    kameras = Property("QVariantList", _kameras, notify=anzeigeGeaendert)
    vier = Property(bool, lambda s: s._st.anzeige.vier, notify=anzeigeGeaendert)
    kraefte = Property(bool, lambda s: s._st.anzeige.kraefte, notify=anzeigeGeaendert)
    schwimmwinkel = Property(bool, lambda s: s._st.anzeige.schwimmwinkel, notify=anzeigeGeaendert)
    spur = Property(bool, lambda s: s._st.anzeige.spur, notify=anzeigeGeaendert)
    instrumente = Property(bool, lambda s: s._st.anzeige.instrumente, notify=anzeigeGeaendert)
    bordcomputer = Property(bool, lambda s: s._st.anzeige.bordcomputer, notify=anzeigeGeaendert)
    momentanpolachse = Property(bool, lambda s: s._st.anzeige.momentanpolachse, notify=anzeigeGeaendert)
    drehtMit = Property(bool, lambda s: s._st.anzeige.dreht_mit, notify=anzeigeGeaendert)
    verstaerkung = Property(int, lambda s: s._st.anzeige.verstaerkung, notify=anzeigeGeaendert)
    verstaerkungen = Property("QStringList", lambda s: [name for _, name in Gestaltung.VERSTAERKUNGEN], constant=True)

    messgroessen = Property("QVariantList", _messgroessen, notify=fahrtGeaendert)
    tipps = Property("QVariantMap", lambda s: dict(Gestaltung.TIPPS), constant=True)
    hilfetext = Property(str, lambda s: Gestaltung.hilfetext(), constant=True)
