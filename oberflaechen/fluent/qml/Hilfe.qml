// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import Fahrszene

// Die Hilfeseite. Der Text steht in daten/hilfe.md.
Dialog {
    id: hilfe
    modal: true
    title: "Hilfe"
    standardButtons: Dialog.Close
    ScrollView {
        id: rolle
        anchors.fill: parent
        contentWidth: availableWidth
        Text {
            width: rolle.availableWidth - 16
            text: steuerung.hilfetext; textFormat: Text.MarkdownText; wrapMode: Text.WordWrap
            font.pixelSize: Stil.normal; lineHeight: 1.15; color: Stil.text
        }
    }
}
