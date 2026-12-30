# Redaktion Karussell Vom Handy bis zum Container

- Layout linienplan, nur TikTok, Vorrat für den 04.01.2027, gebaut am 30.12.2026
- Kandidaten: Weg vom Handy zum Container (gewählt, Stationen passen zum Linienplan, gut zum Speichern für die Fehlersuche), Weg eines Image vom Build zum Server, Weg eines Backups nach der 3-2-1-Regel
- Abgrenzung zu Caddy vom 01.01.: dort die Einrichtung in drei Zeilen, hier der ganze Weg einer Anfrage
- Musik Trans Europa Express von Kraftwerk

## Belegte Aussagen
- AdGuard Home DNS-Umschreibungen liefern eigene Antworten für Domains, https://github.com/AdguardTeam/AdGuardHome/wiki
- Caddy liefert standardmäßig HTTPS auf 443, die DNS-Challenge braucht keine offenen Ports, https://caddyserver.com/docs/automatic-https
- Container im selben eigenen Bridge-Netz erreichen sich per Name, ohne veröffentlichte Ports, https://docs.docker.com/engine/network/drivers/bridge/
- 192.168.1.10 und filme.example.de sind Beispielwerte
