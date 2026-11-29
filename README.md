# PiperPilot Web-Flasher

Firmware für die RC-Module direkt aus dem Browser aufspielen (Chrome oder Edge am PC, USB-Kabel genügt).

**Seite:** https://mnorden81.github.io/PiperPilot-Web-Flasher/

| Modul | Repo | Boards |
|---|---|---|
| RC-Multiswitch | [RC-Multiswitch-ESP32-S3](https://github.com/mnorden81/RC-Multiswitch-ESP32-S3) | ESP32-S3, ESP32-C3, ESP32 (Basis/TXRX) |
| RC-Multiswitch-Sound | [RC-Multiswitch-Sound-ESP32-S3](https://github.com/mnorden81/RC-Multiswitch-Sound-ESP32-S3) | ESP32-S3 |
| Sound Mini | [ESP32-Sound-Mini-S3](https://github.com/mnorden81/ESP32-Sound-Mini-S3) | ESP32-S3-Zero, ESP32-C3 Pro Mini |
| Sound-Basis | [ESP32-Sound-Basis_Ziege-One](https://github.com/mnorden81/ESP32-Sound-Basis_Ziege-One) | ESP32 |
| CRSF-Router S3 | [RC-CRSF-Router-ESP32-S3](https://github.com/mnorden81/RC-CRSF-Router-ESP32-S3) | ESP32-S3-Zero |
| CRSF-Link (ESP-NOW) | [ESP32_ESP-NOW_CRSF-Link](https://github.com/mnorden81/ESP32_ESP-NOW_CRSF-Link) | ESP32-S3, ESP32-C3, ESP32 |
| CRSF-Router8 | [RC-CRSF-Router-RP2350](https://github.com/mnorden81/RC-CRSF-Router-RP2350) | RP2350-Zero (UF2-Download) |

## Nur freigegebene Versionen

Der Flasher bietet je Modul **nur das neueste veröffentlichte Release** an. Was nur in `main` liegt, erscheint hier nicht.

**Eine Version freigeben** (z. B. nach dem Hardware-Test):

1. Im Modul-Repo rechts auf **Releases** → **Draft a new release**.
2. Bei **Choose a tag** die Version eintippen, z. B. `v5.05`, und **Create new tag** wählen.
3. Titel und kurze Beschreibung eintragen, **Publish release** klicken.
4. Die Firmware-Action baut die Firmware und hängt die Dateien an das Release (dauert ein paar Minuten).
5. Der Flasher holt sie beim nächsten Lauf ab (täglich gegen 4 Uhr). Sofort: hier unter **Actions → Web-Flasher veröffentlichen → Run workflow**.

## Einmalig einrichten

**Settings → Pages → Build and deployment → Source: „GitHub Actions“** wählen. Danach veröffentlicht die Action die Seite selbst.

## Technik

- `index.html`: die Seite, Flashen über [ESP Web Tools](https://github.com/esphome/esp-web-tools).
- `flasher.json`: Liste der Module und Boards.
- `tools/update.py`: holt die Releases über die GitHub-API und schreibt je Board ein Manifest. Die Firmware wird als Einzelteile geflasht (Bootloader, Partitionen, boot_app0, App), nicht als Komplett-Image. So bleiben Einstellungen und Sounds erhalten, solange man beim Installieren „nicht löschen“ wählt.
- `.github/workflows/pages.yml`: baut und veröffentlicht die Seite (täglich, bei Änderungen und auf Knopfdruck).

Die Release-Dateien der Modul-Repos heißen `<chip>-bootloader.bin`, `<chip>-partitions.bin`, `<chip>-boot_app0.bin`, `<chip>-app.bin` (`chip` = `esp32`, `esp32c3`, `esp32s3`) bzw. `rp2350.uf2`.

Autor: PiperPilot. Hardware der Basis-Module: Der RC-Modellbauer.
