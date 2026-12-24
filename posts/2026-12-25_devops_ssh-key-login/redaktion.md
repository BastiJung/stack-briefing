# Redaktion Karussell SSH Login mit Key in 4 Schritten

- Vorrat über die Feiertage, Praxistipp im Stil von Docker härten und SSH härten, nur TikTok
- Musik Insomnia von Faithless

## Belegte Aussagen
- ssh-keygen(1): -t ed25519, Passphrase wird abgefragt und darf leer sein
- ssh-copy-id(1): kopiert nur .pub, meldet sich per Passwort an
- ssh_config(5): Host, HostName, User, IdentityFile, IdentitiesOnly nutzt nur konfigurierte Schlüssel
- Eigenes Fachwissen, nicht extra belegt: ssh-copy-id fehlt im Windows OpenSSH, ist aber in Git Bash dabei
- Anlass: Kommentar unter SSH härten, wie man danach zugreift
