// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Start, Pause, Einzelbild, Zeitpunkt und Tempo
RowLayout {
    spacing: 4
    enabled: steuerung.frei
    Werkzeug { schmal: true; icon.name: "media-skip-backward"; tipp: steuerung.tipps.anfang; onClicked: steuerung.setzeZeit(0) }
    Werkzeug { schmal: true; icon.name: "media-seek-backward"; tipp: steuerung.tipps.zurueck; autoRepeat: true; onClicked: steuerung.einzelbild(-1) }
    RoundButton {
        highlighted: true; opacity: enabled ? 1 : 0.5; implicitWidth: 36; implicitHeight: 36; focusPolicy: Qt.TabFocus
        icon { name: steuerung.spielt ? "media-playback-pause" : "media-playback-start"; width: 16; height: 16; color: Stil.aufAkzent }
        Accessible.name: steuerung.tipps.start
        ToolTip { visible: parent.hovered; text: steuerung.tipps.start; delay: 500 }
        onClicked: steuerung.umschalten()
    }
    Werkzeug { schmal: true; icon.name: "media-seek-forward"; tipp: steuerung.tipps.vor; autoRepeat: true; onClicked: steuerung.einzelbild(1) }
    Slider {
        Layout.fillWidth: true
        from: 0; to: Math.max(0.01, steuerung.dauer); value: steuerung.zeit
        focusPolicy: Qt.NoFocus
        Accessible.name: "Zeitleiste"
        onMoved: steuerung.setzeZeit(value)
    }
    Text {
        text: steuerung.zeitText + " / " + steuerung.dauerText
        font { pixelSize: Stil.normal; features: { "tnum": 1 } } color: Stil.text
    }
    Text { text: "Tempo"; font.pixelSize: Stil.normal; color: Stil.textLeise; leftPadding: 12 }
    Auswahl {
        Layout.fillWidth: false; implicitWidth: 88
        model: steuerung.tempi; currentIndex: steuerung.tempo
        onActivated: (i) => steuerung.setzeTempo(i)
        Accessible.name: "Tempo der Wiedergabe"
    }
}
