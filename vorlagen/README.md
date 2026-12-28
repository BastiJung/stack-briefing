# Karussell-Layouts für TikTok

Vier Layouts wechseln sich ab. `"layout"` steht in jeder neuen `spec.json`, auch bei `dunkel`, denn daraus ergibt sich das nächste.

Reihenfolge: kassenbon, linienplan, handbuch, kassenbon, linienplan, dunkel, dann von vorn. Dadurch behält im TikTok-Profil jede Spalte ihre Farbe.

```bash
python3 tools/layouts.py --naechstes
python3 tools/stilcheck.py posts/<ordner>
python3 tools/render.py posts/<ordner>/spec.json posts/<ordner>/ story
```

Der Renderer verkleinert volle Folien leicht und bricht mit `FEHLER Folie N` ab, wenn der Text nicht passt. Dann Text kürzen, nicht den Renderer ändern. Die Ordner hier sind Beispiele und nicht gepostet.

## Wann welches Layout

| layout | Inhalt |
|---|---|
| kassenbon | alles, was sich zusammenzählen oder vergleichen lässt (Strom, Speicher, RAM, Kosten, Zeit) |
| linienplan | Wege und Abläufe mit Stationen (Heimnetz, VPN, Proxy, Backup, Deployment) |
| handbuch | Grundlagen und Anleitungen mit Befehlen |
| dunkel | Befehle und Konfigzeilen mit großer Zahl, bisheriges Design, Schema wie in `posts/` |

## Felder in allen drei neuen Layouts

Oberste Ebene: `slug`, `theme`, `layout`, `date` (immer leer), `sources` (höchstens 3 kurze Zeilen), `slides`.

Folie: `type` (`cover`, `points`, `outro`), `title` (ohne `<em>`, `<br>` erlaubt), `text`, `points` (Liste), `term` (Code, Zeilen mit `\n`, höchstens etwa 40 Zeichen breit). Beim `outro` kommt Stacky von selbst dazu, `pose` wählt die Haltung (zeigen, staunen, denken, sprechen, neutral, warnen). `sources` erscheint dort automatisch.

- **kassenbon**: `rows` (Liste aus `[Posten, Wert]`), `total` (`[Name, Wert]`), `note` (klein darunter). Summen müssen stimmen, Annahmen in `note` als Rechenbeispiel nennen.
- **linienplan**: `start` (Name der ersten Station auf dem Cover), `chip` (Adresse, Port oder Befehl), `note` (unter der Linie), `ende` (nur falls die Linie nicht auf der vorletzten Folie enden soll). Im `outro` `schritte`, höchstens 3 Einträge aus `[Name, Befehl]`, dann kein `text`.
- **handbuch**: `kapitel` (Kopfzeile), `figur` (Zeichnung), `bildtext`. Oben `seite` als erste Seitenzahl. Folien mit viel Code ohne `figur` bauen, dann ist mehr Platz.
  - Bausteine für `figur`, Fläche 826 breit und 400 hoch: `kiste` (mit `tiefe`), `zylinder`, `ordner`, `blatt`, `kreuz`, `pfeil` (nur `x`, `y`, `w`), `text`. Dazu `x`, `y`, `w`, `h`, `text`, `text_y`, `gestrichelt`. Bei `kiste` ragt die Tiefe nach rechts und oben hinaus.
