// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Layouts
import Fahrszene

// Zusammengehörige Einstellungen mit Überschrift
Rectangle {
    default property alias inhalt: spalte.data
    property alias titel: kopf.text
    Layout.fillWidth: true
    implicitHeight: spalte.implicitHeight + 24
    radius: 8; color: Stil.flaeche; border.color: Stil.rand
    ColumnLayout {
        id: spalte
        anchors { fill: parent; margins: 12 }
        spacing: 8
        Text { id: kopf; font { pixelSize: Stil.gross; weight: Font.DemiBold } color: Stil.text }
    }
}
