# Grünland

Entspanntes Solo-Aufbauspiel auf Hexfeldern: Wüste bewässern, kultivieren, besiedeln.

## Aufbau

- `site/` – das Spiel (wird bei jedem Push auf `main` per GitHub Pages veröffentlicht)
  - `index.html` – komplettes Spiel in einer Datei
  - `tiles/` – aufbereitete Kacheln (WebP) und `meta.json` (Größe und Ankerpunkt je Kachel)
- `quellen/<gelände>/` – Rohbilder aus Gemini/Nano Banana, benannt `<gelände>_<gebäude>.png`
  (z. B. `quellen/fluss/fluss_muehle.png`). Werden nicht veröffentlicht.
- `tools/` – Python-Skripte zum Aufbereiten der Rohbilder
  - `tiles.json` – Liste aller Kacheln (Quelle → Name)
  - `build_tiles.py` – `python3 tools/build_tiles.py --all` baut alle Kacheln neu, `… NAME` nur einzelne
  - `extpos.py` – sucht freie Plätze für Zisterne und Gemüsegarten auf Wohnhaus-Kacheln
  - `make_sw.py` – erzeugt `site/sw.js` (Offline-Cache); läuft automatisch im Deployment

## Offline / App

Die Seite ist eine PWA: Manifest, Icons und ein Service Worker, der beim ersten Besuch alle Dateien
(Spiel, Kacheln, Schriften) zwischenspeichert. Danach läuft das Spiel komplett ohne Netz und lässt sich
auf dem Handy über „Zum Startbildschirm hinzufügen“ bzw. „App installieren“ installieren.

## Kachel-Namen

Gelände: `wueste`, `steppe`, `grasland`, `oase`, `fels`, `fluss`
Gebäude: `brunnen`, `teich`, `zelt`, `lehmhaus`, `hofhaus`, `acker`, `wald`, `hain`, `muehle`
Mühlen mit animierten Flügeln zusätzlich: `<gelände>_muehle_ohne` (ohne Flügel).
