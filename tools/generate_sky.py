"""LEGENDS & NIGHTMARES - Alpha 0.9: medieval sky textures.

Bedrock reads sun/moon from the resource pack:
  textures/environment/sun.png          (32x32)
  textures/environment/moon_phases.png  (128x64, 4 columns x 2 rows of 32x32)

This is the closest an addon can get to "shaders": the world sky is drawn by
RenderDragon and cannot be replaced by a pack, but its textures can.
"""
import math
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "ln_addon", "RP")
OUT = os.path.join(RP, "textures", "environment")

SUN_CORE = (255, 226, 140)
SUN_MID = (242, 190, 74)
SUN_EDGE = (196, 138, 38)
MOON_LIGHT = (232, 236, 246)
MOON_MID = (198, 202, 216)
MOON_DARK = (150, 154, 172)


def sun():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y in range(32):
        for x in range(32):
            dx, dy = x - 15.5, y - 15.5
            d = math.sqrt(dx * dx + dy * dy)
            angle = math.atan2(dy, dx)
            ray = 0.5 + 0.5 * math.sin(angle * 8)
            if d <= 8.5:
                px[x, y] = (*SUN_CORE, 255)
            elif d <= 11.5:
                px[x, y] = (*SUN_MID, 255)
            elif d <= 12.5 + ray * 2.2:
                k = 1.0 - (d - 12.5) / 3.0
                if k > 0:
                    px[x, y] = (SUN_EDGE[0], SUN_EDGE[1], SUN_EDGE[2], int(150 * k))
    return img


def moon_phase(index):
    """0..7 phases: 0 = new, 4 = full."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y in range(32):
        for x in range(32):
            dx, dy = (x - 15.5) / 11.5, (y - 15.5) / 11.5
            if dx * dx + dy * dy > 1.0:
                continue
            # terminator: fraction of the disc lit from the right
            lit = (index + 1) / 8.0
            t = (dx + 1) / 2.0
            if t > 1.0 - lit:
                shade = MOON_LIGHT if t > 0.72 else MOON_MID
                px[x, y] = (*shade, 255)
            else:
                px[x, y] = (*MOON_DARK, 255)
    for cx, cy, r in ((11, 12, 2), (20, 19, 3), (15, 24, 2)):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and 0 <= x < 32 and 0 <= y < 32:
                    rr, gg, bb, aa = px[x, y]
                    if aa:
                        px[x, y] = (max(rr - 22, 0), max(gg - 22, 0), max(bb - 18, 0), aa)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    sun().save(os.path.join(OUT, "sun.png"))
    sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    for i in range(8):
        phase = moon_phase(i)
        sheet.alpha_composite(phase, ((i % 4) * 32, (i // 4) * 32))
    sheet.save(os.path.join(OUT, "moon_phases.png"))
    print("sky: sun.png, moon_phases.png")


if __name__ == "__main__":
    main()
