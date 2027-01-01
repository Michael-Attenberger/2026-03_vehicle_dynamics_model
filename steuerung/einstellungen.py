"""Einstellungen: Fahrzeug, Regler, Fahrbahn und Manöver, so wie sie links im Fenster stehen."""
from math import isfinite

from manoever import Auftrag, Manoeverkatalog
from modell import Fahrbahn, Fahrzeug, Fahrzeugkatalog


class Einstellungen:
    """Prüft jede Eingabe und baut daraus den Auftrag für eine Fahrt."""

    def __init__(self, melden, geaendert, fahrzeuge=None, manoever=None):
        self._melden, self._geaendert = melden, geaendert
        self._fahrzeuge = fahrzeuge or Fahrzeugkatalog.standard()
        self._arten = (manoever or Manoeverkatalog.standard()).arten()
        self._eigene = self._fahrzeuge.eigene()
        self.links = self.rechts = "trocken"
        self.abs_an = self.lenkrad_auto = True
        self.art = next(a for a in self._arten if a.schluessel == "spurwechsel")
        self._parameter = {a.schluessel: {k: float(g.startwert) for k, g in a.stellgroessen.items()} for a in self._arten}
        self.fahrzeug = self._basis = ""
        self._regler = {}
        self.setzeFahrzeug("Limousine")

    # --- Auswahllisten ---
    @property
    def fahrzeuge(self):
        """Namen aller Fahrzeuge, die eigenen zuletzt."""
        return self._fahrzeuge.namen() + list(self._eigene)

    @property
    def belaege(self):
        return list(Fahrbahn.FAKTOREN)

    @property
    def antriebe(self):
        return list(Fahrzeug.ANTRIEB.moeglich)

    @property
    def manoever(self):
        """Namen aller Manöver."""
        return [a.name for a in self._arten]

    @property
    def manoeverNummer(self):
        return self._arten.index(self.art)

    @property
    def seiten(self):
        """Wie die beiden Fahrbahnhälften heißen. Auf einem Kreis liegt „links“ innen."""
        return ("innen", "außen") if "radius" in self.art.stellgroessen else ("links", "rechts")

    @property
    def reglerListe(self):
        """Schlüssel -> Stellgroesse aller Regler. Welche das gewählte Fahrzeug hat, steht in `regler`."""
        return Fahrzeug.REGLER

    @property
    def parameterListe(self):
        """Schlüssel -> Stellgroesse des gewählten Manövers."""
        return self.art.stellgroessen

    @property
    def regler(self):
        return dict(self._regler)

    @property
    def parameter(self):
        return dict(self._parameter[self.art.schluessel])

    # --- Fahrzeug und Regler ---
    def setzeFahrzeug(self, name):
        if name in self._eigene:
            self._basis, regler = self._eigene[name]
        elif name in self._fahrzeuge.namen():
            self._basis, regler = name, {}
        else:
            return
        self._regler = self._fahrzeuge.hole(self._basis).reglerwerte | regler
        self.fahrzeug = name
        self._nachfuehren()

    @staticmethod
    def _zahl(text):
        """Zahl aus einer Eingabe mit Komma oder Punkt. Ungültig = der Text selbst."""
        try:
            wert = float(str(text).strip().replace(",", "."))
            return wert if isfinite(wert) else str(text)
        except ValueError:
            return str(text)

    def _uebernehmen(self, stellgroesse, werte, schluessel, wert):
        """Trägt den Wert ein, wenn er erlaubt ist, sonst kommt eine Meldung."""
        meldung = stellgroesse.pruefe(wert)
        self._melden(meldung, bool(meldung))
        if not meldung:
            werte[schluessel] = wert
        self._nachfuehren()
        return not meldung

    def setzeRegler(self, schluessel, text):
        """Übernimmt einen Wert aus Regler oder Eingabefeld. Ergebnis: War er erlaubt?"""
        if schluessel == "antrieb":
            return self._uebernehmen(Fahrzeug.ANTRIEB, self._regler, schluessel, text)
        return self._uebernehmen(Fahrzeug.REGLER[schluessel], self._regler, schluessel, self._zahl(text))

    def setzeAusgangswerte(self):
        """Stellt alle Regler auf die Werte des gewählten Fahrzeugs."""
        self.setzeFahrzeug(self.fahrzeug)
        self._melden(f"Ausgangswerte für „{self.fahrzeug}“ sind wieder eingestellt.")

    def sichereFahrzeug(self, name):
        """Speichert die Reglerstellung als eigenes Fahrzeug."""
        name = " ".join(name.split())[:40]
        if not name or name in self._fahrzeuge.namen():
            self._melden("Bitte einen eigenen Namen eingeben, der noch nicht vergeben ist.", True)
            return
        try:
            self._fahrzeuge.sichere(name, self._basis, self._regler)
        except OSError as e:
            self._melden(f"Das Fahrzeug konnte nicht gespeichert werden: {e.strerror}", True)
            return
        self._eigene = self._fahrzeuge.eigene()
        self.fahrzeug = name
        self._geaendert.ausloesen("einstellung")
        self._melden(f"Fahrzeug „{name}“ gespeichert.")

    # --- Fahrbahn und Manöver ---
    def setzeFahrbahn(self, seite, art):
        """seite: "links" oder "rechts"."""
        if art in Fahrbahn.FAKTOREN and seite in ("links", "rechts"):
            setattr(self, seite, art)
            self._geaendert.ausloesen("einstellung")

    def setzeManoever(self, nummer):
        if 0 <= nummer < len(self._arten) and self._arten[nummer] is not self.art:
            self.art = self._arten[nummer]
            self._geaendert.ausloesen("manoever")
            self._nachfuehren()

    def setzeParameter(self, schluessel, text):
        """Übernimmt Tempo, Radius oder Lenkradwinkel. Ergebnis: War der Wert erlaubt?"""
        if schluessel == "lenkrad":
            self.lenkrad_auto = False
        return self._uebernehmen(self.art.stellgroessen[schluessel], self._parameter[self.art.schluessel], schluessel,
                                 self._zahl(text))

    def setzeAbs(self, an):
        self.abs_an = bool(an)
        self._geaendert.ausloesen("einstellung")

    def setzeLenkradAuto(self, an):
        """Lenkradwinkel passend zu Fahrzeug und Tempo vorschlagen."""
        self.lenkrad_auto = bool(an)
        self._nachfuehren()

    def _nachfuehren(self):
        """Nach jeder Änderung: Vorschlag des Manövers übernehmen, zum Beispiel den Lenkradwinkel für 4 m/s²."""
        if self.lenkrad_auto and "lenkrad" in self.art.stellgroessen:
            werte = self._parameter[self.art.schluessel]
            werte.update(self.art.vorschlag(self._fahrzeuge.hole(self._basis).mit_reglern(self._regler), werte))
        self._geaendert.ausloesen("einstellung")

    # --- Auftrag ---
    def auftrag(self):
        """Der Auftrag mit allen Einstellungen."""
        return Auftrag(self._basis, self.regler, self.links, self.rechts, self.art.schluessel, self.parameter,
                       self.abs_an, bezeichnung=self.fahrzeug if self.fahrzeug in self._eigene else "")

    def uebernimm(self, auftrag):
        """Stellt alles so ein wie in einem geladenen Auftrag."""
        self._basis = auftrag.fahrzeug
        self.fahrzeug = auftrag.bezeichnung if auftrag.bezeichnung in self._eigene else auftrag.fahrzeug
        self._regler = self._fahrzeuge.hole(auftrag.fahrzeug).reglerwerte | auftrag.regler
        self.links, self.rechts, self.abs_an = auftrag.links, auftrag.rechts, auftrag.abs_an
        self.art, self.lenkrad_auto = auftrag.art, False
        self._parameter[auftrag.manoever] = dict(auftrag.parameter)
        self._geaendert.ausloesen("manoever")
        self._geaendert.ausloesen("einstellung")
