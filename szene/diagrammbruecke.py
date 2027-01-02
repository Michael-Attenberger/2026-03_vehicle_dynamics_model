# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""DiagrammBruecke: füllt die Diagramme in QML."""
import numpy as np
from PySide6.QtCore import Property, QObject, Signal, Slot
from PySide6.QtGraphs import QLineSeries  # noqa: F401  (macht den Typ der Diagrammlinien bekannt)


class DiagrammBruecke(QObject):
    """Holt `Diagrammdaten` und `Ablesung` und schreibt sie in die Linien von Qt Graphs.

    Woher sie kommen, ist egal: im Fenster aus der Steuerung, im Bildprozess aus einem fertigen `Diagrammblatt`."""
    datenGeaendert = Signal()
    zeitGeaendert = Signal()

    def __init__(self, diagramm, ablesen, eltern=None):
        """diagramm(groesse) liefert `Diagrammdaten`, ablesen(groesse) eine `Ablesung`."""
        super().__init__(eltern)
        self._diagramm, self._ablesen = diagramm, ablesen
        self._zeit, self._live = 0.0, False

    def neueDaten(self):
        self.datenGeaendert.emit()

    def setzeZeit(self, zeit, live=False):
        self._zeit, self._live = zeit, live
        self.zeitGeaendert.emit()

    @Slot(str, "QVariantList", "QVariantList", result="QVariantMap")
    def fuelle(self, groesse, serien_a, serien_b):
        """Schreibt die Linien und liefert Namen, Einheit, Achsen und Art des Diagramms. Gibt es die Messgröße beim
        gezeigten Fahrzeug nicht, steht in `groesse` der Ersatz."""
        daten = self._diagramm(groesse)
        for serien, kurven in zip((serien_a, serien_b), daten.kurven):
            for i, serie in enumerate(serien):
                if i < len(kurven):
                    x, y = kurven[i]
                    serie.replaceNp(np.ascontiguousarray(x, float), np.ascontiguousarray(y, float))
                else:
                    serie.clear()
        return {"groesse": daten.name, "titel": daten.titel, "einheit": daten.einheit, "kreis": daten.kreis,
                "raeder": list(daten.radnamen), "mitB": daten.mit_b,
                "x0": daten.x.von, "x1": daten.x.bis, "xs": daten.x.schritt, "xstellen": daten.x.stellen,
                "y0": daten.y.von, "y1": daten.y.bis, "ys": daten.y.schritt, "ystellen": daten.y.stellen}

    @Slot(str, result="QVariantMap")
    def ablesen(self, groesse):
        """Werte und Punkte beider Fahrten zum gezeigten Zeitpunkt."""
        a = self._ablesen(groesse)
        return {"texte": [list(t) for t in a.texte], "punkte": [list(p) for p in a.punkte]}

    zeit = Property(float, lambda s: s._zeit, notify=zeitGeaendert)
    live = Property(bool, lambda s: s._live, notify=zeitGeaendert)
