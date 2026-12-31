"""Startet das Fahrdynamik-Modell:  python main.py"""
import sys
from pathlib import Path

from PySide6.QtCore import QLocale, Qt
from PySide6.QtGui import QGuiApplication, QSurfaceFormat
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick3D import QQuick3D

from oberflaeche import formen  # noqa: F401  (meldet die 3D-Formen bei QML an)
from oberflaeche.steuerung import Steuerung


def erzeuge(steuerung=None):
    """Baut Anwendung und Fenster. Ergebnis: (Anwendung, QML-Maschine, Steuerung)."""
    QSurfaceFormat.setDefaultFormat(QQuick3D.idealSurfaceFormat(4))
    app = QGuiApplication.instance() or QGuiApplication(sys.argv)
    app.setApplicationName("Fahrdynamik")
    # Immer helle Bedienelemente, auch wenn der Computer im Dunkelmodus läuft
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    QLocale.setDefault(QLocale(QLocale.Language.German, QLocale.Country.Germany))
    steuerung = steuerung or Steuerung()
    app.installEventFilter(steuerung)
    app.aboutToQuit.connect(steuerung.aufraeumen)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("steuerung", steuerung)
    engine.load(Path(__file__).resolve().parent / "oberflaeche" / "Main.qml")
    return app, engine, steuerung


if __name__ == "__main__":
    app, engine, steuerung = erzeuge()
    if not engine.rootObjects():
        sys.exit("Die Oberfläche konnte nicht geladen werden.")
    code = app.exec()
    # Erst die Oberfläche abbauen, dann die Steuerung
    del engine
    sys.exit(code)
