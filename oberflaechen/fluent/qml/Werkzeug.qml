// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import Fahrszene

// Knopf mit Symbol des Betriebssystems. Ohne Platz bleibt nur das Symbol mit Hinweis.
ToolButton {
    property string tipp
    property bool schmal: false
    font.pixelSize: Stil.normal
    icon { width: 16; height: 16; color: Stil.text }
    opacity: enabled ? 1 : 0.4
    display: schmal ? AbstractButton.IconOnly : AbstractButton.TextBesideIcon
    focusPolicy: Qt.TabFocus
    Accessible.name: text || tipp
    ToolTip { visible: parent.hovered && parent.tipp !== ""; text: parent.tipp; delay: 500 }
}
