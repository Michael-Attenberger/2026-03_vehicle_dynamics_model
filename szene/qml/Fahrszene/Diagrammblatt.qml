// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Layouts

// Diagramme untereinander auf weißem Grund, zum Einfügen in eine Folie
Rectangle {
    id: blatt
    property real teiler: 2
    property string titel
    property var groessen: []
    property QtObject quelle
    color: "white"
    ColumnLayout {
        x: 16 * blatt.teiler; y: 16 * blatt.teiler
        width: blatt.width / blatt.teiler - 32; height: blatt.height / blatt.teiler - 32
        scale: blatt.teiler; transformOrigin: Item.TopLeft
        Text {
            Layout.fillWidth: true
            text: blatt.titel; wrapMode: Text.WordWrap; textFormat: Text.PlainText
            font { pixelSize: 16; bold: true } color: Stil.text
        }
        Repeater {
            model: blatt.groessen
            Diagramm {
                required property string modelData
                Layout.fillWidth: true; Layout.fillHeight: true
                quelle: blatt.quelle; groesse: modelData
            }
        }
    }
}
