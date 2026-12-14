# Anita Weihnachtsfeier 2026 – virtueller Raum

Eigene WorkAdventure-Karte in Anita-CI für die Online-Weihnachtsfeier des Teams.

## Dateien

- `build_map.py` – erzeugt die Karte aus Code (PIL). Zeichnet Boden, Möbel, Schilder, Baum, Tilesets und schreibt `docs/map.json` (Tiled-JSON) samt Tileset-PNGs. Farben, Schriften und Radien folgen dem Anita-CI-Skill (Navy `#001935`, Deep Orange `#ff4f17`, Shell White `#F4F4F4`; Work Sans und IvyOra Display).
- `docs/` – alles, was öffentlich gehostet wird: `map.json`, `tiles_*.png`, `marker.png`, `index.html` (Einladungsseite), `preview.png`.
- `serve.py` – lokaler Testserver mit CORS-Headern (`python3 serve.py 8765`).
- `assets/` – gerenderte Logos (Quelle: Anita-CI-Skill).

## Neu bauen

```bash
python3 build_map.py
```

## Veröffentlichen (GitHub Pages)

Repository mit Pages aus dem Ordner `docs/` (Branch `main`). Danach ist der Raum erreichbar unter:

```
https://play.workadventu.re/_/global/<pages-host>/<repo>/map.json
```

Der Pfad `_/global/` ist die „Public URL“ von WorkAdventure: kein Konto nötig, kostenlos, bis zu 10 Personen gleichzeitig; jede Person mit dem Link kann den Raum betreten. Der Host muss die Karte per HTTPS mit `Access-Control-Allow-Origin: *` ausliefern (GitHub Pages tut das).

## Zonen in der Karte

| Zone | Mechanik |
| --- | --- |
| Bühne | Jitsi-Raum `anita-weihnachtsfeier-2026-buehne`, Leertaste zum Betreten |
| Leinwand (oberer Bühnenrand) | `openWebsite` auf `rueckblick-2026.html`, Folien mit Pfeiltasten |
| Glühweinbar, Lounge, Tanzfläche | normale Nähe-Gesprächsblasen |
| Spiele-Ecke | `openWebsite` skribbl.io und codenames.game (Leertaste am Tisch) |
| Jukebox | YouTube-Einbettung (Weihnachts-Jazz), Leertaste |
| Ruhe-Ecke | `silent` – kein Mikrofon |
| Wunschzettel 2027 (am Baum) | `openWebsite` auf ein gemeinsames Excalidraw-Board, Leertaste |

Die Karte besteht den Schema-Check von `@workadventure/tiled-map-type-guard` (geprüft am 14.12.2026).
