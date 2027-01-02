# Redaktion Karussell Von unterwegs ins Heimnetz mit Tailscale

Gebaut am 2027-01-02 für 2027-01-07

- Layout linienplan (tools/layouts.py --naechstes), nur TikTok, Bereich Donnerstag Heimnetz und Fernzugriff
- Vorrat vor dem Bau 4 Karussells nach heute (03. bis 06.01.), daher heute zwei neue (07. und 08.01.)
- Kandidaten
  1. Tailscale Subnet Router, Weg vom Handy unterwegs bis zum NAS (gewählt, klare Stationen für den Linienplan, Speichern-Grund ist die Befehlsfolge für den eigenen Fernzugriff)
  2. WireGuard auf dem Router, Weg vom Handy nach Hause
  3. Wake-on-LAN, Weg vom Handy zum schlafenden Server
- Abgrenzung zu Cloudflare Tunnel (24.12.) und Reverse Proxy Linienplan (04.01.), hier privater Zugriff ins ganze Heimnetz statt öffentlicher Dienst
- Musik Autobahn von Kraftwerk
- Hauptbegriff Tailscale Subnet Router

## Belegte Aussagen, Quelle https://tailscale.com/docs/features/subnet-routers.md (laut Seite zuletzt geprüft 4. Dezember 2026)
- IP-Weiterleitung per echo 'net.ipv4.ip_forward = 1' (und IPv6 forwarding) in /etc/sysctl.d/99-tailscale.conf, dann sudo sysctl -p /etc/sysctl.d/99-tailscale.conf
- sudo tailscale set --advertise-routes=<Subnetz>
- Freigabe in der Admin-Konsole, Machines, Gerät mit Subnets-Badge, Subnets, Review, Routen wählen, Save. Zugriffsregel (Grant) für das Subnetz zusätzlich nötig
- Nur Linux-Clients brauchen tailscale set --accept-routes, Android, iOS, macOS, tvOS und Windows übernehmen Routen automatisch
- Geräte hinter dem Subnet Router brauchen kein Tailscale
- 100.64.0.0/10 ist der Adressbereich der Tailscale-Geräte (auf der Seite im SNAT-Abschnitt genannt)
- 192.168.1.0/24 und 192.168.1.20 sind Beispielwerte
- Auf der Folie ohne sudo, weil die Zeilen sonst zu breit sind, als root ausführen
