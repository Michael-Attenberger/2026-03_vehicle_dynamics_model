// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
pragma Singleton
import QtQuick

// Farben und Schriftgrößen. Die Werte stehen in steuerung/gestaltung.py.
QtObject {
    readonly property bool dunkel: Application.styleHints.colorScheme === Qt.Dark
    readonly property var hell: gestaltung.hell
    readonly property var farben: dunkel ? gestaltung.dunkel : gestaltung.hell
    readonly property color grund: farben.grund
    readonly property color flaeche: farben.flaeche
    readonly property color rand: farben.rand
    readonly property color gitter: farben.gitter
    readonly property color text: farben.text
    readonly property color textLeise: farben.text_leise
    readonly property color akzent: farben.akzent
    readonly property color aufAkzent: farben.auf_akzent
    readonly property color fehler: farben.fehler
    readonly property color fahrtA: farben.fahrt_a
    readonly property color fahrtB: farben.fahrt_b
    readonly property color radlast: farben.radlast
    readonly property color laengskraft: farben.laengskraft
    readonly property color seitenkraft: farben.seitenkraft
    readonly property color fahrzeugachse: farben.fahrzeugachse
    readonly property color fahrtrichtung: farben.fahrtrichtung
    readonly property color momentanpolachse: farben.momentanpolachse
    readonly property var raeder: farben.raeder            // vordere Achse links und rechts, hintere Achse links und rechts
    readonly property int klein: gestaltung.schrift[0]
    readonly property int normal: gestaltung.schrift[1]
    readonly property int gross: gestaltung.schrift[2]
}
