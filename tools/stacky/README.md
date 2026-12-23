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

Täglich legt die Morgenaufgabe den Ordner `reels/<datum>_<thema>_<slug>/` schon fertig an, mit `skript.md` (Text zum
Einsprechen), `scene.json`, `caption.md`, `tiktok.md`, `youtube.md`, `musik.txt` und wenn möglich `quelle.png`.
Basti spricht `skript.md` ein, dann geht es ab Schritt 2 weiter.

1. Ordner `reels/<datum>_<thema>_<slug>/` anlegen
2. Sprachaufnahme als `voice.m4a` (aus mp4 mit `ffmpeg -i in.mp4 -vn -c:a copy voice.m4a`) und optional `quelle.png` (Screenshot der Quelle) hineinlegen
3. `scene.json` schreiben, siehe unten
4. Aufnahme prüfen (Wortgrenzen, doppelte Durchgänge, Luftholer):
   `python3 tools/stacky/pruefen.py reels/<ordner>/scene.json`
   Doppelten Durchgang entfernen (den ersten, der letzte bleibt): `--cut <roh_start> <roh_start_zweiter>`
   Luftholer stummschalten: `--mute-breaths`. Original bleibt als `voice_roh.m4a`, Änderungen stehen in `edits.json`
5. Zuordnung prüfen:
   `python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json --timing`
6. Testbilder (Sekunden angeben):
   `python3 tools/stacky/render_stacky.py reels/<ordner>/scene.json --stills 2 10 25`
7. Rendern (ca. 20 Sekunden):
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
  - weitere Screenshots als `{"shot": "quelle2.png", "crop": [x0, y0, x1, y1]}`, Datei im Reel-Ordner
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

## Cover-Titel

`"cover_title": "Ist diese Mail wirklich von der Post?"` in scene.json zeigt eine große Überschrift über Stacky, solange der
Einstieg läuft (bis zum ersten weiteren Satz ohne Pose staunen oder mit Karte, mindestens bis Ende des ersten Satzes und 2,5 s, höchstens 8 s). So ist das Thema im Vorschaubild und im
Profilraster sofort lesbar. Höchstens etwa 8 Wörter, eine Frage oder Auswirkung, kein Fachbegriff. In Buffer
`thumbnailOffset: 500` setzen.

## Vollbild-Cover (Story-Reels)

`"cover_image": "cover.png"` und `"cover_image_bg": "cover_bg.png"` (beide 1080×1920, im Reel-Ordner) ersetzen den Cover-Titel über Stacky.
Das ganze Cover steht 1,2 s, danach das gleiche Motiv ohne untere Textzeile, damit die Untertitel Platz haben. Stacky kommt
erst nach dem ersten Satz. Stil ist eine knallige Vollfarbe, ein großes Motiv, höchstens 4 bis 5 Wörter in Anton, wichtige Inhalte zwischen y 240 und 1680.

## Skript schreiben

Die redaktionellen Regeln (Formate, Länge, Handlungsaufforderung) stehen in der Tagesaufgabe. Technisch gilt:

- Länge nach Format, keine Mindestlänge und keine feste Satzzahl, höchstens 130 Wörter und etwa 60 Sekunden.
  Richtwerte sind Humor 8 bis 15 s, Kuriosität 15 bis 25 s, Mythos 15 bis 30 s, Warnung 20 bis 35 s,
  Nachricht 25 bis 40 s, Wissensvideo und Vergleich 25 bis 45 s, Tutorial 35 bis 60 s, Serienfolge 40 bis 60 s
- Kein fester Aufbau. Pro Satz eine Pose nach Inhalt, staunen für den Einstieg, denken für eine Frage,
  zeigen für Beispiel oder Quelle, sprechen für die Erklärung, warnen nur bei echter Gefahr, neutral zum Abschluss
- Höchstens eine Handlungsaufforderung, sie darf auch fehlen
- So schreiben, wie es gesprochen wird. Zahlen als Wort ("drei Kopien"), keine Abkürzungen, die anders gesprochen
  werden. Dateinamen wie Rechnung.pdf.js zählt der Renderer automatisch mit gesprochenen Endungen
- Karten (panel) über mehrere Sätze stehen lassen, ein Panel pro Gedanke, 2 bis 3 Einträge

## Stil

Untertitel und Karten folgen den Account-Regeln. Keine Gedankenstriche, Doppelpunkte oder Semikolons im sichtbaren Text.
