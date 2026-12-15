# Stacky-Reels

Reels mit dem Maskottchen Stacky (kleiner Server-Roboter), Basti spricht den Text selbst ein.

## Dateien

- `render_stacky.py` baut aus Sprachaufnahme, Skript und `scene.json` ein fertiges Reel (1080×1920, 30 fps)
- `poses/` Stacky in sechs Posen, jeweils mit Mund zu (`_closed`) und offen (`_open`), 720×864 PNG mit Transparenz
  - `staunen` für den Hook, `warnen` für Lücken und Betrug, `zeigen` für Quellen und Screenshots,
    `denken` für Fragen, `sprechen` für Tipps, `neutral` für den Abschluss
- `poses.py` erzeugt die Posen neu (braucht `rsvg-convert`)
- `fonts/` Space Grotesk und JetBrains Mono (SIL Open Font License), werden bei Bedarf automatisch installiert
- `beispiel_scene.json` vollständiges Beispiel (WalletLink-Reel vom 12.12.2026)

## Ablauf für ein neues Reel

1. Ordner `reels/<datum>_<thema>_<slug>/` anlegen
2. Sprachaufnahme als `voice.m4a` (oder mp4, wav) und optional `quelle.png` (Screenshot der Quelle) hineinlegen
3. `scene.json` schreiben, siehe unten
4. Zuordnung prüfen:
   `python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json --timing`
5. Testbilder (Sekunden angeben):
   `python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json --stills 2 10 25`
6. Rendern (ca. 20 Sekunden):
   `python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json`
   Ergebnis `reel.mp4` und `words.json` (Wort-Zeitstempel) im selben Ordner

Benötigt `ffmpeg` und `pip install cairocffi numpy pillow`.

## scene.json

```json
{
  "audio": "voice.m4a",
  "screenshot": "quelle.png",
  "screenshot_crop": [165, 95, 1265, 900],
  "category": "SECURITY",
  "category_color": "#F87171",
  "sentences": [
    {"text": "Du überweist 50 Euro an deinen Vermieter.", "pose": "staunen"},
    {"text": "Schuld ist eine Chrome-Erweiterung namens WalletLink.", "pose": "warnen", "panel": "shot", "warn": true},
    {"text": "So schützt du dich.", "pose": "sprechen",
     "panel": {"style": "check", "title": "Vor jeder Freigabe prüfen", "items": ["Empfänger", "Kontonummer", "Betrag"]}}
  ]
}
```

- `sentences` ist das Skript, Satz für Satz, genau so wie es eingesprochen wird
- `pose` eine der sechs Posen
- `panel` (optional) erscheint oben über Stacky. `"shot"` zeigt den Screenshot, sonst eine Karte
  - `style` `check` (Häkchenliste), `numbered`, `warn` (rot, nummeriert), `list` (Punkte), `file` (Datei-Symbol, `title` = Dateiname, `items[0]` grau, `items[1]` rot)
  - `title`, `items` (bis 3 bis 4 Einträge), optional `note` (kleine Zeile unten)
- `warn: true` färbt das aktive Untertitel-Wort rot statt cyan
- `trim_start` (optional) Sekunden, die am Anfang abgeschnitten werden. Ohne Angabe wird die Stille vor dem ersten Wort automatisch entfernt
- `segments` (optional) `[[start, ende, [einheiten]]]` von Hand, falls die automatische Zuordnung nicht passt

## Wie das Timing funktioniert

Es gibt hier kein Spracherkennungsmodell. Das Skript sucht die Sprechpausen in der Aufnahme und verteilt die Sätze
(an Kommas geteilt) per Silbenschätzung auf die Abschnitte. Innerhalb eines Abschnitts werden die Wörter nach Silben
verteilt. Das passt gut, solange der Text fast wörtlich und mit kurzen Pausen zwischen den Sätzen gesprochen wird.
Mit `--timing` immer erst prüfen. Wenn ein Satz falsch landet, `segments` von Hand setzen.

## Stil

Untertitel und Karten folgen den Account-Regeln. Keine Gedankenstriche, Doppelpunkte oder Semikolons im sichtbaren Text.
