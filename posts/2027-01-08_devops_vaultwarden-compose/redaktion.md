# Redaktion Karussell Vaultwarden selbst hosten, aber dicht

Gebaut am 2027-01-02 für 2027-01-08

- Layout dunkel (tools/layouts.py --naechstes nach dem Linienplan vom 07.01.), nur TikTok, Bereich Freitag Self-Hosting
- Zweites Karussell des Tages, weil der Vorrat vor dem Bau bei 4 lag
- Kandidaten
  1. Vaultwarden mit Docker Compose und gesperrter Registrierung (gewählt, Speichern-Grund ist die fertige Compose-Datei mit der einen Sicherheitszeile)
  2. Uptime Kuma als Statusseite fürs Homelab
  3. Immich statt Google Fotos, die ersten Schritte
- Kein Passwortmanager-Thema im Reel derselben Woche (Reel 02.01. Handy hört mit)
- Musik Genesis von Justice
- Hauptbegriff Vaultwarden selbst hosten

## Belegte Aussagen
- https://github-wiki-see.page/m/dani-garcia/vaultwarden/wiki/Using-Docker-Compose (Spiegel des Wikis https://github.com/dani-garcia/vaultwarden/wiki/Using-Docker-Compose, Stand 18. August 2025). Minimalvorlage mit image vaultwarden/server:latest, restart always, ./vw-data:/data, Port 11001:80. DOMAIN ist hinter einem Reverse Proxy Pflicht, Vaultwarden muss https kennen, damit Anhänge funktionieren. SIGNUPS_ALLOWED nach dem Anlegen des eigenen Kontos auf "false" setzen
- https://github.com/dani-garcia/vaultwarden/wiki/Hardening-Guide. Ab Werk dürfen sich anonyme Nutzer ohne Einladung registrieren, Empfehlung abschalten. Rockets eingebautes TLS nicht für den Produktivbetrieb, Reverse Proxy empfohlen
- Bindung an 127.0.0.1 ist eigene Ergänzung mit Standard-Docker-Syntax (wie im Karussell Docker härten), damit der Port nur für den Proxy auf demselben Host erreichbar ist
- vault.example.de ist ein Beispielwert
- Vor Freigabe prüfen, ob das Wiki die Vorlage geändert hat
