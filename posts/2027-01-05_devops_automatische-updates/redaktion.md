# Redaktion Karussell Automatische Updates für deinen Server

Gebaut am 2026-12-31 für 2027-01-05

- Layout handbuch (laut tools/layouts.py --naechstes), nur TikTok, Bereich Dienstag Linux auf dem Server
- Zieldatum. Belegt in posts/ und Buffer bis 2027-01-04, also 2027-01-05. Danach fünf geplante Karussells nach heute (01.01. bis 05.01.), kein zweites nötig
- Kandidaten
  - A Automatische Sicherheitsupdates mit unattended-upgrades (gewählt, echte Zeilen zum Nachmachen, passt zum Handbuch, starker Speichern-Grund für jeden neuen Server)
  - B Server langsam, fünf Befehle zur Fehlersuche (uptime, free, df, top), später wieder aufgreifbar
  - C Logs lesen mit journalctl, später wieder aufgreifbar
- Speichern-Grund. Wer einen neuen Ubuntu-Server aufsetzt, speichert die Seite, um Updates einmal sauber einzurichten
- Dublettencheck. Keine Updates-Folie in den letzten 30 Tagen (SSH, Fail2ban, UFW, Docker aufräumen, Restic, Caddy, Datenbank-Backup sind andere Themen). Reel der Woche ist Vibe Coding Prompt
- Musik Blue Monday von New Order

## Belegte Aussagen
Quelle Ubuntu Server Doku, Automatic updates, https://ubuntu.com/server/docs/how-to/software/automatic-updates/ (documentation.ubuntu.com leitet dorthin um, zieht laut Seite Anfang 2027 nach https://ubuntu.com/os/docs/latest/how-to/software/updates/automatic-updates um)
- Paket "is installed by default", sonst `sudo apt install unattended-upgrades` -> Folie 2
- Sicherheitsupdates nach Installation automatisch aktiv, läuft "once per day" -> Cover, Folie 6
- `/etc/apt/apt.conf.d/20auto-upgrades` mit `APT::Periodic::Update-Package-Lists "1";` und `APT::Periodic::Unattended-Upgrade "1";`, Wert in Tagen, "0" schaltet ab -> Folie 3
- `sudo unattended-upgrade -v --dry-run` simuliert ohne Änderungen, Protokolle in `/var/log/unattended-upgrades` -> Folie 4
- `Unattended-Upgrade::Automatic-Reboot` Standard "false", bei true Neustart "without confirmation", `Automatic-Reboot-Time` Standard "now", auch "hh:mm" möglich -> Folie 5
- Neue Paketquelle wird nur über Allowed-Origins berücksichtigt -> Folie 5

## Offene Punkte
- Gilt für Ubuntu. Debian nutzt dasselbe Paket, die Debian-Wiki-Seite war nicht lesbar (Bot-Schutz), deshalb nur Ubuntu als Quelle genannt
