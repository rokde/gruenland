# Grünland

Entspanntes Solo-Aufbauspiel auf Hexfeldern: Wüste bewässern, kultivieren, besiedeln.

## Aufbau

- `site/` – das Spiel (wird bei jedem Push auf `main` per GitHub Pages veröffentlicht)
  - `index.html` – komplettes Spiel in einer Datei
  - `tiles/` – aufbereitete Kacheln (WebP) und `meta.json` (Größe und Ankerpunkt je Kachel)
- `quellen/<gelände>/` – Rohbilder aus Gemini/Nano Banana, benannt `<gelände>_<gebäude>.png`
  (z. B. `quellen/fluss/fluss_muehle.png`). Werden nicht veröffentlicht.
- `tools/` – Python-Skripte zum Aufbereiten der Rohbilder (Vermessen, Normalisieren, weicher Rand)

## Kachel-Namen

Gelände: `wueste`, `steppe`, `grasland`, `oase`, `fels`, `fluss`
Gebäude: `brunnen`, `teich`, `zelt`, `lehmhaus`, `hofhaus`, `acker`, `wald`, `hain`, `muehle`
Mühlen mit animierten Flügeln zusätzlich: `<gelände>_muehle_ohne` (ohne Flügel).
