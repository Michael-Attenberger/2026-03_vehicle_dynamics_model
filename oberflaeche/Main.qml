import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Dialogs
import QtQuick.Layouts
import QtQuick3D

ApplicationWindow {
    id: fenster
    width: 1440; height: 900
    minimumWidth: 1100; minimumHeight: 700
    visible: true
    title: "Fahrdynamik-Modell"
    color: Stil.grund
    palette { accent: Stil.fahrtA; highlight: Stil.fahrtA }

    property bool vier: true
    property int gross: 0
    property var modi: [0, 2, 3, 5]
    property int verstaerkung: 1
    readonly property bool frei: !steuerung.live && !steuerung.exportiert && !steuerung.rechnet && ablage.auftrag === ""

    function kamera(bild, nummer) { const m = modi.slice(); m[bild] = nummer; modi = m }
    function zeitText(t) { return t.toFixed(2).replace(".", ",") + " s" }

    // Die gemeinsamen 3D-Welten. Jede Ansicht zeigt sie mit ihrer eigenen Kamera.
    Szene { id: welt; spurSichtbar: spurAn.checked; verstaerkung: fenster.verstaerkung }
    Kraefte { id: kraftwelt; kraefte: kraefteAn.checked; schwimmwinkel: schwimmAn.checked }

    FrameAnimation {
        running: steuerung.spielt || steuerung.live
        onTriggered: steuerung.bild(frameTime)
    }

    // --- Tasten ---
    Repeater {
        model: 8
        Item {
            required property int index
            Shortcut { sequence: String(index + 1); onActivated: fenster.kamera(fenster.vier ? 0 : fenster.gross, index) }
        }
    }
    Shortcut { sequence: "Space"; enabled: fenster.frei; onActivated: steuerung.umschalten() }
    Shortcut { sequence: "Left"; enabled: fenster.frei; onActivated: steuerung.einzelbild(-1) }
    Shortcut { sequence: "Right"; enabled: fenster.frei; onActivated: steuerung.einzelbild(1) }

    // --- Bausteine ---
    component Titel: Text { font { pixelSize: Stil.klein; bold: true; letterSpacing: 0.6 } color: Stil.textLeise; topPadding: 8 }
    component Knopf: Button {
        id: knopf
        property color farbe: Stil.flaeche
        readonly property bool dunkel: farbe !== Stil.flaeche
        font.pixelSize: Stil.normal
        implicitHeight: 30
        leftPadding: 12; rightPadding: 12
        focusPolicy: Qt.TabFocus
        contentItem: Text {
            text: knopf.text; font: knopf.font
            color: knopf.dunkel ? "white" : Stil.text
            opacity: knopf.enabled ? 1 : 0.45
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 5
            color: knopf.dunkel ? knopf.farbe : knopf.checked ? "#dbe8f8" : Stil.flaeche
            opacity: !knopf.enabled ? 0.5 : knopf.down ? 0.75 : knopf.hovered ? 0.9 : 1
            border { width: knopf.visualFocus ? 2 : 1; color: knopf.visualFocus || knopf.checked ? Stil.fahrtA : knopf.dunkel ? "transparent" : Stil.rand }
        }
    }
    component Haken: CheckBox {
        id: haken
        font.pixelSize: Stil.normal
        implicitHeight: 26
        padding: 2
        focusPolicy: Qt.TabFocus
        indicator: Rectangle {
            x: 2; anchors.verticalCenter: parent.verticalCenter
            width: 17; height: 17; radius: 3
            color: haken.checked ? Stil.fahrtA : Stil.flaeche
            border { width: haken.visualFocus ? 2 : 1; color: haken.checked || haken.visualFocus ? Stil.fahrtA : "#9aa0a8" }
            Text { anchors.centerIn: parent; visible: haken.checked; text: "✓"; color: "white"; font { pixelSize: 13; bold: true } }
        }
        contentItem: Text { leftPadding: 24; text: haken.text; font: haken.font; color: Stil.text; verticalAlignment: Text.AlignVCenter }
    }
    component Auswahl: ComboBox {
        Layout.fillWidth: true
        implicitHeight: 30
        font.pixelSize: Stil.normal
        focusPolicy: Qt.TabFocus
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        // ===== Linke Spalte: einstellen =====
        Rectangle {
            Layout.preferredWidth: 306; Layout.fillHeight: true
            color: Stil.flaeche
            ColumnLayout {
                anchors.fill: parent
                spacing: 0
                ScrollView {
                    id: rolle
                    Layout.fillWidth: true; Layout.fillHeight: true
                    contentWidth: availableWidth
                    enabled: fenster.frei
                    ColumnLayout {
                        x: 14; width: rolle.availableWidth - 28
                        spacing: 6

                        Titel { text: "FAHRZEUG" }
                        Auswahl {
                            model: steuerung.fahrzeuge
                            currentIndex: steuerung.fahrzeuge.indexOf(steuerung.fahrzeug)
                            onActivated: steuerung.setzeFahrzeug(currentText)
                            Accessible.name: "Fahrzeug"
                        }
                        Knopf {
                            id: mehr
                            Layout.fillWidth: true
                            checkable: true
                            text: checked ? "▾ Fahrzeugdaten" : "▸ Fahrzeugdaten ändern"
                        }
                        ColumnLayout {
                            visible: mehr.checked
                            Layout.fillWidth: true
                            spacing: 6
                            Repeater {
                                model: steuerung.reglerListe
                                Zahlenfeld {
                                    Layout.fillWidth: true
                                    wert: steuerung.reglerWerte[modelData.schluessel]
                                    onEingabe: (t) => steuerung.setzeRegler(modelData.schluessel, t)
                                }
                            }
                            Text { text: "Antriebsart"; font.pixelSize: Stil.normal; color: Stil.text }
                            Auswahl {
                                model: ["Vorderräder", "Hinterräder", "Allrad"]
                                currentIndex: steuerung.antriebe.indexOf(steuerung.reglerWerte["antrieb"])
                                onActivated: (i) => steuerung.setzeRegler("antrieb", steuerung.antriebe[i])
                                Accessible.name: "Antriebsart"
                            }
                            Knopf { Layout.fillWidth: true; text: "Ausgangswerte"; onClicked: steuerung.ausgangswerteSetzen() }
                            RowLayout {
                                Layout.fillWidth: true
                                TextField {
                                    id: eigenerName
                                    Layout.fillWidth: true; Layout.preferredHeight: 30
                                    placeholderText: "Eigener Name"; font.pixelSize: Stil.normal; maximumLength: 40
                                    onAccepted: steuerung.speichereFahrzeug(text)
                                }
                                Knopf { text: "Sichern"; onClicked: steuerung.speichereFahrzeug(eigenerName.text) }
                            }
                        }

                        Titel { text: "FAHRBAHN" }
                        GridLayout {
                            columns: 2; Layout.fillWidth: true; columnSpacing: 10; rowSpacing: 4
                            Text { text: steuerung.manoever === "kreis" || steuerung.manoever === "kurve" ? "innen" : "links"; font.pixelSize: Stil.normal; color: Stil.text }
                            Auswahl {
                                model: steuerung.belaege; currentIndex: steuerung.belaege.indexOf(steuerung.links)
                                onActivated: steuerung.setzeFahrbahn("links", currentText)
                                Accessible.name: "Fahrbahn links"
                            }
                            Text { text: steuerung.manoever === "kreis" || steuerung.manoever === "kurve" ? "außen" : "rechts"; font.pixelSize: Stil.normal; color: Stil.text }
                            Auswahl {
                                model: steuerung.belaege; currentIndex: steuerung.belaege.indexOf(steuerung.rechts)
                                onActivated: steuerung.setzeFahrbahn("rechts", currentText)
                                Accessible.name: "Fahrbahn rechts"
                            }
                        }

                        Titel { text: "MANÖVER" }
                        Auswahl {
                            model: steuerung.manoeverNamen
                            currentIndex: steuerung.manoeverNummer
                            onActivated: (i) => steuerung.setzeManoever(i)
                            Accessible.name: "Manöver"
                        }
                        Repeater {
                            model: steuerung.parameterListe
                            Zahlenfeld {
                                Layout.fillWidth: true
                                wert: steuerung.parameterWerte[modelData.schluessel] ?? 0
                                gesperrt: modelData.schluessel === "lenkrad" && steuerung.lenkradAuto
                                onEingabe: (t) => steuerung.setzeParameter(modelData.schluessel, t)
                            }
                        }
                        Haken {
                            visible: steuerung.manoever === "sprung"
                            text: "Lenkwinkel für 4 m/s² berechnen"
                            checked: steuerung.lenkradAuto
                            onToggled: steuerung.setzeLenkradAuto(checked)
                        }
                        Haken {
                            visible: steuerung.hatAbs
                            text: "ABS eingeschaltet"
                            checked: steuerung.absAn
                            onToggled: steuerung.setzeAbs(checked)
                        }

                        Titel { text: "ANZEIGEN" }
                        Haken { id: kraefteAn; text: "Kräfte an den Rädern (Fahrt A)"; checked: true }
                        Haken { id: schwimmAn; text: "Schwimmwinkel (Fahrt A)"; checked: true }
                        Haken { id: spurAn; text: "Reifenspuren"; checked: true }
                        Haken { text: "Draufsicht dreht mit"; onToggled: steuerung.setzeDrehtMit(checked) }
                        RowLayout {
                            Layout.fillWidth: true; Layout.bottomMargin: 10
                            Text { Layout.fillWidth: true; text: "Neigung zeichnen"; font.pixelSize: Stil.normal; color: Stil.text }
                            Repeater {
                                model: 3
                                Knopf {
                                    required property int index
                                    text: (index + 1) + "x"; leftPadding: 9; rightPadding: 9
                                    checked: fenster.verstaerkung === index + 1
                                    onClicked: fenster.verstaerkung = index + 1
                                }
                            }
                        }
                    }
                }
                Rectangle { Layout.fillWidth: true; height: 1; color: Stil.rand }
                ColumnLayout {
                    Layout.margins: 12
                    spacing: 8
                    Knopf {
                        Layout.fillWidth: true; implicitHeight: 36
                        farbe: steuerung.live ? Stil.fehler : Stil.fahrtA; font.bold: true
                        enabled: !steuerung.exportiert && !steuerung.rechnet
                        text: steuerung.live ? "Fahrt beenden (Esc)" : steuerung.manoever === "frei" ? "Freie Fahrt starten" : "Fahrt A berechnen"
                        onClicked: steuerung.live ? steuerung.liveBeenden() : steuerung.berechne("A")
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        Knopf {
                            Layout.fillWidth: true; implicitHeight: 36
                            farbe: "#c4500f"; font.bold: true
                            enabled: fenster.frei
                            text: steuerung.manoever === "frei" ? "Als Fahrt B wiederholen" : "Fahrt B berechnen"
                            onClicked: steuerung.berechne("B")
                        }
                        Knopf {
                            visible: steuerung.fahrtB.kurz !== undefined; enabled: fenster.frei
                            text: "✕"; implicitHeight: 36
                            Accessible.name: "Fahrt B entfernen"
                            onClicked: steuerung.entferneB()
                        }
                    }
                }
            }
        }
        Rectangle { width: 1; Layout.fillHeight: true; color: Stil.rand }

        // ===== Rechte Seite: zeigen =====
        ColumnLayout {
            Layout.fillWidth: true; Layout.fillHeight: true
            Layout.margins: 8
            spacing: 6

            RowLayout {
                Layout.fillWidth: true
                spacing: 6
                Knopf { text: "1 Bild"; checked: !fenster.vier; onClicked: fenster.vier = false }
                Knopf { text: "4 Bilder"; checked: fenster.vier; onClicked: fenster.vier = true }
                Item { Layout.fillWidth: true }
                Knopf { text: "Bild"; enabled: fenster.frei; onClicked: steuerung.bildSpeichern("Ansicht"); ToolTip.visible: hovered; ToolTip.text: "3D-Ansicht als PNG speichern" }
                Knopf { text: "Diagramme"; enabled: fenster.frei; onClicked: steuerung.bildSpeichern("Diagramme"); ToolTip.visible: hovered; ToolTip.text: "Beide Diagramme als PNG speichern" }
                Knopf { text: "Video"; enabled: fenster.frei; onClicked: steuerung.videoStarten(); ToolTip.visible: hovered; ToolTip.text: "Animation als MP4 speichern, in der gewählten Ansicht und Geschwindigkeit" }
                Knopf { text: "Messwerte"; enabled: fenster.frei; onClicked: steuerung.speichereCsv(); ToolTip.visible: hovered; ToolTip.text: "Alle Größen als CSV speichern, dazu die Einstellungen als JSON" }
                Knopf { text: "Fahrt laden"; enabled: fenster.frei; onClicked: ladeDialog.open() }
                Knopf { text: "Ordner"; onClicked: ordnerMenue.open()
                    Menu {
                        id: ordnerMenue; y: parent.height
                        MenuItem { text: "Ordner öffnen"; onTriggered: steuerung.ordnerOeffnen() }
                        MenuItem { text: "Anderen Ordner wählen …"; onTriggered: ordnerDialog.open() }
                    }
                    ToolTip.visible: hovered; ToolTip.text: "Speicherort: " + steuerung.ordnerName }
                Knopf { text: "Hilfe"; onClicked: hilfe.open() }
            }

            Item {
                Layout.fillWidth: true; Layout.fillHeight: true
                Bildwand {
                    id: wand
                    anchors.fill: parent
                    visible: !steuerung.exportiert
                    szene: welt; kraefte: kraftwelt
                    vier: fenster.vier; gross: fenster.gross; modi: fenster.modi
                    verstaerkung: fenster.verstaerkung
                    onKameraGewaehlt: (b, n) => fenster.kamera(b, n)
                    onUmschalten: (b) => { fenster.gross = b; fenster.vier = !fenster.vier }
                }
                Rectangle {
                    anchors.fill: parent; visible: steuerung.exportiert; color: "#20242a"
                    ColumnLayout {
                        anchors.centerIn: parent; spacing: 14
                        Text { Layout.alignment: Qt.AlignHCenter; text: "Video wird gespeichert … " + Math.round(100 * steuerung.exportAnteil) + " %"; color: "white"; font.pixelSize: 20 }
                        ProgressBar { Layout.preferredWidth: 360; value: steuerung.exportAnteil }
                        Text { Layout.alignment: Qt.AlignHCenter; text: "Bitte das Fenster nicht minimieren, sonst pausiert der Export."; color: "#c8ced6"; font.pixelSize: Stil.normal }
                        Knopf { Layout.alignment: Qt.AlignHCenter; text: "Abbrechen"; onClicked: steuerung.videoAbbrechen() }
                    }
                }
            }

            // Zeitleiste
            RowLayout {
                Layout.fillWidth: true
                spacing: 6
                enabled: fenster.frei
                Knopf { text: "⏮"; onClicked: steuerung.setzeZeit(0); Accessible.name: "Zum Anfang" }
                Knopf { text: "◀"; autoRepeat: true; onClicked: steuerung.einzelbild(-1); Accessible.name: "Ein Bild zurück" }
                Knopf { text: steuerung.spielt ? "Pause" : "Start"; Layout.preferredWidth: 74; farbe: Stil.fahrtA; onClicked: steuerung.umschalten() }
                Knopf { text: "▶"; autoRepeat: true; onClicked: steuerung.einzelbild(1); Accessible.name: "Ein Bild vor" }
                Slider {
                    Layout.fillWidth: true
                    from: 0; to: Math.max(0.01, steuerung.dauer); value: steuerung.zeit
                    focusPolicy: Qt.NoFocus
                    onMoved: steuerung.setzeZeit(value)
                    Accessible.name: "Zeitleiste"
                }
                Text {
                    text: fenster.zeitText(steuerung.zeit) + " / " + fenster.zeitText(steuerung.dauer)
                    font { pixelSize: Stil.normal; features: { "tnum": 1 } } color: Stil.text
                }
                Text { text: "Tempo"; font.pixelSize: Stil.normal; color: Stil.textLeise; leftPadding: 8 }
                Slider {
                    Layout.preferredWidth: 110
                    from: 0.1; to: 1; stepSize: 0.1; value: steuerung.tempo
                    focusPolicy: Qt.NoFocus
                    onMoved: steuerung.setzeTempo(value)
                    Accessible.name: "Wiedergabe-Geschwindigkeit"
                }
                Text { Layout.preferredWidth: 30; text: steuerung.tempo.toFixed(1).replace(".", ",") + "x"; font.pixelSize: Stil.normal; color: Stil.text }
            }

            // Diagramme
            RowLayout {
                id: diagramme
                Layout.fillWidth: true
                Layout.preferredHeight: Math.max(195, fenster.height * 0.26)
                Layout.maximumHeight: Layout.preferredHeight
                spacing: 6
                Diagramm { id: d1; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1; radius: 4; border.color: Stil.rand; groesse: "Querbeschleunigung" }
                Diagramm { id: d2; Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredWidth: 1; radius: 4; border.color: Stil.rand; groesse: "Radlasten" }
            }

            // Ergebnis in Worten
            Rectangle {
                Layout.fillWidth: true
                implicitHeight: ergebnis.implicitHeight + 12
                radius: 4; color: Stil.flaeche; border.color: steuerung.fehler ? Stil.fehler : Stil.rand
                Column {
                    id: ergebnis
                    anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 10 }
                    spacing: 3
                    component Satz: Row {
                        id: satz
                        property string name
                        property color farbe
                        property var fahrt
                        width: parent.width; spacing: 8
                        visible: fahrt.kurz !== undefined
                        Rectangle { width: 10; height: 10; radius: 5; color: satz.farbe; y: 4 }
                        Text {
                            width: satz.width - 20; wrapMode: Text.WordWrap; font.pixelSize: Stil.normal; color: Stil.text
                            textFormat: Text.PlainText
                            text: "Fahrt " + satz.name + " (" + (satz.fahrt.kurz ?? "") + "): " + (satz.fahrt.ergebnis ?? "")
                        }
                    }
                    Satz { name: "A"; farbe: Stil.fahrtA; fahrt: steuerung.fahrtA }
                    Satz { name: "B"; farbe: Stil.fahrtB; fahrt: steuerung.fahrtB }
                    Text {
                        visible: steuerung.meldung !== ""
                        width: parent.width; wrapMode: Text.WordWrap; textFormat: Text.PlainText
                        text: (steuerung.fehler ? "⚠ " : "") + steuerung.meldung
                        font { pixelSize: Stil.normal; bold: steuerung.fehler } color: steuerung.fehler ? Stil.fehler : Stil.textLeise
                    }
                }
            }
        }
    }

    // --- Bilder und Videos in fester Größe, unabhängig vom Fenster ---
    Item {
        id: ablage
        // liegt hinter allem anderen und ist nie zu sehen
        z: -1
        property string auftrag: ""
        property int warten: 0
        readonly property real teiler: Screen.devicePixelRatio
        Loader {
            id: flaeche
            active: steuerung.exportiert || ablage.auftrag === "png-Ansicht"
            sourceComponent: Rectangle {
                width: 1920 / ablage.teiler; height: 1080 / ablage.teiler
                color: "#20242a"
                Bildwand {
                    anchors.fill: parent
                    szene: welt; kraefte: kraftwelt; bedienbar: false
                    vier: fenster.vier; gross: fenster.gross; modi: fenster.modi
                    verstaerkung: fenster.verstaerkung; frei: wand.freieKamera()
                }
            }
        }
        Loader {
            id: papier
            active: ablage.auftrag === "png-Diagramme"
            sourceComponent: Rectangle {
                width: 1000; height: 640; color: "white"
                ColumnLayout {
                    anchors { fill: parent; margins: 16 }
                    Text { Layout.fillWidth: true; wrapMode: Text.WordWrap; font { pixelSize: 16; bold: true } color: Stil.text
                        text: steuerung.fahrtA.manoever + "  ·  A: " + steuerung.fahrtA.kurz + (steuerung.fahrtB.kurz ? "  ·  B: " + steuerung.fahrtB.kurz : "") }
                    Diagramm { Layout.fillWidth: true; Layout.fillHeight: true; bedienbar: false; groesse: d1.groesse }
                    Diagramm { Layout.fillWidth: true; Layout.fillHeight: true; bedienbar: false; groesse: d2.groesse }
                }
            }
        }
        function holen() {
            const was = auftrag
            const ziel = was === "png-Diagramme" ? papier.item : flaeche.item
            // Qt rechnet die Größe noch mit der Bildschirmauflösung hoch, deshalb hier teilen
            const groesse = was === "png-Diagramme" ? Qt.size(2000 / teiler, 1280 / teiler) : Qt.size(1920 / teiler, 1080 / teiler)
            // Die Fläche muss bestehen bleiben, bis das Bild da ist. Erst dann wird der Auftrag gelöscht.
            const ok = ziel && ziel.grabToImage((r) => {
                ablage.auftrag = ""
                was === "video" ? steuerung.nimmVideobild(r.image) : steuerung.nimmPng(r.image)
            }, groesse)
            if (!ok) { auftrag = ""; steuerung.keinBild() }
        }
        // Ein paar Bilder warten, bis neu geladene Szenen fertig aufgebaut sind
        FrameAnimation {
            running: ablage.warten > 0
            onTriggered: { fenster.update(); if (--ablage.warten === 0) ablage.holen() }
        }
        Connections {
            target: steuerung
            function onBildAnfordern(was) {
                ablage.auftrag = was
                ablage.warten = was === "video" && steuerung.exportAnteil > 0 ? 1 : 20
            }
        }
    }

    Hilfe {
        id: hilfe
        anchors.centerIn: parent
        width: Math.min(820, fenster.width - 80); height: fenster.height - 100
    }
    FileDialog {
        id: ladeDialog
        title: "Gespeicherte Fahrt öffnen"
        nameFilters: ["Fahrt (*.json)"]
        onAccepted: steuerung.ladeFahrt(selectedFile)
    }
    FolderDialog { id: ordnerDialog; title: "Ordner für Ergebnisse"; onAccepted: steuerung.setzeOrdner(selectedFolder) }

    Component.onCompleted: steuerung.berechne("A")
}
