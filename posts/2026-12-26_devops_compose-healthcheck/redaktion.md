# Redaktion Karussell Docker Compose Healthcheck in 5 Zeilen

- Vorrat über die Feiertage, Praxistipp im Stil von Docker härten und SSH härten, nur TikTok
- Musik Around the World von Daft Punk

## Belegte Aussagen
- Docker Docs startup-order: Compose wartet nur auf running, nicht auf ready. condition service_healthy, restart true, Beispiel mit pg_isready, interval 10s, retries 5, start_period 30s, timeout 10s
- Eigenes Fachwissen: unhealthy löst ohne Swarm keinen Neustart aus
