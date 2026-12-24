# Redaktion Karussell 2026-12-24 Cloudflare Tunnel

- Zielgruppe Homelab-Einsteiger, die einen Dienst (Immich, Nextcloud, Home Assistant) von unterwegs erreichen wollen, ohne Ports im Router freizugeben
- Bereich Donnerstag Heimnetz und Fernzugriff, Sparte devops, Format Karussell im Stil der Vorlagen Docker härten und Proxmox PDM 1.2, Art zeitlos, Praxistipp
- Abgrenzung. Kein Fernzugriff-Karussell in den letzten 30 Tagen (zuletzt SSH härten am 23.12.). Reel dieser Woche sind Homeserver Hardware und Vibe Coding Tool, kein Überschnitt. Die Reel-Serie Homelab von null plant eine Folge sicherer Fernzugriff, das Karussell bleibt bei konkreten Befehlen für Fortgeschrittene

## Kandidaten
| Kandidat | Speichern-Grund | Bewertung |
|---|---|---|
| A Cloudflare Tunnel in 4 Befehlen, ohne offene Ports | Befehle und config.yml zum Abtippen, plus Schnelltest ohne Domain | gewählt, vollständig in der offiziellen Doku belegt |
| B 3 Wege von außen rein ohne offene Ports (Tailscale, Cloudflare Tunnel, NetBird) | Vergleich zum Nachschlagen | Tailscale- und NetBird-Doku in diesem Lauf nicht abrufbar, Befehle daher nicht belegbar, später |
| C Tailscale in 3 Befehlen | nachbauen | gleiche Lücke wie B, später |

Entscheidung A. Cover-Zahl 4 wird mit den vier Befehlen auf Folie 3 eingelöst. Warnhinweis zum öffentlichen Link auf Folie 5.

- Hauptbegriff Cloudflare Tunnel, weitere Suchbegriffe Fernzugriff ohne Portfreigabe, Homelab von außen erreichen
- Bitte Speichern (Folie 6 und tiktok.md)
- Musik Genesis von Justice (nicht Nightcall, nicht Blue Monday vom 23.12.)

## Quellen und belegte Aussagen
- Cloudflare Docs, Cloudflare Tunnel, https://developers.cloudflare.com/tunnel/
  - "No open inbound ports. No public IPs.", "no inbound ports or firewall changes required" -> Folie 1 und 2
  - "Available on all plans"
- Cloudflare One Docs, https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/
  - "cloudflared initiates an outbound connection through your firewall" -> Folie 2 ausgehende Verbindung
- Cloudflare Docs, Create a locally-managed tunnel, https://developers.cloudflare.com/tunnel/features/locally-managed-tunnels/create-local-tunnel/
  - Voraussetzung Website bei Cloudflare hinzufügen und Nameserver auf Cloudflare umstellen -> Folie 2 Domain
  - Installation per APT über pkg.cloudflare.com -> Kommentar "vorher cloudflared per apt installieren"
  - Befehle cloudflared tunnel login (öffnet Browser, cert.pem), tunnel create <NAME> (UUID und Credentials-Datei notieren), tunnel route dns <UUID or NAME> <hostname>, tunnel run <UUID or NAME> -> Folie 3
  - config.yml im Ordner .cloudflared mit url, tunnel, credentials-file /root/.cloudflared/<Tunnel-UUID>.json -> Folie 4
  - Hinweis, dass cloudflared sich unter Linux als Systemdienst installieren kann -> "als Dienst starten, siehe Doku"
- Cloudflare Docs, Quick Tunnels, https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
  - cloudflared tunnel --url http://localhost:8080, trycloudflare.com-Adresse, "You do not need a Cloudflare account or domain", "for testing and development", Hostname ändert sich bei jedem Quick Tunnel, "Anyone with the URL can access your local service" -> Folie 5

## Offene Punkte
- Ob ein Tunnel kostenlos ist, steht nicht auf den gelesenen Seiten, deshalb keine Preisangabe auf den Folien
- Schutz per Cloudflare Access nicht gelesen, daher nur allgemein "Nichts ohne eigenen Login freigeben"
- Keine zeitkritischen Aussagen
