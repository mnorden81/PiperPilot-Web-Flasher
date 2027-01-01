# PiperPilot Web-Flasher

Firmware für die RC-Module direkt aus dem Browser aufspielen (Chrome oder Edge am PC, USB-Kabel genügt).

**Seite:** https://mnorden81.github.io/PiperPilot-Web-Flasher/

| Modul | Repo | Boards |
|---|---|---|
| RC-Multiswitch | [RC-Multiswitch-ESP32-S3](https://github.com/mnorden81/RC-Multiswitch-ESP32-S3) | ESP32-S3, ESP32-C3, ESP32 (Basis/TXRX) |
| RC-Multiswitch-Sound | [RC-Multiswitch-Sound-ESP32-S3](https://github.com/mnorden81/RC-Multiswitch-Sound-ESP32-S3) | ESP32-S3 (auch für [RC-Sound-SD](https://github.com/mnorden81/RC-Sound-SD-ESP32-S3), die Platine wird erkannt) |
| Sound Mini | [ESP32-Sound-Mini-S3](https://github.com/mnorden81/ESP32-Sound-Mini-S3) | ESP32-S3-Zero, ESP32-C3 Pro Mini |
| Sound-Basis | [ESP32-Sound-Basis_Ziege-One](https://github.com/mnorden81/ESP32-Sound-Basis_Ziege-One) | ESP32 |
| CRSF-Router S3 | [RC-CRSF-Router-ESP32-S3](https://github.com/mnorden81/RC-CRSF-Router-ESP32-S3) | ESP32-S3-Zero |
| CRSF-Link (ESP-NOW) | [ESP32_ESP-NOW_CRSF-Link](https://github.com/mnorden81/ESP32_ESP-NOW_CRSF-Link) | ESP32-S3, ESP32-C3, ESP32 |
| CRSF-Router8 | [RC-CRSF-Router-RP2350](https://github.com/mnorden81/RC-CRSF-Router-RP2350) | RP2350-Zero (UF2-Download) |

## Neue Versionen kommen automatisch

Der Flasher bietet je Modul **das neueste veröffentlichte Release** an. Die Releases entstehen von selbst:

1. Eine Firmware-Änderung mit neuer Version (oberste Zeile `## vX.YY` in der `CHANGELOG.md`) wird in `main` gemergt.
2. Die Firmware-Action baut sie, legt das Release `vX.YY` an und hängt die Dateien an (dauert ein paar Minuten).
3. Der Flasher holt es beim nächsten Lauf ab (einmal pro Woche, montags gegen 4 Uhr). Sofort: hier unter **Actions → Web-Flasher veröffentlichen → Run workflow**.

Ist die Version schon freigegeben, passiert nichts. Eine Freigabe wird nie überschrieben.

Von Hand freigeben geht auch: im Modul-Repo **Releases → Draft a new release**, Tag z. B. `v1.14` eintippen, **Publish release**. Die Action hängt die Dateien dann an.

## Vorschau (Weboberfläche und Lua-Menü)

Jedes Modul hat neben „Installieren“ den Knopf **Vorschau**. Er zeigt den Prüfstand des Modul-Repos (`pruefstand/pruefstand.html`) genau aus dem Stand des angebotenen Releases: links die Weboberfläche, rechts das Lua-Menü am Sender, alles nur simuliert. Der Flasher kopiert die Datei bei jedem Lauf nach `vorschau/<modul>.html`; hat ein Release keinen Prüfstand, fehlt nur der Knopf.

## .bin herunterladen (Update per WLAN)

Jedes ESP32-Modul hat den Knopf **.bin herunterladen**. Er lädt die App-Datei (`<chip>-app.bin`) des gewählten Boards aus dem angebotenen Release, gespeichert als `<modul>-<chip>-<version>.bin`. Diese Datei lädt man auf der Weboberfläche des Moduls unter „Firmware-Update (OTA)“ hoch, ganz ohne USB-Kabel. Der RP2350-Router hat statt dessen „Anleitung & Download“ mit der `.uf2`-Datei.

## Einmalig einrichten

**Settings → Pages → Build and deployment → Source: „GitHub Actions“** wählen. Danach veröffentlicht die Action die Seite selbst.

## Technik

- `index.html`: die Seite, Flashen über [ESP Web Tools](https://github.com/esphome/esp-web-tools).
- Abschnitt „Werkzeuge“ in `index.html`: Links zur Sound-Aufbereitung (githack, `#mini` / `#pcm`) und zum Widget-Editor/Konverter (lvglmultisw-to-ng).
- `flasher.json`: Liste der Module und Boards.
- `tools/update.py`: holt die Releases über die GitHub-API und schreibt je Board ein Manifest und kopiert je Modul den Prüfstand für die Vorschau. Die Firmware wird als Einzelteile geflasht (Bootloader, Partitionen, boot_app0, App), nicht als Komplett-Image. So bleiben Einstellungen und Sounds erhalten, solange man beim Installieren „nicht löschen“ wählt.
- `.github/workflows/pages.yml`: baut und veröffentlicht die Seite (wöchentlich, bei Änderungen und auf Knopfdruck).

Die Release-Dateien der Modul-Repos heißen `<chip>-bootloader.bin`, `<chip>-partitions.bin`, `<chip>-boot_app0.bin`, `<chip>-app.bin` (`chip` = `esp32`, `esp32c3`, `esp32s3`) bzw. `rp2350.uf2`.

Autor: PiperPilot. Hardware der Basis-Module: Der RC-Modellbauer.
