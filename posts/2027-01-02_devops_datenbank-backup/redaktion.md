# Redaktion Karussell Datenbank Backup in 3 Schritten

- Fortsetzung zum restic-Karussell, Anlass ist die Frage von mike auf TikTok (MySQL und Postgres in LXC und Docker auf Proxmox), nur TikTok
- Musik Strobe von deadmau5

## Belegte Aussagen
- PostgreSQL Doku pg_dump: "makes consistent exports even if the database is being used concurrently", pg_dump nur eine Datenbank, pg_dumpall alle samt Rollen
- MySQL 8.4 Doku mysqldump: --single-transaction konsistent nur für InnoDB, blockiert keine Anwendungen
- Docker Hub mysql: Dump und Restore per docker exec mit $MYSQL_ROOT_PASSWORD
- restic Doku 030: RESTIC_PASSWORD_FILE
- Script mit MySQL 8.0, PostgreSQL 16 und restic lokal getestet (docker exec durch Ersatzbefehl nachgestellt), pct exec nicht getestet
- Beim Rückweg meldet Postgres "role postgres already exists", das ist harmlos
