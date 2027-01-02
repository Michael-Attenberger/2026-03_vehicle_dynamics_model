// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import Fahrszene

// Liegt über einem 3D-Bild: Kamera wählen, Doppelklick, freie Kamera drehen
Item {
    id: bedienung
    readonly property int bild: parent.bild
    readonly property var kamera: steuerung.kameras[bild] ?? { nummer: 0, frei: false }
    MouseArea {
        anchors.fill: parent
        property point alt
        cursorShape: !bedienung.kamera.frei ? Qt.ArrowCursor : pressed ? Qt.ClosedHandCursor : Qt.OpenHandCursor
        onPressed: (m) => alt = Qt.point(m.x, m.y)
        onPositionChanged: (m) => {
            if (bedienung.kamera.frei) steuerung.drehen(m.x - alt.x, m.y - alt.y)
            alt = Qt.point(m.x, m.y)
        }
        onWheel: (w) => { if (bedienung.kamera.frei) steuerung.zoomen(w.angleDelta.y / 120) }
        onDoubleClicked: steuerung.zoomeBild(bedienung.bild)
    }
    Rectangle { anchors.fill: kamerawahl; radius: 4; color: Stil.flaeche; opacity: 0.92 }     // lesbar vor jedem Bild
    Auswahl {
        id: kamerawahl
        x: 8; y: 8; implicitWidth: Math.max(120, Math.min(148, parent.width - 243))       // rechts daneben steht die Legende
        model: steuerung.kameranamen; currentIndex: bedienung.kamera.nummer
        onActivated: (i) => steuerung.waehleKamera(bedienung.bild, i)
        Accessible.name: "Kamera für Bild " + (bedienung.bild + 1)
    }
}
