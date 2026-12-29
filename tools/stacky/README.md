# Stacky-Reels

Reels mit dem Maskottchen Stacky (kleiner Server-Roboter), Basti spricht den Text selbst ein.

## Dateien

- `render_stacky.py` baut aus Sprachaufnahme, Skript und `scene.json` ein fertiges Reel (1080×1920, 30 fps)
- `lautheit.py` hebt den Ton auf etwa minus 15 LUFS an, läuft beim Rendern automatisch mit (Entscheidung von Basti am 29.12.2026)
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

## Startbild (Pflicht für jedes Reel)

Jedes Reel beginnt mit einem eigenen knalligen Startbild ohne Stacky. Stacky kommt erst nach dem ersten Satz.

1. `cover.html` in den Reel-Ordner schreiben, nur das Innere. Vorlagen sind die vorhandenen `reels/*/cover.html`
2. `python3 tools/stacky/cover.py reels/<ordner>` rendert `cover.png` (ganzes Bild) und `cover_bg.png` (ohne `data-low`, dort laufen
   die Untertitel) und meldet zu breiten Text. Das Bild danach immer ansehen
3. In scene.json `"cover_image": "cover.png"` und `"cover_image_bg": "cover_bg.png"` setzen. `cover_title` bleibt als Reserve

```html
<div class="c" style="background:#FFC61A;color:#14110A">
<h1 style="font-size:184px">0,5 Sekunden</h1>
<svg aria-hidden="true" width="1080" height="620" viewBox="0 0 1080 620" style="top:790px">…</svg>
<div class="low" data-low="1" style="font-size:190px">Retten Linux</div>
<div class="brand" data-low="1">stack.briefing</div>
</div>
```

Regeln für das Bild

- Eine knallige Vollfarbe als Hintergrund, nie dieselbe Farbe wie bei den letzten drei Reels. Kein dunkelblaues Raster, kein Verlauf
- Genau ein großes, sofort erkennbares Motiv als flache Vektorgrafik mit dicken Formen, das die Geschichte zeigt (Server zerfällt in
  Pixel, Passwort am Angelhaken). Gern mit Witz. Höchstens drei Farben plus Weiß
- Höchstens 6 Wörter in Anton, oben die Überschrift (1 bis 2 Zeilen), unten die Wendung. Keine Doppelpunkte, Gedankenstriche, Semikolons
- Kein Stacky, keine echten Personen, keine nachgezeichneten Logos oder bekannten Figuren, nichts vom Look anderer Accounts kopieren
- Text muss belegt sein, bei Höchstwerten „bis zu“ dazuschreiben
- Das Motiv liegt etwa zwischen y 780 und 1410, dunkler Text auf hellen Farben, heller Text auf dunklen
- Im Profilraster muss man Motiv und Überschrift noch in Daumengröße erkennen

Im Reel steht das ganze Bild 1,2 s, danach das gleiche Motiv mit Untertiteln bis zum Ende des ersten Satzes.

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
