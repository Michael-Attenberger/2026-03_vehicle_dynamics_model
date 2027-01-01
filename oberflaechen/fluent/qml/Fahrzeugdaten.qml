import QtQuick
import QtQuick.Controls.FluentWinUI3
import QtQuick.Layouts
import Fahrszene

// Regler für das gewählte Fahrzeug, ausklappbar
ColumnLayout {
    id: daten
    Layout.fillWidth: true
    spacing: 8
    property bool offen: false
    Knopf { Layout.fillWidth: true; text: daten.offen ? "Fahrzeugdaten schließen" : "Fahrzeugdaten ändern …"; onClicked: daten.offen = !daten.offen }
    ColumnLayout {
        visible: daten.offen
        Layout.fillWidth: true
        spacing: 8
        Repeater {
            model: steuerung.reglerListe
            Zahlenfeld {
                visible: modelData.schluessel in steuerung.reglerWerte       // Rekuperation gibt es nur bei Elektroautos
                wert: steuerung.reglerWerte[modelData.schluessel] ?? 0
                onEingabe: (t) => steuerung.setzeRegler(modelData.schluessel, t)
            }
        }
        Text { text: "Antriebsart"; font.pixelSize: Stil.normal; color: Stil.text }
        Auswahl {
            model: steuerung.antriebe; currentIndex: steuerung.antrieb
            onActivated: (i) => steuerung.setzeAntrieb(i)
            Accessible.name: "Antriebsart"
        }
        Knopf { Layout.fillWidth: true; text: "Ausgangswerte"; tipp: steuerung.tipps.ausgangswerte; onClicked: steuerung.setzeAusgangswerte() }
        RowLayout {
            Layout.fillWidth: true
            TextField {
                id: eigenerName
                Layout.fillWidth: true; implicitHeight: 32
                placeholderText: "Eigener Name"; font.pixelSize: Stil.normal; maximumLength: 40
                onAccepted: steuerung.sichereFahrzeug(text)
            }
            Knopf { text: "Sichern"; onClicked: steuerung.sichereFahrzeug(eigenerName.text) }
        }
    }
}
