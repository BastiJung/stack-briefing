# Redaktion 2026-12-23 Homelab von null, Teil 2

- Wochentag Mittwoch, Serie "Homelab von null", Teil 2 (serien.json teil 1 -> 2). Teil 1 reels/2026-12-16_devops_was-ist-ein-homelab existiert, ist gebaut (reel.mp4) und nicht verworfen
- Keine Meldung ersetzt die Serie. Kurzer Nachrichtencheck (BSI, Publikumsmedien) ohne dringende neue Meldung mit Handlungsbedarf
- Zielgruppe Menschen, die nach Teil 1 ein Homelab ausprobieren wollen und nicht wissen, welches Gerät sie nehmen sollen
- Sparte devops (Kategorie HOMELAB), Format Serienfolge mit Vergleich, Schwierigkeitsgrad Alltag, Art zeitlos

## Kandidaten (drei Blickwinkel auf Teil 2 Hardware)
| Kandidat | Bek. | Rel. | Neug. | Nutzen | Teilen | Verst. | Visuell | Folgen | Summe |
|---|---|---|---|---|---|---|---|---|---|
| A Alter PC, Mini-PC, Raspberry Pi oder Laptop, Strom als Entscheidung | 3 | 4 | 4 | 4 | 3 | 4 | 4 | 5 | 31 |
| B Alter Laptop als Server, was du vorher prüfen musst | 3 | 3 | 3 | 4 | 2 | 4 | 3 | 4 | 26 |
| C Wie viel RAM und Speicher braucht ein Homeserver | 2 | 3 | 2 | 4 | 2 | 3 | 3 | 4 | 23 |

Entscheidung A. Die Stromkosten sind die konkreteste und überraschendste belegte Folge, der Vergleich ist auf Karten gut sichtbar und führt direkt zu Teil 3 (Unraid oder Proxmox).
Wer kann es gebrauchen? Jemand, der den alten Gaming-PC als Server nutzen will, weil er sieht, was das im Jahr kostet.
Teilen-Frage. Ein Kollege schickt es dem Freund, der gerade seinen alten Gaming-PC als Server rund um die Uhr laufen lassen will.

## Einstiege
1. Geld sparen. "Ein alter PC als Homeserver kann dich bis zu dreihundert Euro Strom im Jahr kosten." (gewählt)
2. Vergleich. "Laptop, Mini-PC oder Raspberry Pi. Was taugt als erster Homeserver?"
3. Typischer Fehler. "Der häufigste Fehler beim ersten Homeserver ist zu viel Leistung."
4. Neugier. "Wie viel Strom frisst eigentlich ein Computer, der nie ausgeht?"
5. Selbsttest. "Weißt du, wie viel Watt dein PC im Leerlauf zieht?"

Begründung. Einstieg 1 öffnet eine konkrete Lücke (Geld), ist mit einer Zahl belegt, wird im Video mit dem Vergleich eingelöst und funktioniert stumm zusammen mit dem Cover-Titel. Schluss greift den Einstieg nicht auf, Ausblick auf Teil 3 hat Vorrang.

- Hauptbegriff Homeserver Hardware, weitere Suchbegriffe Mini-PC Homeserver, Homeserver Stromverbrauch
- Cover-Titel "Alter PC als Homeserver? Der Strom entscheidet."
- Geplante Dauer etwa 60 Sekunden, 129 Wörter (Sätze am 23.12. auf Bastis Hinweis natürlicher formuliert, keine verkürzten Sätze ohne Verb mehr)
- Abschluss Folgen, verbunden mit Ausblick auf Teil 3 (Unraid oder Proxmox)
- Kein Screenshot nötig (Serienfolge)

## Quellen und belegte Aussagen
- raspberry.tips, Home Assistant Hardware 2026, Raspberry Pi 5 oder N100 Mini-PC (09.04.2026, aktualisiert 22.12.2026), https://raspberry.tips/smart-home/home-assistant-hardware-2026-raspberry-pi-5-oder-n100-mini-pc
  - Pi 5 Leerlauf etwa 2,8 W an der Steckdose (nach Jeff Geerling) -> "Raspberry Pi fünf knapp drei"
  - N100/N150 Mini-PC Leerlauf etwa 6 bis 9 W (nach Notebookcheck) -> "Mini-PC mit Intel N100 nur sechs bis neun"
  - 24/7 bei 0,35 Euro pro kWh, N100 im Schnitt 9 W etwa 28 Euro im Jahr -> "unter dreißig Euro im Jahr"
  - Proxmox schließt den Pi laut Roadmap ausdrücklich aus, nur inoffiziell -> "Proxmox läuft darauf nur inoffiziell"
  - 16 GB RAM empfohlen für Proxmox mit mehreren VMs
- netzwelt, Stromverbrauch Mini-PCs im Vergleich (23.04.2025), https://www.netzwelt.de/news/241081-stromverbrauch-mini-pcs-geringer-vergleich-pcs-laptops-zeigt-ueberraschung.html
  - Desktop im Leerlauf "schon mal 60 bis 100 Watt" -> "Desktop zieht im Leerlauf oft sechzig bis hundert Watt"
  - Laptop im Betrieb 10 bis 30 W, Desktop deutlich mehr -> "Laptop braucht meist deutlich weniger Strom als ein Desktop"
- selfhosting.sh auf dev.to, Intel N100 Mini PC, https://dev.to/selfhostingsh/intel-n100-mini-pc-the-self-hosters-best-friend-3mcf
  - "16 GB is the sweet spot" -> "Mini-PC mit sechzehn Gigabyte RAM"
  - N100 headless Leerlauf 5 bis 6 W, mit Containern 7 bis 9 W (Stütze für 6 bis 9 W)
- techtest.org, Mini-PCs als Server (21.12.2023), https://techtest.org/mini-pcs-als-server-fuer-homeassistant-und-co-lohnt-sich-das-und-wie-hoch-ist-der-stromverbrauch/
  - alle getesteten Mini-PCs deutlich unter 10 W (Stütze)

## Rechnung (eigene Arithmetik, keine Messung)
- 1 W Dauerlast = 8,76 kWh im Jahr (Karte "8,8 kWh")
- Desktop 60 W 24/7 = 525,6 kWh, bei 0,35 Euro etwa 184 Euro. 100 W = 876 kWh, etwa 307 Euro -> Einstieg "bis zu dreihundert Euro", Karte "Desktop 180 bis 300 Euro"
- Strompreis 0,35 Euro pro kWh aus raspberry.tips übernommen, die tatsächlichen Preise schwanken je nach Tarif

## Einschätzungen und offene Punkte
- Leerlaufwerte sind typische Werte, echte Geräte weichen ab (Festplatten, Netzteil, BIOS). Die Netzwelt-Spanne für Desktops ist eine grobe Angabe, keine eigene Messreihe
- "Laptop braucht meist deutlich weniger" beruht auf Netzwelt-Werten im Betrieb, nicht auf einer Leerlaufmessung
- Keine zeitkritischen Aussagen. Vor Freigabe nichts erneut zu prüfen außer ggf. Strompreis-Annahme
