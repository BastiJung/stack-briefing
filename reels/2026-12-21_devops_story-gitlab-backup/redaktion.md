# Redaktion 2026-12-21_devops_story-gitlab-backup

- Format Story-Reel (Test nach hoodinformatik-Analyse, 21.12.2026), zeitlos, Vorfall mit Wendung und Lehre fürs Homelab
- Zielgruppe Homelab- und IT-Interessierte
- Geplante Länge etwa 33 s, 72 Wörter
- Abschluss ohne Handlungsaufforderung, Lehre als letzter Satz
- Screenshots aus den Primärquellen, gelbe Markierung von uns gesetzt

## Quellen
- GitLab, Postmortem of database outage of January 31 (10.02.2017), https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/ . Belegt Löschen auf Primary statt Secondary, rund 300 GB, Abbruch nach ein bis zwei Sekunden, S3-Bucket leer wegen pg_dump 9.2 gegen PostgreSQL 9.6, Wiederherstellung aus LVM-Snapshot von rund 6 Stunden vorher, rund 5.000 Projekte betroffen
