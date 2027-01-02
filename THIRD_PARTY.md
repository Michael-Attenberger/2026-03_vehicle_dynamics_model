# Fremde Software und ihre Lizenzen

Das Projekt steht unter der [GPL-3.0-only](LICENSE). Es benutzt die hier genannte Software anderer Hersteller. Nichts davon liegt in diesem Repo, `pip` lädt die Pakete bei der [Installation](README.md#installieren). Die genauen Versionen stehen in den drei `requirements`-Dateien.

Stand: 02.01.2027. Die Lizenzen stammen aus den Angaben der installierten Pakete und aus der [Qt-Dokumentation](https://doc.qt.io/qt-6/licensing.html).

## Qt

Qt 6.12 kommt mit den Paketen PySide6_Essentials, PySide6_Addons und shiboken6 (6.12.1) von The Qt Company. Alle drei Oberflächen brauchen es. Jedes Modul gibt es auch unter einer kaufbaren Lizenz, benutzt wird hier die freie.

| Modul | Wofür | Freie Lizenz |
|---|---|---|
| [Qt Quick 3D](https://doc.qt.io/qt-6/qtquick3d-index.html) | 3D-Szene | **nur GPLv3** |
| [Qt Graphs](https://doc.qt.io/qt-6/qtgraphs-index.html) | Diagramme | **nur GPLv3** |
| Qt Core, Qt GUI, Qt Qml | Grundlagen | LGPLv3 oder GPLv2 |
| Qt Quick mit Layouts und Shapes | Aufbau der Oberfläche, Instrumente | LGPLv3 oder GPLv2 |
| Qt Quick Controls mit Stil FluentWinUI3, Qt Quick Dialogs | Bedienelemente | LGPLv3 oder GPLv2 |
| [Qt Multimedia](https://doc.qt.io/qt-6/qtmultimedia-index.html) | Video speichern | LGPLv3 oder GPLv2 |
| PySide6 und Shiboken | Qt in Python benutzen | LGPLv3, GPLv2 oder GPLv3 |

Wegen Qt Quick 3D und Qt Graphs steht das gesamte Projekt unter der GPLv3. Beide erlauben nur Version 3, deshalb `GPL-3.0-only` und nicht `GPL-3.0-or-later`.

Qt enthält selbst fremde Teile. Für das Video ist das vor allem [FFmpeg](https://doc.qt.io/qt-6/qtmultimedia-attribution-ffmpeg.html) (LGPLv2.1 oder neuer). Die vollständige Liste führt Qt unter [Third-Party Code Used in Qt](https://doc.qt.io/qt-6/licenses-used-in-qt.html).

## Berechnung

| Paket | Version | Lizenz |
|---|---|---|
| [NumPy](https://numpy.org) | 2.6.0 | BSD-3-Clause, einzelne Teile 0BSD, MIT und CC0-1.0 |
| [SciPy](https://scipy.org) | 1.18.1 | BSD-3-Clause |

## Nur für die Oberfläche Dear PyGui

| Paket | Version | Lizenz |
|---|---|---|
| [dearpygui](https://github.com/hoffstadt/DearPyGui) | 2.3.1 | MIT |

## Nur für die Oberfläche Flet

| Paket | Version | Lizenz |
|---|---|---|
| [flet](https://flet.dev), flet-desktop | 1.2.3 | Apache-2.0 |
| msgpack | 1.2.4 | Apache-2.0 |
| anyio | 4.17.0 | MIT |
| h11 | 0.16.0 | MIT |
| markdown-it-py | 4.4.0 | MIT |
| mdurl | 0.1.2 | MIT |
| repath | 0.9.0 | MIT |
| rich | 15.0.0 | MIT |
| six | 1.17.0 | MIT |
| httpcore | 1.0.9 | BSD-3-Clause |
| httpx | 0.29.0 | BSD-3-Clause |
| idna | 3.22 | BSD-3-Clause |
| oauthlib | 4.0.1 | BSD-3-Clause |
| Pygments | 2.21.1 | BSD-2-Clause |
| certifi | 2026.11.20 | MPL-2.0 |
| typing_extensions | 4.16.0 | PSF-2.0 |

Beim ersten Start mit Flet lädt das Programm zusätzlich das Anzeigeprogramm von Flet von GitHub. Es gehört zum Projekt Flet (Apache-2.0) und läuft als eigener Prozess.

## Wenn jemand ein fertiges Programmpaket weitergibt

Bisher gibt es nur den Quelltext, kein fertiges Paket. Wer eines baut und weitergibt, muss nach der GPLv3

- den vollständigen Quelltext genau dieser Fassung mitliefern oder den Link dazu nennen,
- diese Datei, die [LICENSE](LICENSE) und die Lizenztexte der enthaltenen Pakete beilegen,
- zulassen, dass andere das Programm ändern und weitergeben.
