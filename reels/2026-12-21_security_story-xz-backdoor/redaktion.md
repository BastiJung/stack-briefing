# Redaktion 2026-12-21_security_story-xz-backdoor

- Format Story-Reel (Test nach hoodinformatik-Analyse, 21.12.2026), zeitlos, Vorfall mit Wendung und Lehre fürs Homelab
- Zielgruppe Homelab- und IT-Interessierte
- Geplante Länge etwa 34 s, 74 Wörter
- Abschluss ohne Handlungsaufforderung, Lehre als letzter Satz
- Screenshots aus den Primärquellen, gelbe Markierung von uns gesetzt

## Quellen
- Andres Freund, oss-security, backdoor in upstream xz/liblzma leading to ssh server compromise (29.03.2024), https://www.openwall.com/lists/oss-security/2024/03/29/4 . Belegt SSH-Login 0,299 s vorher und 0,807 s nachher, betroffen xz 5.6.0 und 5.6.1, kaum in Distributionen, meist Vorabversionen
- Infosecurity Magazine, https://www.infosecurity-magazine.com/news/backdoor-xz-utils-linux-open-source/ . Belegt Umgehen der SSHD-Anmeldung und Täter als Maintainer über Jahre
- Wikipedia XZ Utils backdoor, CVE-2024-3094, Jia Tan
