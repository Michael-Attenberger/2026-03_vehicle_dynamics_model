// SPDX-FileCopyrightText: 2027 Michael Attenberger
// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Dialogs
import QtQuick.Layouts
import Fahrszene

ApplicationWindow {
    id: fenster
    width: 1440; height: 900
    minimumWidth: 1100; minimumHeight: 700
    visible: true
    title: Application.displayName
    color: Stil.grund
    palette { accent: Stil.akzent; highlight: Stil.akzent }

    FrameAnimation { running: steuerung.spielt || steuerung.live; onTriggered: steuerung.bild(frameTime) }

    // Beim freien Fahren fängt die Brücke die Tasten selbst ab
    Repeater {
        model: ["1", "2", "3", "4", "5", "6", "7", "8", "I", "B", "M", "Space", "Left", "Right"]
        Item {
            required property string modelData
            Shortcut { sequence: modelData; autoRepeat: modelData.length > 1 && modelData !== "Space"; onActivated: steuerung.taste(modelData) }
        }
    }

    // Die gemeinsamen 3D-Welten. Jedes Bild zeigt sie mit seiner eigenen Kamera.
    Szene { id: welt }
    Kraefte { id: kraftwelt }

    RowLayout {
        anchors.fill: parent
        spacing: 0
        Einstellungen { Layout.minimumWidth: 324; Layout.maximumWidth: 324; Layout.fillHeight: true }
        ColumnLayout {
            Layout.fillWidth: true; Layout.fillHeight: true
            Layout.rightMargin: 12; Layout.bottomMargin: 12; Layout.topMargin: 8
            spacing: 8
            Werkzeugleiste {
                Layout.fillWidth: true
                schmal: fenster.width < 1260
                groessen: [links.groesse, rechts.groesse]
                onLaden: ladeDialog.open()
                onOrdnerWaehlen: ordnerDialog.open()
                onHilfe: hilfe.open()
            }
            Rectangle {
                Layout.fillWidth: true; Layout.fillHeight: true
                radius: 8; color: Stil.flaeche; border.color: Stil.rand
                ColumnLayout {
                    anchors { fill: parent; margins: 8 }
                    spacing: 4
                    Bildwand {
                        objectName: "bildwand"
                        Layout.fillWidth: true; Layout.fillHeight: true
                        visible: !steuerung.video
                        szene: welt; kraefte: kraftwelt; beschriftet: false
                        bedienung: Component { Bedienung {} }
                    }
                    Videofortschritt { visible: steuerung.video; Layout.fillWidth: true; Layout.fillHeight: true }
                    Zeitleiste { Layout.fillWidth: true }
                }
            }
            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Math.max(200, fenster.height * 0.25); Layout.maximumHeight: Layout.preferredHeight
                spacing: 8
                component Messbild: Diagramm {
                    id: bild
                    Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1
                    radius: 8; border.color: Stil.rand
                    quelle: diagramme
                    onSpringen: (t) => steuerung.setzeZeit(t)
                    auswahl: Component {
                        Auswahl {
                            readonly property int nummer: steuerung.messgroessen.findIndex((m) => m.name === bild.groesse)
                            implicitWidth: 240; implicitHeight: 28
                            model: steuerung.messgroessen; textRole: "text"; valueRole: "name"; currentIndex: nummer
                            onActivated: bild.groesse = currentValue
                            onModelChanged: currentIndex = Qt.binding(() => nummer)      // eine neue Liste springt sonst auf 0
                            Accessible.name: "Messgröße"
                        }
                    }
                }
                Messbild { id: links; objectName: "links"; groesse: "Querbeschleunigung" }
                Messbild { id: rechts; objectName: "rechts"; groesse: "Radlasten" }
            }
            Ergebnis { Layout.fillWidth: true }
        }
    }

    Hilfe {
        id: hilfe
        anchors.centerIn: parent
        width: Math.min(820, fenster.width - 80); height: fenster.height - 96
    }
    FileDialog { id: ladeDialog; title: "Gespeicherte Fahrt öffnen"; nameFilters: ["Fahrt (*.json)"]; onAccepted: steuerung.lade(selectedFile) }
    FolderDialog { id: ordnerDialog; title: "Ordner für Ergebnisse"; onAccepted: steuerung.setzeOrdner(selectedFolder) }
}
