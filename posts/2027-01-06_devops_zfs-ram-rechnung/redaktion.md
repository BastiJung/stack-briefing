# Redaktion Karussell Wie viel RAM ZFS braucht

Gebaut am 2027-01-01 für 2027-01-06

- Zieldatum. Belegt in posts/ und Buffer bis 2027-01-05, also 2027-01-06 (Mittwoch, Bereich Proxmox, Unraid oder TrueNAS)
- Layout kassenbon laut tools/layouts.py --naechstes
- Vorrat danach fünf geplante Karussells nach heute (02.01. bis 06.01.), kein zweites nötig
- Musik Technologic von Daft Punk

## Kandidaten
- ZFS RAM-Rechnung auf Proxmox mit Faustregel und zfs_arc_max (gewählt). Speichern-Grund, wer einen Pool plant oder sich über vollen RAM wundert, rechnet nach und kopiert die Zeile
- Unraid Parität, wie viel Platz nach der Paritätsplatte bleibt (später möglich)
- TrueNAS RAIDZ, nutzbare Kapazität nach Layout (Überhang genau belegen, später möglich)

## Belegte Aussagen
- Proxmox Wiki ZFS on Linux, zuletzt geändert am 21.05.2026, https://pve.proxmox.com/wiki/ZFS_on_Linux
  - "ZFS uses 10 % of the host memory, clamped to a maximum of 16 GiB, for the ARC by default", wird bei der Installation in /etc/modprobe.d/zfs.conf geschrieben
  - Vor Proxmox VE 8.1 galt der ZFS-Standard, 62,5 % ab ZFS 2.3.0, sonst 50 %
  - Faustregel "at least 2 GiB Base + 1 GiB/TiB-Storage", Beispiel 8 TiB ergibt 10 GiB
  - options zfs zfs_arc_max=8589934592 begrenzt auf 8 GiB, update-initramfs -u -k all nötig, wenn root auf ZFS liegt, danach Neustart
  - zfs_arc_max wird ignoriert, wenn der Wert nicht über zfs_arc_min liegt
- Doku-Patch local-zfs rephrase ARC limit, März 2026, https://lore.proxmox.com/all/DGZZQKJBJK7L.24HWCXZ4JGJ35@proxmox.com/raw
- Eigene Rechnung per Python, 2 plus TiB-Zahl, 64 GiB mal 10 % gleich 6,4 GiB, 8 mal 2 hoch 30 gleich 8589934592
