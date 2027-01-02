// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Beschriftung links, Schalter rechts
RowLayout {
    id: zeile
    property alias text: beschriftung.text
    property bool an
    signal geschaltet(bool an)
    Layout.fillWidth: true
    Text { id: beschriftung; Layout.fillWidth: true; font.pixelSize: Stil.normal; color: Stil.text; wrapMode: Text.WordWrap }
    Switch {
        id: schalter
        implicitHeight: 24
        checked: zeile.an
        focusPolicy: Qt.TabFocus
        Accessible.name: zeile.text
        onToggled: { zeile.geschaltet(checked); checked = Qt.binding(() => zeile.an) }
    }
}
