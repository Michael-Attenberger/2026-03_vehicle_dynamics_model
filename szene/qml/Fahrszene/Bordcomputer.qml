// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick

// Tafel mit den Zahlen eines Autos. Ist wenig Platz, stehen sie als Fließtext in höchstens `platz` Punkten Breite.
Rectangle {
    id: tafel
    required property var werte          // AutoBruecke.instrumente
    property color farbe                 // Farbe der Fahrt
    property bool nurText: false
    property bool mitZahlen: false       // Tempo und Drehzahl oder Leistung in der Überschrift
    property real platz: 300
    property real spielraum: 0           // so viel breiter darf die Liste für einen langen Namen werden
    readonly property var zeilen: werte.zeilen
    readonly property int namen: 62      // Breite der beiden Spalten
    readonly property int zahlen: 58
    readonly property int zahlenhoehe: 20                                // so viel Platz rechnet die Bildwand dafür
    readonly property int listenhoehe: 27 + 16 * zeilen.length           // so hoch ist die Liste ohne Zahlen
    readonly property real listenbreite: Math.max(namen, zurueck.width, mitZahlen ? 88 : 0) + zahlen + 16
    readonly property real breite: Math.max(listenbreite, Math.min(listenbreite + spielraum, Math.ceil(name.width) + 18))
    implicitWidth: nurText ? text.width + 16 : breite
    implicitHeight: nurText ? text.height + 6 : listenhoehe + (mitZahlen ? zahlenhoehe : 0)
    width: implicitWidth; height: implicitHeight
    radius: 4; color: "#e0191c20"; border { color: farbe; width: 2 }

    Column {
        id: liste
        x: 8; y: 5
        width: tafel.breite - 16
        visible: !tafel.nurText
        TextMetrics { id: zurueck; text: tafel.zeilen.length ? tafel.zeilen[tafel.zeilen.length - 1][0] : ""; font.pixelSize: Stil.klein }
        TextMetrics { id: name; text: tafel.werte.titel; font { pixelSize: 12; weight: Font.DemiBold } }
        Text {
            width: parent.width; height: 17; elide: Text.ElideRight
            text: tafel.werte.titel; color: "white"; font { pixelSize: 12; weight: Font.DemiBold }
        }
        Text {
            visible: tafel.mitZahlen
            height: tafel.zahlenhoehe
            text: Math.round(tafel.werte.tempo) + " km/h  ·  " + tafel.werte.text + " " + tafel.werte.einheit
            color: "white"; font { pixelSize: 12; weight: Font.DemiBold; features: { "tnum": 1 } }
        }
        Repeater {
            model: tafel.zeilen.length
            Item {
                required property int index
                width: liste.width; height: 16
                Text { text: tafel.zeilen[parent.index][0]; color: "#d5dade"; font.pixelSize: Stil.klein; anchors.verticalCenter: parent.verticalCenter }
                Text {
                    anchors { right: parent.right; verticalCenter: parent.verticalCenter }
                    text: tafel.zeilen[parent.index][1]; color: "white"; font { pixelSize: 12; features: { "tnum": 1 } }
                }
            }
        }
    }
    Text {
        id: text
        x: 8; y: 3
        visible: tafel.nurText
        width: Math.min(implicitWidth, tafel.platz - 16); wrapMode: Text.WordWrap
        // Geschützte Leerzeichen: Name und Wert bleiben in einer Zeile zusammen
        text: tafel.zeilen.map(z => (z[0] + " " + z[1]).replace(/ /g, "\u00a0")).join(" · ")
        color: "white"; font { pixelSize: Stil.klein; features: { "tnum": 1 } }
    }
}
