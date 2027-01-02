// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import Fahrszene

Button {
    property string tipp
    font.pixelSize: Stil.normal
    implicitHeight: 32
    opacity: enabled || !highlighted ? 1 : 0.5
    focusPolicy: Qt.TabFocus
    Accessible.name: text || tipp
    ToolTip { visible: parent.hovered && parent.tipp !== ""; text: parent.tipp; delay: 500 }
}
