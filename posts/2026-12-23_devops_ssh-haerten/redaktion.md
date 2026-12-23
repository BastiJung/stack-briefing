# Redaktion Karussell 2026-12-23 SSH härten

- Zielgruppe technisch Interessierte und Homelab-Einsteiger mit einem Linux-Server oder Raspberry Pi
- Sparte devops, Format Karussell im Stil der Vorlagen Docker härten und Proxmox PDM 1.2, Art zeitlos
- Abgrenzung. Letztes Karussell (20.12.) war security (Phishing-Notfallplan), daher jetzt devops. Kein SSH-Karussell in den letzten 30 Tagen. Reel dieser Woche ist Homeserver Hardware, also anderes Thema. Das Story-Reel zur xz-Hintertür (21.12.) erzählt einen Vorfall, das Karussell ist eine Konfigurationsanleitung

## Kandidaten
| Kandidat | Speichern-Grund | Bewertung |
|---|---|---|
| A SSH härten in 4 Zeilen sshd_config | Wer einen neuen Server aufsetzt, speichert die Zeilen zum Abtippen, genau wie beim Docker-Karussell | stärkster Speichern-Grund, gewählt |
| B Pi-hole oder AdGuard Home per Docker in 3 Befehlen | nachbauen, aber überschneidet sich mit der geplanten Reel-Folge Werbung im ganzen Netz blocken | später |
| C Tailscale, sicherer Fernzugriff in 3 Befehlen | nachbauen, aber eigene Folge der Reel-Serie geplant | später |

Entscheidung A. Sofort umsetzbar, echte Konfigzeilen, typischer Fehler (Aussperren) wird mit der Reihenfolge abgefangen. Cover-Zahl 4 wird mit vier Zeilen eingelöst.

- Hauptbegriff SSH härten, Cover-Zahl 4, Bitte Speichern (Folie 6, caption.md, tiktok.md)
- Musik Blue Monday von New Order (nicht Nightcall, das lief beim Proxmox-Karussell)

## Quellen und belegte Aussagen
Alle Handbuchseiten aus dem offiziellen Quelltext gelesen (Stand Dezember 2026)
- OpenSSH sshd_config(5), https://raw.githubusercontent.com/openssh/openssh-portable/master/sshd_config.5 und https://man7.org/linux/man-pages/man5/sshd_config.5.html
  - "for each keyword, the first obtained value will be used" -> "bei doppelten Einträgen gilt der erste Wert"
  - Include mit Wildcards wird "in lexical order" verarbeitet (deshalb 10- als Präfix)
  - PermitRootLogin, Werte yes, prohibit-password, forced-commands-only, no, Default prohibit-password -> "no sperrt root komplett, auch mit Schlüssel"
  - PasswordAuthentication Default yes -> "ab Werk steht hier yes", Cover "Ab Werk erlaubt SSH den Login per Passwort"
  - KbdInteractiveAuthentication Default yes, ChallengeResponseAuthentication ist veralteter Alias -> "zweiter Passwort-Weg"
  - MaxAuthTries Default 6 -> "3 statt 6 Versuchen pro Verbindung"
- OpenSSH sshd(8), https://raw.githubusercontent.com/openssh/openssh-portable/master/sshd.8
  - -t Test mode, prüft Konfiguration und Schlüssel. -T Extended test mode, gibt die wirksame Konfiguration aus
- OpenSSH ssh-keygen(1), https://raw.githubusercontent.com/openssh/openssh-portable/master/ssh-keygen.1
  - -t ed25519 ist ein gültiger Schlüsseltyp
- OpenSSH ssh-copy-id(1), https://raw.githubusercontent.com/openssh/openssh-portable/master/contrib/ssh-copy-id.1
  - meldet sich per Passwort an, "so password authentication should be enabled" -> "klappt nur, solange Passwort-Login noch an ist"
  - hängt den Schlüssel an ~/.ssh/authorized_keys an
- Debian sshd_config(5), https://manpages.debian.org/testing/openssh-server/sshd_config.5.en.html
  - "/etc/ssh/sshd_config.d/*.conf files are included at the start of the configuration file" -> "Debian und Ubuntu lesen sshd_config.d zuerst"
  - Debian setzt KbdInteractiveAuthentication no bereits in seiner Standard-sshd_config

## Einschätzungen und offene Punkte
- "Bots probieren das rund um die Uhr" ist allgemeines Erfahrungswissen über offene SSH-Ports, keine gemessene Zahl
- Ubuntu ist ein Debian-Abkömmling, der Include-Block am Anfang ist dort ebenfalls Standard (nicht in einer eigenen Primärquelle geprüft)
- Dienstname ssh unter Debian und Ubuntu, sshd unter Fedora und RHEL ist Distributionswissen, nicht aus den OpenSSH-Handbuchseiten
- Keine zeitkritischen Aussagen

## Buffer (Entwürfe, nichts veröffentlicht oder eingeplant)
- Bilder aus Commit 6aa29877da38452a2568bd4b7a5403e4e4deecad
- Instagram Entwurf 6b2b510be4cc67a486e72242, automatic, Typ post, 6 Bilder 4:5 in Reihenfolge
- TikTok Entwurf 6b2b510ca30292cd834a1fa6, notification, Titel "SSH härten in 4 Zeilen", 6 Bilder 9:16 in Reihenfolge
