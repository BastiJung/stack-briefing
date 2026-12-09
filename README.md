# stack-briefing

Bilder und Quellen für den Instagram-Account **@stack.briefing**: tägliche IT-Posts zu KI, Security, DevOps und Homelab.

## Aufbau

- `posts/<datum>_<thema>_<slug>/`: ein Ordner pro Post
  - `spec.json`: Inhalt der Slides
  - `caption.md`: Caption (DE + EN) mit Hashtags
  - `*_01.png …`: fertige Slides (1080×1350)
- `tools/render.py`: erzeugt die Slides aus `spec.json`
- `brand/`: Profilbilder

Buffer lädt die Slides über `raw.githubusercontent.com` und legt jeden Post als Entwurf an. Freigegeben wird von Hand in Buffer.

## Slides neu erzeugen

```bash
pip install playwright && playwright install chromium
python3 tools/render.py posts/<ordner>/spec.json posts/<ordner>/
```
