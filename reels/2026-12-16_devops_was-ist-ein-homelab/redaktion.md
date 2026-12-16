# Redaktion 2026-12-16 Homelab von null, Teil 1

- Wochentag Mittwoch, Serie "Homelab von null", Teil 1 (erste Folge, serien.json teil 0 -> 1)
- Zielgruppe Menschen, die Handy und Cloud-Dienste nutzen, aber nie einen eigenen Server betrieben haben
- Sparte devops (Kategorie HOMELAB), Format Serienfolge, Schwierigkeitsgrad Alltag, Art zeitlos
- Keine Meldung ersetzt die Serie (keine dringende Nachricht mit Handlungsbedarf gefunden, Serie geht vor)

## Kandidaten (drei Blickwinkel auf Teil 1)
| Kandidat | Bek. | Rel. | Neug. | Nutzen | Teilen | Verst. | Visuell | Folgen | Summe |
|---|---|---|---|---|---|---|---|---|---|
| A Was ist ein Homelab, am Beispiel alter Laptop mit Fotosicherung und Werbeblocker | 3 | 4 | 4 | 3 | 3 | 5 | 4 | 5 | 31 |
| B Cloud-Abos gegen eigene Dienste, was ein Homelab ersetzen kann | 3 | 4 | 3 | 3 | 3 | 4 | 3 | 4 | 27 |
| C Fünf Dinge, die ein Homelab zu Hause erledigt (Liste) | 3 | 3 | 4 | 3 | 3 | 4 | 3 | 3 | 26 |

Entscheidung A, weil der Einstieg ohne Vorwissen funktioniert, ein konkretes Ergebnis zeigt (Fotos, Werbung) und direkt zur nächsten Folge (Hardware) führt.
Wer kann es gebrauchen? Jemand mit vollem Cloud-Speicher und altem Laptop in der Schublade, weil er sieht, dass das Gerät noch einen Nutzen hat.

## Einstiege
1. Alltag. "Kann dein alter Laptop deine Handyfotos sichern und Werbung blocken?" (gewählt, Versprechen wird im Video eingelöst)
2. Geld sparen. "Du zahlst jeden Monat für Cloud-Speicher?"
3. Neugier. "Was machen Leute eigentlich mit einem Server zu Hause?"

- Hauptbegriff Homelab, weitere Suchbegriffe Heimserver, alten Laptop als Server nutzen
- Geplante Dauer etwa 56 Sekunden, 121 Wörter
- Abschluss Folgen, verbunden mit dem Ausblick auf Teil 2 (Hardware für den Anfang)
- Cover-Titel "Kann dein alter Laptop deine Fotos sichern?"
- Kein Screenshot nötig (Serienfolge)

## Quellen und belegte Aussagen
- Immich README, https://github.com/immich-app/immich (README unter https://raw.githubusercontent.com/immich-app/immich/HEAD/README.md)
  - "self-hosted photo and video management solution", Open Source (AGPLv3)
  - Mobile App mit "Auto backup" und "Background backup" -> Aussage "sichert deine Handyfotos automatisch"
  - Warnhinweis "Always follow 3-2-1 backup plan" -> Aussage "Ein Backup an einem zweiten Ort brauchst du trotzdem"
- Pi-hole Doku, https://docs.pi-hole.net/
  - DNS-Sinkhole, schützt Geräte "without installing any client-side software", blockt auch in Apps und auf Smart-TVs -> Aussage "blockt Werbung für alle Geräte im Netz, sogar auf dem Smart-TV"
  - "runs smoothly with minimal hardware" -> Stütze für "wenig Leistung"
- Wikipedia Pi-hole, https://en.wikipedia.org/wiki/Pi-hole (läuft auf fast jedem Linux-System, blockt für alle Geräte dahinter)
- PC-WELT, Altrechner als Server, https://www.pcwelt.de/article/1148288/alten-pc-als-server-nutzen.html
  - alte Notebooks können als Heimserver "voll überzeugen", Heimserver hat "nicht viel Arbeit" -> Aussage "oft reicht ein alter Laptop, solche Dienste brauchen wenig Leistung"

## Einschätzungen und offene Punkte
- "oft reicht ein alter Laptop" ist eine Einschätzung auf Basis von PC-WELT, keine Garantie für jedes Gerät. Stromverbrauch nicht thematisiert (eigene spätere Folge "Strom sparen").
- Keine zeitkritischen Aussagen, keine erneute Prüfung vor Freigabe nötig.
