"""
generate_assets.py
------------------
Generates all placeholder transparent PNG assets used by the Princess AR app.
Run once before launching main.py, or let main.py call it automatically.

Output files
------------
  assets/wand/silver.png
  assets/crowns/yellow.png
  assets/crowns/silver.png
  assets/necklaces/gold.png
  assets/necklaces/silver.png
  assets/necklaces/diamond.png
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ── output directories ───────────────────────────────────────────────────────
BASE = os.path.join(os.path.dirname(__file__), "assets")
DIRS = {
    "wand":      os.path.join(BASE, "wand"),
    "crowns":    os.path.join(BASE, "crowns"),
    "necklaces": os.path.join(BASE, "necklaces"),
}
for d in DIRS.values():
    os.makedirs(d, exist_ok=True)


# ── helpers ──────────────────────────────────────────────────────────────────

def new_canvas(w: int, h: int) -> Image.Image:
    """Fully transparent RGBA canvas."""
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def save(img: Image.Image, path: str) -> None:
    img.save(path, "PNG")
    print(f"  saved → {path}")


def star_polygon(cx: float, cy: float, r_out: float, r_in: float, n: int = 5):
    """Return vertices of an n-point star centred at (cx, cy)."""
    pts = []
    for i in range(n * 2):
        angle = math.pi / n * i - math.pi / 2
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    return pts


def add_sparkles(draw: ImageDraw.ImageDraw, cx: int, cy: int,
                 n: int, radius: int, color: tuple) -> None:
    """Scatter small bright dots around (cx, cy)."""
    rng    = np.random.default_rng(42)
    angles = rng.uniform(0, 2 * math.pi, n)
    dists  = rng.uniform(radius * 0.3, radius, n)
    for a, d in zip(angles, dists):
        x = int(cx + d * math.cos(a))
        y = int(cy + d * math.sin(a))
        r = int(rng.integers(2, 5))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)


# ═══════════════════════════════════════════════════════════════════════════ #
#  WAND                                                                       #
# ═══════════════════════════════════════════════════════════════════════════ #

def make_wand_silver(path: str) -> None:
    """
    Sparkly silver wand.
    Canvas: 120 × 320 px, transparent background.
    Tip is near (100, 18) — anchor point for index-finger tip overlay.
    """
    W, H = 120, 320
    img  = new_canvas(W, H)
    draw = ImageDraw.Draw(img)

    # tapered shaft from tip to handle
    shaft_pts = [(98, 18), (104, 24), (38, 304), (22, 298)]
    draw.polygon(shaft_pts, fill=(180, 190, 200, 230))
    draw.line([(95, 22), (32, 298)], fill=(230, 240, 255, 200), width=3)

    # 5-point star at tip
    star = star_polygon(100, 18, 18, 8)
    draw.polygon(star, fill=(255, 255, 230, 255))
    star_inner = star_polygon(100, 18, 13, 5)
    draw.polygon(star_inner, fill=(255, 220, 100, 255))

    add_sparkles(draw, 100, 18, n=22, radius=28, color=(255, 255, 200, 220))
    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
    save(img, path)


# ═══════════════════════════════════════════════════════════════════════════ #
#  CROWNS                                                                     #
# ═══════════════════════════════════════════════════════════════════════════ #

def make_crown(path: str, body_color: tuple, gem_color: tuple,
               highlight: tuple) -> None:
    """
    5-spike crown with gem accents.
    Canvas: 300 × 160 px.  Crown baseline at bottom of canvas.
    """
    W, H     = 300, 160
    img      = new_canvas(W, H)
    draw     = ImageDraw.Draw(img)
    band_y0  = 100
    band_y1  = 150

    # crown band
    draw.rounded_rectangle([10, band_y0, W - 10, band_y1],
                            radius=8, fill=(*body_color, 230))
    draw.rounded_rectangle([10, band_y0, W - 10, band_y0 + 12],
                            radius=4, fill=(*highlight, 180))

    # 5 spikes
    spike_bases_x = [30, 85, 150, 215, 270]
    spike_tip_y   = [30,  10,   0,  10,  30]
    for bx, ty in zip(spike_bases_x, spike_tip_y):
        draw.polygon([(bx - 22, band_y0), (bx, ty), (bx + 22, band_y0)],
                     fill=(*body_color, 240))
        draw.line([(bx - 22, band_y0), (bx, ty)], fill=(*highlight, 200), width=2)
        draw.line([(bx, ty), (bx + 22, band_y0)], fill=(*highlight, 200), width=2)

    # gems at spike tips
    for bx, ty in zip(spike_bases_x, spike_tip_y):
        r = 9
        draw.ellipse([bx - r, ty - r, bx + r, ty + r],
                     fill=(*gem_color, 255), outline=(255, 255, 255, 180), width=2)
        draw.ellipse([bx - r + 2, ty - r + 2, bx - 2, ty - 2],
                     fill=(255, 255, 255, 160))

    # band gems
    for gx in [90, 150, 210]:
        gy = (band_y0 + band_y1) // 2
        r  = 10
        draw.ellipse([gx - r, gy - r, gx + r, gy + r],
                     fill=(*gem_color, 255), outline=(255, 255, 255, 180), width=2)
        draw.ellipse([gx - r + 2, gy - r + 2, gx - 2, gy - 2],
                     fill=(255, 255, 255, 150))

    save(img, path)


# ═══════════════════════════════════════════════════════════════════════════ #
#  NECKLACES                                                                  #
# ═══════════════════════════════════════════════════════════════════════════ #

def make_necklace(path: str, chain_color: tuple, gem_color: tuple,
                  highlight: tuple, n_gems: int = 7) -> None:
    """
    Curved necklace chain with evenly-spaced gem drops.
    Canvas: 400 × 120 px, transparent background.
    The arc apex sits at roughly y = 60 (vertical midpoint), so overlay_image()
    can centre the asset on the neck landmark.

    Parameters
    ----------
    chain_color : BGR-order tuple for the chain links
    gem_color   : BGR-order tuple for the pendant gems
    highlight   : lighter shade for gem shine
    n_gems      : number of small gems on the chain arc
    """
    W, H  = 400, 120
    img   = new_canvas(W, H)
    draw  = ImageDraw.Draw(img)

    # ── arc chain ───────────────────────────────────────────────────────────
    # We approximate the arc by drawing a thick curved polyline using
    # a semicircle parametrised from 200° to 340° (opening upward).
    cx_arc, cy_arc = W // 2, -30   # arc centre placed above canvas top
    r_arc          = 105
    arc_pts        = []
    for deg in range(200, 341, 4):
        rad = math.radians(deg)
        arc_pts.append((
            int(cx_arc + r_arc * math.cos(rad)),
            int(cy_arc + r_arc * math.sin(rad)),
        ))

    # draw thick chain (outer dark, inner highlight)
    if len(arc_pts) >= 2:
        for i in range(len(arc_pts) - 1):
            cv2_pts = arc_pts   # we'll use PIL draw.line, not cv2
        draw.line(arc_pts, fill=(*chain_color, 220), width=8)
        draw.line(arc_pts, fill=(*highlight,   150), width=3)

    # ── pendant gem drops along the arc ─────────────────────────────────────
    # Evenly sample n_gems positions across the arc
    total_pts = len(arc_pts)
    indices   = [int(i * (total_pts - 1) / (n_gems - 1)) for i in range(n_gems)]
    gem_sizes = [8, 10, 12, 15, 12, 10, 8]   # larger gem in centre

    for idx, g_idx in enumerate(indices):
        gx, gy = arc_pts[g_idx]
        r      = gem_sizes[idx] if idx < len(gem_sizes) else 10
        # drop line from chain to gem
        draw.line([(gx, gy), (gx, gy + r + 4)],
                  fill=(*chain_color, 200), width=2)
        # gem ellipse
        draw.ellipse([gx - r, gy + 4, gx + r, gy + 4 + r * 2],
                     fill=(*gem_color, 255),
                     outline=(*highlight, 200), width=2)
        # gem shine
        draw.ellipse([gx - r + 2, gy + 6, gx, gy + 6 + r],
                     fill=(255, 255, 255, 140))

    # ── clasp dots at ends ───────────────────────────────────────────────────
    for end_pt in [arc_pts[0], arc_pts[-1]]:
        ex, ey = end_pt
        draw.ellipse([ex - 5, ey - 5, ex + 5, ey + 5],
                     fill=(*highlight, 200))

    save(img, path)


# ═══════════════════════════════════════════════════════════════════════════ #
#  ENTRY POINT                                                                #
# ═══════════════════════════════════════════════════════════════════════════ #

def generate_all() -> None:
    print("Generating wand …")
    make_wand_silver(os.path.join(DIRS["wand"], "silver.png"))

    print("Generating crowns …")
    make_crown(
        os.path.join(DIRS["crowns"], "yellow.png"),
        body_color=(220, 180, 20),
        gem_color =(255, 80,  80),
        highlight =(255, 240, 120),
    )
    make_crown(
        os.path.join(DIRS["crowns"], "silver.png"),
        body_color=(180, 190, 200),
        gem_color =(150, 220, 255),
        highlight =(240, 245, 255),
    )

    print("Generating necklaces …")
    make_necklace(
        os.path.join(DIRS["necklaces"], "gold.png"),
        chain_color=(180, 140,  10),   # warm gold
        gem_color  =(200, 100,  20),   # amber/topaz
        highlight  =(255, 220, 100),
    )
    make_necklace(
        os.path.join(DIRS["necklaces"], "silver.png"),
        chain_color=(160, 170, 180),   # cool silver
        gem_color  =(100, 180, 220),   # aquamarine
        highlight  =(230, 240, 255),
    )
    make_necklace(
        os.path.join(DIRS["necklaces"], "diamond.png"),
        chain_color=(200, 200, 210),   # platinum
        gem_color  =(220, 240, 255),   # ice-blue diamond
        highlight  =(255, 255, 255),
        n_gems=9,                      # more stones for the diamond variant
    )

    print("Done!  All assets written to assets/")


if __name__ == "__main__":
    generate_all()
