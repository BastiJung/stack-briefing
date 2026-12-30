# Redaktion 2026-12-30 Homelab von null, Teil 3

- Wochentag Mittwoch, Serie "Homelab von null", Teil 3 (serien.json teil 2 -> 3). Teil 2 reels/2026-12-23_devops_homeserver-hardware existiert, ist gebaut (reel.mp4) und nicht verworfen. Teil 2 hat Unraid oder Proxmox als nächsten Teil angekündigt
- Keine Meldung ersetzt die Serie
- Zielgruppe Menschen mit erstem Homeserver-Gerät, die nicht wissen, welches System sie installieren sollen
- Sparte devops (Kategorie HOMELAB), Format Serienfolge mit Vergleich, Schwierigkeitsgrad Neugierige, Art zeitlos
- Hinweis. Das Karussell desselben Tages (posts/2026-12-30_devops_proxmox-befehle, Vorrat vom 24.12.) zeigt Proxmox-Shellbefehle. Anderes Thema (Systemwahl gegen Bedienung), andere Plattform

## Kandidaten (drei Blickwinkel auf Teil 3)
| Kandidat | Bek. | Rel. | Neug. | Nutzen | Teilen | Verst. | Visuell | Folgen | Summe |
|---|---|---|---|---|---|---|---|---|---|
| A Unraid oder Proxmox, Schwerpunkt Speicher gegen VMs, Kosten | 2 | 4 | 4 | 4 | 3 | 3 | 4 | 5 | 29 |
| B Was ist ein Hypervisor, Computer im Computer | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 4 | 23 |
| C Kostenlose Alternativen zu Unraid | 2 | 3 | 3 | 3 | 2 | 3 | 2 | 3 | 21 |

Entscheidung A. In Teil 2 angekündigt, klare Entscheidungshilfe, auf Karten gut darstellbar.
Wer kann es gebrauchen? Jemand, der gerade einen Mini-PC gekauft hat und vor der Installation steht.
Teilen-Frage. Ein Kollege schickt es dem Freund, der gerade einen Mini-PC für zu Hause bestellt hat und fragt, was er draufspielen soll.

## Einstiege
1. Vergleich. "Unraid oder Proxmox, welches System gehört auf deinen ersten Homeserver?" (gewählt)
2. Geld sparen. "Ein Homeserver-System kostet Geld, das andere nichts."
3. Typischer Fehler. "Viele installieren Proxmox und wollen eigentlich nur Fotos speichern."
4. Neugier. "Was ist eigentlich ein Computer im Computer?"
5. Selbsttest. "Willst du Daten speichern oder Systeme ausprobieren?"

Begründung. Einstieg 1 nennt den Hauptbegriff im ersten Satz, passt exakt zum Startbild und wird mit der Entscheidungshilfe eingelöst. Einstieg 3 wäre eine unbelegte Behauptung. Schluss greift den Einstieg inhaltlich auf (Was passt zu dir), danach Ausblick auf Teil 4.

- Startbild Orange #FF6B1A (letzte drei Gelb, Violett, Grün), Motiv Balkenwaage mit Festplattenstapel links und Kasten mit vier Fenstern (VMs) rechts, Text "Unraid oder Proxmox" und "Was passt?"
- Hauptbegriff Unraid oder Proxmox, weitere Suchbegriffe Homeserver Betriebssystem, Proxmox kostenlos
- Cover-Titel "Unraid oder Proxmox? Was passt zu dir?"
- Geplante Dauer etwa 60 Sekunden, 129 Wörter
- Abschluss Folgen, verbunden mit Ausblick auf Teil 4 (Docker kurz erklärt)
- Kein Screenshot nötig (Serienfolge)

## Quellen und belegte Aussagen
- Unraid Blog, Summer Sale 2026 (30.06.2026), https://unraid.net/blog/summer-sale-2026
  - reguläre Preise Starter 49 Dollar, Unleashed 109, Lifetime 249 -> "ab neunundvierzig Dollar"
  - Starter 6 Speichergeräte, ein Jahr Updates, danach Version weiter nutzbar
  - "Take Unraid for a test drive for 30 days" -> "dreißig Tage kostenlos"
  - "no matching-drive requirement. Mix sizes and brands" -> "Festplatten unterschiedlicher Größe mischen"
- Unraid Blog, New Pricing (20.03.2024), https://unraid.net/blog/new-pricing (gleiche Stufen, "you own it forever")
- Unraid Doku, Array Overview, https://docs.unraid.net/unraid-os/using-unraid-to/manage-storage/array/overview
  - "Use your largest drives for parity", "Data disks can't be larger than your parity disks" -> "Die größte wird zur Paritätsplatte"
  - Daten einer ausgefallenen Platte werden aus den übrigen Platten und der Parität neu erzeugt -> "kaputte Platte wiederherstellen"
- Unraid Doku, Array Configuration, https://docs.unraid.net/unraid-os/using-unraid-to/manage-storage/array-configuration
  - "You can use various other data disk sizes freely, as long as none exceeds the size of the parity disk."
- Proxmox Forum, Does Proxmox still offer a fully free version (Antwort Proxmox-Mitarbeiter fabian, 12.12.2024), https://forum.proxmox.com/threads/does-proxmox-still-offer-a-fully-free-version.146066/
  - "license: AGPL-3+" -> "Open Source und kostenlos"
  - Abo bringt nur Enterprise-Repository und je nach Stufe Support -> "ein Abo bringt nur Support und einen eigenen Update-Kanal"
  - Mitarbeiter Hannes Laimer, gleiche Version unabhängig vom Repository
- Proxmox VE Dokumentation qm(1) und pct(1), https://pve.proxmox.com/pve-docs/qm.1.html und https://pve.proxmox.com/pve-docs/pct.1.html (bereits für das Karussell vom 30.12. geprüft) -> "virtuelle Maschinen und Container"

## Einschätzungen und offene Punkte
- "passt Unraid gut" und "passt Proxmox besser" sind redaktionelle Entscheidungshilfen, keine Messung
- Die Unraid-Preisseite selbst (unraid.net/pricing) war beim Abruf nicht lesbar. Preise stammen aus dem Blog vom 30.06.2026. Vor Freigabe Preis 49 Dollar und 30 Tage Testzeit auf unraid.net/pricing kurz gegenprüfen
- Parität ersetzt kein Backup, das sagt die gelesene Seite nicht ausdrücklich, deshalb nicht im Skript. Passt als Hinweis zu Teil Backups
