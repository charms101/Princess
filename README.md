# 👑 Princess AR — Real-Time Hand-Gesture Transformation

An interactive augmented-reality experience built with **OpenCV** and
**MediaPipe**.  Raise your hand to summon a sparkly wand, then wave it near
your head to swap crowns, or near your torso to change dresses.

---

## Requirements

```
Python 3.9+
opencv-python
mediapipe
numpy
Pillow
```

Install all at once:
```bash
pip install opencv-python mediapipe numpy Pillow
```

---

## Quick Start

```bash
# 1 — generate the placeholder art assets (only needed once)
python generate_assets.py

# 2 — run the AR app
python main.py
```

`main.py` will auto-call `generate_assets.py` on first run if assets are
missing, so step 1 is optional.

---

## Controls

| Action | Effect |
|--------|--------|
| Raise wrist above shoulders | Activate wand (hold 0.4 s to confirm) |
| Move wand in **head zone** | Cycle crown (yellow → silver → …) |
| Move wand in **torso zone** | Cycle dress (pink → blue → purple → yellow → …) |
| `r` | Reset crown and dress to defaults |
| `q` / `ESC` | Quit |

---

## Project Structure

```
princess_ar/
├── main.py               ← AR application (entry point)
├── generate_assets.py    ← Procedural PNG asset generator
├── README.md
└── assets/
    ├── wand/
    │   └── silver.png
    ├── crowns/
    │   ├── yellow.png    (default)
    │   └── silver.png
    └── dresses/
        ├── barbie_pink.png  (default)
        ├── blue.png
        ├── purple.png
        └── yellow.png
```

Replace any PNG with your own transparent artwork of the same name and it
will be picked up automatically — no code changes required.

---

## Architecture Overview

```
WebcamFrame
    │
    ├── MediaPipe Hands    → hand landmarks (21 pts)
    ├── MediaPipe Pose     → shoulder / hip positions
    └── MediaPipe FaceMesh → forehead / temple positions
             │
     ┌───────┴────────┐
     │   Logic Layer  │
     │                │
     │  GestureDetect  ── wand_active (bool, debounced 0.4 s)
     │  ZoneDetect     ── head / torso zone boundary (dynamic)
     │  MovementCalc   ── Euclidean Δ wand position > threshold
     │  CooldownCheck  ── per-zone 1 s cooldown
     │  Smoother       ── exponential smoothing α = 0.65–0.70
     │
     └───────┬────────┘
             │
     ┌───────┴────────┐
     │  Render Layer  │
     │                │
     │  render_dress  ── anchored to shoulder midpoint, scaled to torso
     │  render_crown  ── anchored to forehead, scaled to temple width
     │  wand overlay  ── anchored to index-finger tip, rotated to hand angle
     │  sparkles      ── random dots near wand tip (animated each frame)
     │  zone tint     ── semi-transparent band in active zone
     │  flash FX      ── white fade-out on crown/dress change
     └────────────────┘
```

---

## Swapping in Real Artwork

All overlays are transparent PNGs (RGBA).  Coordinate conventions:

| Asset | Canvas origin | Anchor placed at |
|-------|--------------|-----------------|
| Wand  | Tip near top-right of canvas | Index finger tip |
| Crown | Bottom of crown band = bottom of canvas | Above forehead landmark |
| Dress | Shoulder seam = top of canvas | Shoulder midpoint |

Keep these conventions when creating custom art so positioning stays correct
without any code changes.
