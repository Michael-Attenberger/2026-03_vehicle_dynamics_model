// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Steht während der Videoaufnahme an der Stelle der 3D-Bilder
Item {
    ColumnLayout {
        anchors.centerIn: parent
        spacing: 16
        Text {
            Layout.alignment: Qt.AlignHCenter
            text: "Video wird gespeichert … " + Math.round(100 * steuerung.exportAnteil) + " %"
            font.pixelSize: 20; color: Stil.text
        }
        ProgressBar { Layout.preferredWidth: 360; value: steuerung.exportAnteil }
        Knopf { Layout.alignment: Qt.AlignHCenter; text: "Abbrechen"; onClicked: steuerung.videoAbbrechen() }
    }
}
