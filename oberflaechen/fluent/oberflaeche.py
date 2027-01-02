# SPDX-FileCopyrightText: 2027 Michael Attenberger
# SPDX-License-Identifier: GPL-3.0-only
"""FluentOberflaeche: das Fenster im Stil FluentWinUI3."""
import sys
from pathlib import Path

from PySide6.QtCore import QLocale
from PySide6.QtGui import QGuiApplication, QSurfaceFormat
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick3D import QQuick3D
from PySide6.QtQuickControls2 import QQuickStyle

from steuerung import Gestaltung, Oberflaeche
from szene import SzenenBruecke

from .bruecke import FluentBruecke


class FluentOberflaeche(Oberflaeche):
    """Baut Anwendung und Fenster. Die Bildquelle bleibt ungenutzt, weil Qt selbst 3D kann."""
    name = "fluent"
    QML = Path(__file__).resolve().parent / "qml"

    def __init__(self, steuerung, bildquelle=None):
        QSurfaceFormat.setDefaultFormat(QQuick3D.idealSurfaceFormat(4))
        QQuickStyle.setStyle("FluentWinUI3")
        QLocale.setDefault(QLocale(QLocale.Language.German, QLocale.Country.Germany))
        self._app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
        self._app.setApplicationName(Gestaltung.TITEL)
        self._app.setApplicationDisplayName(Gestaltung.TITEL)
        self._szene = SzenenBruecke()
        self._bruecke = FluentBruecke(steuerung, self._szene)
        self._app.installEventFilter(self._bruecke)
        self._engine = QQmlApplicationEngine()
        self._szene.einrichten(self._engine)
        self._engine.rootContext().setContextProperty("steuerung", self._bruecke)
        self._engine.rootContext().setContextProperty("diagramme", self._bruecke.diagramme)
        self._engine.load(self.QML / "Main.qml")
        if not self._engine.rootObjects():
            raise RuntimeError("Die Oberfläche konnte nicht geladen werden.")

    @property
    def fenster(self):
        """Das Hauptfenster als QQuickWindow."""
        return self._engine.rootObjects()[0]

    def starten(self):
        self._app.exec()
        self._abbauen()

    def beenden(self):
        self.fenster.close()
        self._app.quit()

    def _abbauen(self):
        """Erst das Fenster, dann die Brücken. Umgekehrt griffe QML ins Leere."""
        self._app.removeEventFilter(self._bruecke)
        self._engine = None
        self._bruecke.trennen()
