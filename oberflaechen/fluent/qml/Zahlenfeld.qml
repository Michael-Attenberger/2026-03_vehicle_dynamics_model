// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Beschriftung, Eingabefeld und Regler für eine Zahl
ColumnLayout {
    id: feld
    required property var modelData
    property real wert: 0
    property bool gesperrt: false
    signal eingabe(string text)
    function stelle(roh) {
        const s = modelData.schritt, rund = Math.round(roh / s) * s
        eingabe(Math.min(modelData.max, Math.max(modelData.min, rund)).toFixed(3))
    }
    readonly property string alsText: wert.toFixed(modelData.stellen).replace(".", ",")
    Layout.fillWidth: true
    spacing: 0

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Text {
            Layout.fillWidth: true
            text: feld.modelData.name + (feld.modelData.einheit ? " in " + feld.modelData.einheit : "")
            font.pixelSize: Stil.normal; color: Stil.text; wrapMode: Text.WordWrap
        }
        TextField {
            id: text
            Layout.preferredWidth: 68; implicitHeight: 28
            enabled: !feld.gesperrt
            text: feld.alsText
            horizontalAlignment: Text.AlignRight
            font.pixelSize: Stil.normal
            Accessible.name: feld.modelData.name
            onEditingFinished: {
                if (text !== feld.alsText) feld.eingabe(text)
                text = Qt.binding(() => feld.alsText)
            }
        }
    }
    Slider {
        Layout.fillWidth: true; implicitHeight: 24
        enabled: !feld.gesperrt
        // Ohne stepSize, sonst zeichnet der Stil für jeden Schritt einen Strich
        from: feld.modelData.min; to: feld.modelData.max
        value: feld.wert
        focusPolicy: Qt.TabFocus
        Accessible.name: feld.modelData.name
        onMoved: feld.stelle(value)
        Keys.onLeftPressed: feld.stelle(feld.wert - feld.modelData.schritt)
        Keys.onRightPressed: feld.stelle(feld.wert + feld.modelData.schritt)
    }
}
