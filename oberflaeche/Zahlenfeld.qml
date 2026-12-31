import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

// Beschriftung, Regler und Eingabefeld für eine Zahl
ColumnLayout {
    id: feld
    required property var modelData
    property real wert: 0
    property bool gesperrt: false
    signal eingabe(string text)
    spacing: 0
    readonly property string alsText: wert.toFixed(modelData.stellen).replace(".", ",")

    RowLayout {
        Layout.fillWidth: true
        spacing: 4
        Text {
            Layout.fillWidth: true
            text: feld.modelData.name; font.pixelSize: Stil.normal; color: Stil.text; wrapMode: Text.WordWrap
        }
        TextField {
            id: text
            Layout.preferredWidth: 62; Layout.preferredHeight: 26
            enabled: !feld.gesperrt
            text: feld.alsText
            horizontalAlignment: Text.AlignRight
            font.pixelSize: Stil.normal
            selectByMouse: true
            Accessible.name: feld.modelData.name
            onEditingFinished: {
                if (text !== feld.alsText) feld.eingabe(text)
                text = Qt.binding(() => feld.alsText)
            }
        }
        Text { Layout.preferredWidth: 62; text: feld.modelData.einheit; font.pixelSize: Stil.klein; color: Stil.textLeise }
    }
    Slider {
        Layout.fillWidth: true; Layout.preferredHeight: 20
        enabled: !feld.gesperrt
        from: feld.modelData.min; to: feld.modelData.max; stepSize: feld.modelData.schritt
        value: feld.wert
        focusPolicy: Qt.TabFocus
        Accessible.name: feld.modelData.name
        onMoved: feld.eingabe(value.toFixed(3))
    }
}
