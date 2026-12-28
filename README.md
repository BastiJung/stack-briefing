# stack-briefing

Bilder und Quellen für den Instagram-Account **@stack.briefing**: tägliche IT-Posts zu KI, Security, DevOps und Homelab.

## Aufbau

- `posts/<datum>_<thema>_<slug>/`: ein Ordner pro Post
  - `spec.json`: Inhalt der Slides
  - `caption.md`: Caption (DE + EN) mit Hashtags
  - `*_01.png …`: fertige Slides für Instagram (1080×1350)
  - `*_story_01.png …`: dieselben Slides im Hochformat für TikTok (1080×1920)
  - `tiktok.md`: kurze Caption für TikTok
- `tools/render.py`: erzeugt die Slides aus `spec.json`
- `reels/<datum>_<thema>_<slug>/`: Reels mit `reel.html` (Animation), `reel.mp4` und `caption.md`
- `tools/render_reel.py`: rendert ein Reel aus `reel.html`
- `tools/stacky/`: Reels mit dem Maskottchen Stacky und eingesprochener Stimme (Posen, Renderer, Anleitung in `tools/stacky/README.md`)
- `tools/layouts.py` und `vorlagen/`: Layouts Kassenbon, Linienplan und Handbuch, Anleitung in `vorlagen/README.md`
- `tools/stilcheck.py`: prüft Slides und Captions auf Gedankenstriche, Doppelpunkte und Semikolons
- `brand/`: Profilbilder

Buffer lädt die Slides über `raw.githubusercontent.com` und legt jeden Post als Entwurf an. Freigegeben wird von Hand in Buffer.

## Slides neu erzeugen

```bash
pip install playwright && playwright install chromium
python3 tools/render.py posts/<ordner>/spec.json posts/<ordner>/
```
