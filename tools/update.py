#!/usr/bin/env python3
"""Baut die Web-Flasher-Seite nach _site/.

Holt fuer jedes Modul aus flasher.json das neueste veroeffentlichte Release
(GitHub-API "releases/latest", also keine Entwuerfe und keine Vorabversionen),
laedt die angehaengten Firmware-Teile und schreibt je Modul und Board ein
Manifest fuer ESP Web Tools sowie firmware/modules.json fuer die Seite.
Die App-Datei (<chip>-app.bin) steht zusaetzlich als Download fuer das
Update per WLAN bereit (Feld "bin"). Dazu kommt je Modul der Pruefstand (pruefstand/pruefstand.html) genau aus
dem Stand dieses Releases als vorschau/<id>.html (Knopf "Vorschau").

Aufruf:  python3 tools/update.py [ausgabeordner]
Umgebung: GITHUB_TOKEN (optional, sonst gilt das Limit von 60 Abfragen/Stunde)
"""
import json, os, shutil, sys, urllib.request, urllib.error
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site"))
STATIC = ["index.html", "img"]

# Chip -> Name fuer ESP Web Tools und Adresse des Bootloaders
CHIPS = {
    "esp32":   ("ESP32",    0x1000),
    "esp32c3": ("ESP32-C3", 0x0),
    "esp32s3": ("ESP32-S3", 0x0),
}
PARTS = [("bootloader", None), ("partitions", 0x8000), ("boot_app0", 0xE000), ("app", 0x10000)]


def api(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "web-flasher-update"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "web-flasher-update"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)


def main():
    cfg = json.load(open(os.path.join(ROOT, "flasher.json"), encoding="utf-8"))
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for item in STATIC:
        src = os.path.join(ROOT, item)
        (shutil.copytree if os.path.isdir(src) else shutil.copy2)(src, os.path.join(OUT, item))

    result = []
    for mod in cfg["modules"]:
        entry = {k: mod[k] for k in mod if k != "boards"}
        entry["boards"] = []
        try:
            rel = api(f"https://api.github.com/repos/{mod['repo']}/releases/latest")
        except urllib.error.HTTPError as e:
            print(f"{mod['id']}: kein Release ({e.code})")
            rel = None
        assets = {a["name"]: a["browser_download_url"] for a in (rel or {}).get("assets", [])}
        if rel:
            entry["version"] = rel["tag_name"]
            entry["date"] = rel.get("published_at", "")[:10]
            entry["release_url"] = rel["html_url"]
            src = f"https://raw.githubusercontent.com/{mod['repo']}/{rel['tag_name']}/pruefstand/pruefstand.html"
            try:
                os.makedirs(os.path.join(OUT, "vorschau"), exist_ok=True)
                download(src, os.path.join(OUT, "vorschau", mod["id"] + ".html"))
                entry["preview"] = f"vorschau/{mod['id']}.html"
            except urllib.error.HTTPError as e:
                print(f"{mod['id']}: keine Vorschau ({e.code})")
        for b in mod["boards"]:
            chip = b["chip"]
            board = {"chip": chip, "label": b["label"]}
            d = os.path.join(OUT, "firmware", mod["id"], chip)
            if mod.get("uf2"):
                if "rp2350.uf2" in assets:
                    os.makedirs(d, exist_ok=True)
                    download(assets["rp2350.uf2"], os.path.join(d, "firmware.uf2"))
                    board["uf2"] = f"firmware/{mod['id']}/{chip}/firmware.uf2"
            else:
                names = [f"{chip}-{p}.bin" for p, _ in PARTS]
                if all(n in assets for n in names):
                    os.makedirs(d, exist_ok=True)
                    family, boot = CHIPS[chip]
                    parts = []
                    for (p, off), n in zip(PARTS, names):
                        download(assets[n], os.path.join(d, n))
                        parts.append({"path": n, "offset": boot if off is None else off})
                    manifest = {
                        "name": f"{mod['name']} {entry['version']}",
                        "version": entry["version"],
                        "new_install_prompt_erase": True,
                        "builds": [{"chipFamily": family, "parts": parts}],
                    }
                    json.dump(manifest, open(os.path.join(d, "manifest.json"), "w"), indent=2)
                    board["manifest"] = f"firmware/{mod['id']}/{chip}/manifest.json"
                    # Knopf ".bin herunterladen": die App-Datei fuer das Update per WLAN
                    board["bin"] = f"firmware/{mod['id']}/{chip}/{chip}-app.bin"
            entry["boards"].append(board)
        ok = sum(1 for b in entry["boards"] if "manifest" in b or "uf2" in b)
        pv = ", Vorschau" if "preview" in entry else ""
        print(f"{mod['id']}: {entry.get('version', '-')} ({ok}/{len(entry['boards'])} Boards{pv})")
        result.append(entry)

    os.makedirs(os.path.join(OUT, "firmware"), exist_ok=True)
    json.dump({"generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "modules": result},
              open(os.path.join(OUT, "firmware", "modules.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    open(os.path.join(OUT, ".nojekyll"), "w").close()


if __name__ == "__main__":
    main()
