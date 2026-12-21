"""LEGENDS & NIGHTMARES - generator for items, icons, recipes, lang files."""
import json
import os
import random
import shutil

from PIL import Image, ImageDraw

from spec import EXTRA_COMPONENTS, ITEMS, PALETTES, RECIPES, SPAWN_EGGS, NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "ln_addon", "BP")
RP = os.path.join(ROOT, "ln_addon", "RP")


def hx(c):
    if isinstance(c, tuple):
        return c if len(c) == 4 else c + (255,)
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


SS = 8
ICON_OUT = 32


class ScaledDraw:
    """Draws in the classic 16x16 coordinate space onto a supersampled canvas."""

    def __init__(self, img):
        self._d = ImageDraw.Draw(img)

    def rectangle(self, box, fill=None, **kw):
        self._d.rectangle([c * SS for c in box], fill=fill, **kw)

    def polygon(self, pts, fill=None, **kw):
        self._d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill, **kw)

    def ellipse(self, box, fill=None, **kw):
        self._d.ellipse([c * SS for c in box], fill=fill, **kw)

    def line(self, xy, fill=None, width=1, **kw):
        pts = [c * SS for c in xy]
        self._d.line(pts, fill=fill, width=max(1, width * SS), **kw)

    def point(self, xy, fill=None, **kw):
        self._d.point((xy[0] * SS, xy[1] * SS), fill=fill, **kw)

    def arc(self, box, start, end, fill=None, width=1, **kw):
        self._d.arc([c * SS for c in box], start, end, fill=fill,
                    width=max(1, width * SS), **kw)


def icon():
    return Image.new("RGBA", (16 * SS, 16 * SS), (0, 0, 0, 0))


def finish(img):
    return img.resize((ICON_OUT, ICON_OUT), Image.LANCZOS)


def rect(d, x0, y0, x1, y1, col):
    d.rectangle([x0, y0, x1, y1], fill=hx(col))


def poly(d, pts, col):
    d.polygon(pts, fill=hx(col))


def disc(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hx(col))


# --- icon shapes ------------------------------------------------------------
def s_ingot(d, p, s, dk, lt):
    poly(d, [(4, 11), (5, 5), (11, 5), (12, 11)], p)
    rect(d, 5, 5, 11, 5, lt)
    rect(d, 4, 10, 12, 11, dk)
    rect(d, 6, 6, 7, 6, lt)


def s_gem(d, p, s, dk, lt):
    poly(d, [(8, 2), (12, 6), (8, 14), (4, 6)], p)
    poly(d, [(8, 2), (8, 14), (4, 6)], dk)
    poly(d, [(8, 2), (10, 5), (8, 7), (6, 5)], lt)


def s_scale(d, p, s, dk, lt):
    poly(d, [(8, 2), (13, 5), (12, 11), (8, 14), (4, 11), (3, 5)], dk)
    poly(d, [(8, 3), (12, 6), (11, 10), (8, 13), (5, 10), (4, 6)], p)
    rect(d, 6, 6, 10, 6, s)
    rect(d, 6, 9, 10, 9, s)
    rect(d, 7, 4, 9, 4, lt)


def s_orb(d, p, s, dk, lt):
    disc(d, 8, 8, 6, dk)
    disc(d, 8, 8, 5, p)
    disc(d, 8, 7, 3, s)
    disc(d, 6, 6, 1, lt)


def s_dust(d, p, s, dk, lt):
    rnd = random.Random(sum(p))
    poly(d, [(3, 13), (5, 10), (7, 9), (9, 9), (11, 11), (13, 13)], p)
    rect(d, 3, 13, 13, 13, dk)
    for _ in range(9):
        x = rnd.randint(4, 12)
        y = rnd.randint(5, 12)
        rect(d, x, y, x, y, rnd.choice([s, lt, p]))


def s_bone(d, p, s, dk, lt):
    rect(d, 7, 4, 8, 11, p)
    rect(d, 7, 4, 8, 4, lt)
    for (x, y) in [(5, 3), (9, 3), (5, 11), (9, 11)]:
        rect(d, x, y, x + 1, y + 1, p)
    rect(d, 5, 3, 10, 3, s)
    rect(d, 5, 12, 10, 12, dk)


def s_feather(d, p, s, dk, lt):
    poly(d, [(11, 2), (9, 6), (6, 10), (3, 14), (6, 12), (9, 9), (12, 5)], p)
    poly(d, [(11, 2), (12, 5), (9, 9), (6, 12), (9, 6)], s)
    rect(d, 3, 14, 4, 14, dk)
    rect(d, 10, 3, 10, 3, lt)


def s_shard(d, p, s, dk, lt):
    poly(d, [(8, 1), (11, 7), (9, 14), (6, 9), (5, 5)], dk)
    poly(d, [(8, 2), (10, 7), (9, 13), (7, 9), (6, 5)], p)
    poly(d, [(8, 3), (9, 7), (8, 10), (7, 7)], lt)


def s_plank(d, p, s, dk, lt):
    for i, y in enumerate((3, 7, 11)):
        rect(d, 2, y, 13, y + 2, p if i % 2 == 0 else s)
        rect(d, 2, y, 13, y, lt)
        rect(d, 2, y + 2, 13, y + 2, dk)
    rect(d, 3, 4, 3, 4, dk)
    rect(d, 12, 8, 12, 8, dk)


def s_seal(d, p, s, dk, lt):
    rect(d, 5, 11, 6, 14, dk)
    rect(d, 9, 11, 10, 14, dk)
    disc(d, 8, 7, 5, dk)
    disc(d, 8, 7, 4, p)
    disc(d, 8, 7, 2, s)
    rect(d, 7, 5, 7, 5, lt)


def s_shield(d, p, s, dk, lt):
    poly(d, [(8, 1), (13, 3), (12, 10), (8, 15), (4, 10), (3, 3)], dk)
    poly(d, [(8, 2), (12, 4), (11, 10), (8, 14), (5, 10), (4, 4)], p)
    poly(d, [(8, 4), (10, 5), (10, 9), (8, 12), (6, 9), (6, 5)], s)
    rect(d, 7, 6, 8, 8, lt)


def s_book(d, p, s, dk, lt):
    rect(d, 3, 2, 12, 13, dk)
    rect(d, 4, 3, 12, 12, p)
    rect(d, 4, 3, 5, 12, s)
    rect(d, 11, 3, 12, 12, lt)
    rect(d, 6, 5, 10, 5, dk)
    rect(d, 6, 7, 10, 7, dk)


def s_scroll(d, p, s, dk, lt):
    rect(d, 3, 2, 12, 13, dk)
    rect(d, 4, 3, 11, 12, p)
    rect(d, 4, 3, 11, 3, lt)
    rect(d, 1, 2, 4, 4, dk)
    rect(d, 2, 2, 4, 3, s)
    rect(d, 1, 11, 4, 13, dk)
    rect(d, 2, 12, 4, 12, s)
    rect(d, 11, 2, 14, 4, dk)
    rect(d, 11, 2, 13, 3, s)
    rect(d, 11, 11, 14, 13, dk)
    rect(d, 11, 12, 13, 12, s)
    for y in (6, 8, 10):
        rect(d, 5, y, 10, y, dk)


def s_key(d, p, s, dk, lt):
    disc(d, 8, 5, 3, dk)
    disc(d, 8, 5, 2, p)
    rect(d, 7, 7, 8, 13, p)
    rect(d, 9, 10, 11, 11, p)
    rect(d, 9, 12, 10, 13, p)
    rect(d, 7, 7, 8, 7, lt)


def s_cloth(d, p, s, dk, lt):
    rect(d, 2, 3, 13, 12, dk)
    rect(d, 3, 4, 12, 11, p)
    rect(d, 3, 4, 12, 5, lt)
    rect(d, 3, 9, 12, 10, s)
    rect(d, 7, 4, 8, 11, dk)


def s_bricks(d, p, s, dk, lt):
    rect(d, 2, 3, 13, 13, dk)
    for row, y in enumerate((4, 7, 10)):
        off = 0 if row % 2 == 0 else 2
        for x in range(3 + off, 13, 5):
            rect(d, x, y, min(x + 3, 12), y + 2, p if row % 2 == 0 else s)
    rect(d, 2, 3, 13, 3, lt)


def s_gear(d, p, s, dk, lt):
    disc(d, 8, 8, 5, dk)
    disc(d, 8, 8, 4, p)
    for (x, y) in [(7, 1), (7, 14), (1, 7), (14, 7)]:
        rect(d, x, y, x + 1, y + 1, p)
    disc(d, 8, 8, 2, dk)
    disc(d, 8, 8, 1, s)
    rect(d, 6, 5, 6, 5, lt)


def s_badge(d, p, s, dk, lt):
    disc(d, 8, 6, 4, dk)
    disc(d, 8, 6, 3, p)
    disc(d, 8, 6, 1, s)
    poly(d, [(6, 9), (10, 9), (9, 14), (8, 12), (7, 14)], dk)
    rect(d, 7, 4, 7, 4, lt)


def s_bag(d, p, s, dk, lt):
    rect(d, 7, 2, 8, 4, dk)
    rect(d, 4, 4, 11, 13, dk)
    rect(d, 5, 5, 10, 12, p)
    rect(d, 5, 5, 10, 7, s)
    rect(d, 7, 8, 8, 8, dk)
    rect(d, 6, 9, 9, 9, lt)


def s_hammer(d, p, s, dk, lt):
    rect(d, 8, 2, 13, 6, dk)
    rect(d, 9, 3, 12, 5, p)
    rect(d, 9, 3, 12, 3, lt)
    for i in range(6):
        rect(d, 8 - i // 2, 6 + i, 8 - i // 2, 7 + i, s)
    rect(d, 2, 12, 3, 13, dk)


def s_trophy(d, p, s, dk, lt):
    poly(d, [(4, 2), (12, 2), (11, 8), (8, 10), (5, 8)], p)
    rect(d, 4, 2, 12, 2, lt)
    poly(d, [(3, 3), (4, 3), (4, 6), (3, 6)], dk)
    poly(d, [(12, 3), (13, 3), (13, 6), (12, 6)], dk)
    rect(d, 7, 10, 8, 12, s)
    rect(d, 4, 13, 11, 13, dk)
    rect(d, 6, 6, 6, 6, s)


def s_map(d, p, s, dk, lt):
    rect(d, 2, 3, 13, 12, dk)
    rect(d, 3, 4, 12, 11, p)
    rect(d, 6, 4, 6, 11, s)
    rect(d, 9, 4, 9, 11, s)
    rect(d, 4, 7, 5, 7, dk)
    rect(d, 7, 9, 8, 9, dk)
    rect(d, 10, 4, 11, 5, "#c03030")
    rect(d, 10, 6, 11, 7, "#c03030")


def s_lantern(d, p, s, dk, lt):
    rect(d, 7, 1, 8, 3, dk)
    rect(d, 4, 3, 11, 13, dk)
    rect(d, 5, 4, 10, 12, p)
    rect(d, 6, 6, 9, 10, lt)
    rect(d, 5, 4, 10, 4, s)
    rect(d, 5, 12, 10, 12, s)


def s_rope(d, p, s, dk, lt):
    for r in (5, 4):
        d.arc([8 - r, 8 - r, 8 + r, 8 + r], 0, 360, fill=hx(p if r == 5 else s))
    rect(d, 7, 7, 8, 8, dk)
    rect(d, 10, 2, 11, 3, dk)


def s_trap(d, p, s, dk, lt):
    d.arc([2, 3, 13, 14], 200, 340, fill=hx(dk), width=2)
    d.arc([3, 4, 12, 13], 200, 340, fill=hx(p), width=1)
    for x in (3, 6, 9, 12):
        rect(d, x, 2, x, 4, s)
    rect(d, 7, 8, 8, 10, dk)


def s_bell(d, p, s, dk, lt):
    poly(d, [(8, 2), (11, 9), (12, 12), (4, 12), (5, 9)], dk)
    poly(d, [(8, 3), (10, 9), (11, 11), (5, 11), (6, 9)], p)
    rect(d, 6, 5, 9, 5, lt)
    rect(d, 4, 12, 11, 12, dk)
    rect(d, 7, 13, 8, 13, s)


def s_banner(d, p, s, dk, lt):
    rect(d, 2, 2, 3, 14, dk)
    rect(d, 4, 3, 12, 10, dk)
    rect(d, 5, 4, 11, 9, p)
    poly(d, [(5, 9), (11, 9), (8, 12)], dk)
    rect(d, 6, 5, 10, 5, s)
    rect(d, 7, 7, 9, 7, s)


def s_scale_tool(d, p, s, dk, lt):
    rect(d, 2, 3, 13, 3, p)
    rect(d, 7, 3, 8, 13, dk)
    rect(d, 6, 13, 9, 13, s)
    poly(d, [(2, 4), (5, 4), (4, 7), (3, 7)], s)
    poly(d, [(10, 4), (13, 4), (12, 7), (11, 7)], s)
    rect(d, 7, 3, 8, 3, lt)


def s_hide(d, p, s, dk, lt):
    poly(d, [(4, 2), (11, 2), (13, 5), (11, 8), (13, 11), (11, 14), (4, 14),
             (2, 11), (4, 8), (2, 5)], dk)
    poly(d, [(5, 3), (10, 3), (11, 5), (10, 8), (11, 11), (10, 13), (5, 13),
             (4, 11), (5, 8), (4, 5)], p)
    rect(d, 6, 6, 9, 6, s)
    rect(d, 7, 9, 8, 9, s)
    rect(d, 6, 4, 7, 4, lt)


def s_egg(d, p, s, dk, lt):
    d.ellipse([3, 1, 12, 14], fill=hx(dk))
    d.ellipse([4, 2, 11, 13], fill=hx(p))
    d.ellipse([5, 4, 7, 6], fill=hx(s))
    d.ellipse([8, 7, 10, 9], fill=hx(s))
    d.ellipse([6, 9, 7, 10], fill=hx(s))
    rect(d, 6, 3, 6, 3, lt)


def s_sword(d, p, s, dk, lt):
    rect(d, 7, 1, 8, 9, p)
    rect(d, 7, 1, 7, 3, lt)
    rect(d, 4, 10, 11, 10, s)
    rect(d, 4, 11, 11, 11, dk)
    rect(d, 7, 11, 8, 13, dk)
    rect(d, 6, 14, 9, 14, s)
    rect(d, 8, 1, 8, 1, lt)


def s_dagger(d, p, s, dk, lt):
    rect(d, 7, 3, 8, 9, p)
    rect(d, 7, 3, 7, 4, lt)
    rect(d, 5, 10, 10, 10, s)
    rect(d, 7, 11, 8, 12, dk)
    rect(d, 6, 13, 9, 13, s)


def s_warhammer(d, p, s, dk, lt):
    rect(d, 3, 2, 12, 6, dk)
    rect(d, 4, 3, 11, 5, p)
    rect(d, 4, 3, 11, 3, lt)
    rect(d, 5, 4, 5, 4, s)
    rect(d, 10, 4, 10, 4, s)
    rect(d, 7, 6, 8, 14, dk)
    rect(d, 7, 13, 8, 14, s)


def s_staff(d, p, s, dk, lt):
    rect(d, 7, 5, 8, 15, s)
    rect(d, 7, 5, 7, 15, lt)
    disc(d, 8, 3, 3, dk)
    disc(d, 8, 3, 2, p)
    rect(d, 8, 2, 8, 2, lt)
    rect(d, 6, 6, 9, 6, dk)


def s_helmet(d, p, s, dk, lt):
    # dome with crest, cheek guards and visor slit
    poly(d, [(3, 4), (12, 4), (13, 8), (13, 12), (2, 12), (2, 8)], dk)
    poly(d, [(4, 5), (11, 5), (12, 8), (12, 11), (3, 11), (3, 8)], p)
    rect(d, 4, 5, 11, 5, lt)
    rect(d, 6, 2, 9, 3, s)
    rect(d, 7, 0, 8, 2, lt)
    rect(d, 5, 7, 10, 8, dk)
    rect(d, 5, 7, 5, 10, s)
    rect(d, 10, 7, 10, 10, s)
    rect(d, 7, 13, 8, 14, dk)


def s_chestplate(d, p, s, dk, lt):
    # cuirass: broad shoulders, waist, belt and a central ridge
    rect(d, 2, 2, 13, 5, dk)
    rect(d, 3, 2, 12, 4, s)
    rect(d, 5, 1, 10, 4, p)
    poly(d, [(3, 5), (12, 5), (12, 9), (11, 13), (4, 13), (3, 9)], dk)
    poly(d, [(4, 5), (11, 5), (11, 9), (10, 12), (5, 12), (4, 9)], p)
    rect(d, 4, 5, 11, 5, lt)
    rect(d, 6, 5, 9, 6, s)
    rect(d, 7, 6, 8, 11, s)
    rect(d, 4, 10, 11, 10, dk)
    rect(d, 4, 11, 11, 11, s)
    rect(d, 2, 6, 2, 8, s)
    rect(d, 13, 6, 13, 8, s)


def s_leggings(d, p, s, dk, lt):
    rect(d, 3, 2, 12, 4, dk)
    rect(d, 4, 2, 11, 3, s)
    rect(d, 5, 3, 10, 3, p)
    rect(d, 4, 4, 7, 15, dk)
    rect(d, 8, 4, 11, 15, dk)
    rect(d, 5, 5, 6, 14, p)
    rect(d, 9, 5, 10, 14, p)
    rect(d, 5, 5, 6, 5, lt)
    rect(d, 9, 5, 10, 5, lt)
    rect(d, 4, 12, 7, 12, s)
    rect(d, 8, 12, 11, 12, s)


def s_boots(d, p, s, dk, lt):
    for x in (3, 9):
        rect(d, x, 6, x + 3, 12, dk)
        rect(d, x + 1, 7, x + 2, 11, p)
        rect(d, x + 1, 7, x + 2, 7, lt)
        rect(d, x, 12, x + 3, 13, s)
        rect(d, x, 13, x + 3, 13, dk)


def s_bracers(d, p, s, dk, lt):
    for y in (4, 9):
        rect(d, 3, y, 12, y + 4, dk)
        rect(d, 4, y + 1, 11, y + 3, p)
        rect(d, 4, y + 1, 11, y + 1, lt)
        rect(d, 6, y + 2, 9, y + 2, s)


def s_cloak(d, p, s, dk, lt):
    poly(d, [(5, 2), (10, 2), (13, 15), (2, 15)], dk)
    poly(d, [(6, 3), (9, 3), (12, 14), (3, 14)], p)
    rect(d, 7, 2, 8, 3, s)
    rect(d, 6, 6, 9, 6, s)
    rect(d, 5, 14, 10, 14, dk)


def s_flask(d, p, s, dk, lt):
    rect(d, 6, 1, 9, 3, dk)
    rect(d, 7, 2, 8, 2, lt)
    poly(d, [(5, 4), (10, 4), (12, 9), (12, 13), (3, 13), (3, 9)], dk)
    poly(d, [(6, 5), (9, 5), (11, 9), (11, 12), (4, 12), (4, 9)], p)
    rect(d, 6, 5, 9, 5, lt)
    rect(d, 5, 11, 10, 11, s)


def s_horn(d, p, s, dk, lt):
    poly(d, [(3, 10), (6, 4), (11, 2), (14, 4), (13, 7), (8, 8), (5, 13)], dk)
    poly(d, [(4, 10), (7, 5), (11, 3), (13, 5), (12, 6), (8, 7), (5, 12)], p)
    rect(d, 3, 11, 5, 13, s)
    rect(d, 12, 4, 13, 5, lt)


def s_fan(d, p, s, dk, lt):
    poly(d, [(2, 13), (14, 13), (12, 4), (4, 4)], dk)
    poly(d, [(3, 12), (13, 12), (11, 5), (5, 5)], p)
    for x in (6, 8, 10):
        rect(d, x, 5, x, 12, s)
    rect(d, 3, 12, 13, 13, lt)


def s_pouch(d, p, s, dk, lt):
    rect(d, 5, 4, 10, 6, dk)
    poly(d, [(3, 7), (12, 7), (13, 12), (11, 14), (4, 14), (2, 12)], dk)
    poly(d, [(4, 8), (11, 8), (12, 12), (10, 13), (5, 13), (3, 12)], p)
    rect(d, 5, 6, 10, 6, lt)
    rect(d, 7, 10, 8, 11, s)


def s_amulet(d, p, s, dk, lt):
    rect(d, 7, 1, 8, 4, dk)
    disc(d, 8, 10, 5, dk)
    disc(d, 8, 10, 4, p)
    disc(d, 8, 10, 2, s)
    rect(d, 7, 8, 8, 9, lt)


def s_robe(d, p, s, dk, lt):
    poly(d, [(5, 2), (10, 2), (14, 15), (1, 15)], dk)
    poly(d, [(6, 3), (9, 3), (13, 14), (2, 14)], p)
    rect(d, 7, 2, 8, 4, s)
    rect(d, 6, 6, 9, 6, s)
    rect(d, 4, 14, 11, 14, dk)
    rect(d, 6, 8, 9, 12, lt)


def s_core(d, p, s, dk, lt):
    disc(d, 8, 8, 6, dk)
    disc(d, 8, 8, 5, p)
    disc(d, 8, 8, 3, s)
    disc(d, 8, 8, 1, lt)
    for (x, y) in [(8, 1), (8, 15), (1, 8), (15, 8)]:
        rect(d, x, y, x, y, s)


def s_crown(d, p, s, dk, lt):
    rect(d, 3, 8, 12, 12, dk)
    rect(d, 4, 9, 11, 11, p)
    poly(d, [(3, 8), (5, 3), (6, 8)], p)
    poly(d, [(7, 8), (8, 2), (9, 8)], p)
    poly(d, [(10, 8), (11, 3), (12, 8)], p)
    rect(d, 5, 10, 5, 10, lt)
    rect(d, 8, 10, 8, 10, lt)
    rect(d, 11, 10, 11, 10, lt)
    rect(d, 4, 11, 11, 11, s)


def s_potion(d, p, s, dk, lt):
    rect(d, 6, 2, 9, 3, "#8a6a4a")
    rect(d, 6, 4, 9, 5, lt)
    poly(d, [(6, 5), (9, 5), (10, 7), (11, 11), (10, 14), (5, 14), (4, 11), (5, 7)], s)
    poly(d, [(6, 8), (9, 8), (10, 11), (9, 13), (6, 13), (5, 11)], p)
    rect(d, 6, 9, 7, 10, lt)
    rect(d, 5, 14, 10, 14, dk)


def s_ring(d, p, s, dk, lt):
    rect(d, 4, 5, 11, 6, s)
    rect(d, 4, 11, 11, 12, s)
    rect(d, 4, 6, 5, 11, s)
    rect(d, 10, 6, 11, 11, s)
    rect(d, 5, 6, 10, 7, p)
    rect(d, 5, 10, 10, 11, p)
    rect(d, 5, 7, 6, 10, p)
    rect(d, 9, 7, 10, 10, p)
    rect(d, 6, 3, 9, 4, lt)
    rect(d, 6, 2, 9, 2, dk)
    rect(d, 4, 5, 5, 5, lt)


SHAPES = {
    "ingot": s_ingot, "gem": s_gem, "scale": s_scale, "orb": s_orb,
    "dust": s_dust, "bone": s_bone, "feather": s_feather, "shard": s_shard,
    "plank": s_plank, "seal": s_seal, "shield": s_shield, "book": s_book,
    "scroll": s_scroll, "key": s_key, "cloth": s_cloth, "bricks": s_bricks,
    "gear": s_gear, "badge": s_badge, "bag": s_bag, "hammer": s_hammer,
    "trophy": s_trophy, "map": s_map, "lantern": s_lantern, "rope": s_rope,
    "trap": s_trap, "bell": s_bell, "banner": s_banner,
    "scale_tool": s_scale_tool, "hide": s_hide, "sword": s_sword, "dagger": s_dagger,
    "warhammer": s_warhammer, "staff": s_staff, "helmet": s_helmet,
    "chestplate": s_chestplate, "leggings": s_leggings, "boots": s_boots,
    "amulet": s_amulet,
    "robe": s_robe,
    "chest": s_chestplate,
    "bracers": s_bracers,
    "cloak": s_cloak,
    "flask": s_flask,
    "horn": s_horn,
    "fan": s_fan,
    "pouch": s_pouch,
    "core": s_core, "crown": s_crown, "coin": None, "fang": None,
}


def draw_coin(d, p, s, dk, lt):
    disc(d, 8, 8, 6, dk)
    disc(d, 8, 8, 5, p)
    disc(d, 8, 8, 3, s)
    rect(d, 8, 6, 8, 10, dk)
    rect(d, 6, 4, 6, 4, lt)


def draw_fang(d, p, s, dk, lt):
    poly(d, [(5, 1), (11, 1), (9, 9), (7, 14), (6, 8)], dk)
    poly(d, [(6, 2), (10, 2), (8, 9), (7, 12), (7, 7)], p)
    rect(d, 6, 2, 10, 2, lt)


SHAPES["coin"] = draw_coin
SHAPES["potion"] = s_potion
SHAPES["ring"] = s_ring
SHAPES["fang"] = draw_fang


def polish(img):
    """Depth pass: vertical gradient, darker silhouette rim, ink outline, spark."""
    w_, h_ = img.size
    px = img.load()
    out = img.copy()
    o = out.load()
    for y in range(h_):
        k = 1.12 - 0.26 * (y / max(1, h_ - 1))
        for x in range(w_):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            edge = ((x == 0 or px[x - 1, y][3] == 0) or (x == w_ - 1 or px[x + 1, y][3] == 0)
                    or (y == 0 or px[x, y - 1][3] == 0) or (y == h_ - 1 or px[x, y + 1][3] == 0))
            kk = k * (0.74 if edge else 1.0)
            o[x, y] = (min(255, int(r * kk)), min(255, int(g * kk)), min(255, int(b * kk)), a)

    ink = (26, 20, 34, 190)
    for y in range(h_):
        for x in range(w_):
            if px[x, y][3] != 0:
                continue
            near = ((x > 0 and px[x - 1, y][3] != 0) or (x < w_ - 1 and px[x + 1, y][3] != 0)
                    or (y > 0 and px[x, y - 1][3] != 0) or (y < h_ - 1 and px[x, y + 1][3] != 0))
            if near:
                o[x, y] = ink

    # single bright spark on the upper-left of the sprite
    for y in range(1, h_ - 1):
        for x in range(1, w_ - 1):
            if o[x, y][3] and not o[x - 1, y - 1][3] and o[x + 1, y][3]:
                r, g, b, a = o[x, y]
                o[x, y] = (min(255, r + 26), min(255, g + 26), min(255, b + 26), a)
                break
        else:
            continue
        break
    return out


def make_item_icon(shape, palette):
    p, s, dk, lt = (hx(c) for c in PALETTES[palette])
    img = icon()
    d = ScaledDraw(img)
    SHAPES[shape](d, p, s, dk, lt)
    return polish(finish(img))


# --- pack icon --------------------------------------------------------------
FONT = {
    "L": ["100", "100", "100", "100", "100", "100", "111"],
    "N": ["1001", "1101", "1011", "1001", "1001", "1001", "1001"],
    "&": ["0110", "1000", "0100", "0100", "1000", "0110", "0000"],
}


def pack_icon(path):
    img = Image.new("RGBA", (32, 32), (18, 14, 28, 255))
    d = ImageDraw.Draw(img)
    for y in range(32):
        k = y / 31
        d.line([(0, y), (31, y)], fill=(int(18 + 30 * k), int(12 + 16 * k), int(34 + 40 * k), 255))
    # crystal
    d.polygon([(16, 2), (21, 10), (16, 20), (11, 10)], fill=(150, 120, 220, 255))
    d.polygon([(16, 2), (16, 20), (11, 10)], fill=(96, 72, 160, 255))
    d.polygon([(16, 2), (18, 8), (16, 11), (14, 8)], fill=(226, 214, 255, 255))
    # letters, centered at the bottom
    x = 11
    for ch in "LN":
        rows = FONT[ch]
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    d.point((x + rx, 21 + ry), fill=(255, 220, 120, 255))
        x += len(rows[0]) + 1
    img.resize((128, 128), Image.NEAREST).save(path)


# --- json writers -----------------------------------------------------------
def w(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def item_json(iid, name, icon_key, extra=None, category="items"):
    comps = {
        "minecraft:icon": {"texture": icon_key},
        "minecraft:display_name": {"value": name},
        "minecraft:max_stack_size": 64,
    }
    if extra:
        comps.update(extra)
    return {
        "format_version": "1.20.50",
        "minecraft:item": {
            "description": {"identifier": f"{NS}:{iid}", "menu_category": {"category": category}},
            "components": comps,
        },
    }


def full(iid):
    return iid if ":" in iid else f"{NS}:{iid}"


def write_recipes():
    n = 0
    seen = set()
    for rec in RECIPES:
        name, kind, payload, count = rec[0], rec[1], rec[2], rec[3]
        result = rec[4] if len(rec) > 4 else full(name)
        rid = f"{NS}:recipe_{name}"
        if rid in seen:
            raise SystemExit(f"duplicate recipe id {rid}")
        seen.add(rid)
        body = {
            "description": {"identifier": rid},
            "tags": ["crafting_table"],
            "unlock": {"context": "AlwaysUnlocked"},
        }
        if kind == "shapeless":
            body["ingredients"] = [{"item": full(i)} for i in payload]
        else:
            pattern, key = payload
            body["pattern"] = pattern
            body["key"] = {k: {"item": full(v)} for k, v in key.items()}
        body["result"] = {"item": full(result), "count": count}
        w(os.path.join(BP, "recipes", f"{name}.json"),
          {"format_version": "1.20.10", f"minecraft:recipe_{kind}": body})
        n += 1
    return n


def main():
    for sub in ("items", "recipes", "texts"):
        os.makedirs(os.path.join(BP, sub), exist_ok=True)
    for sub in ("textures/items", "textures/entity", "texts"):
        os.makedirs(os.path.join(RP, sub), exist_ok=True)

    texture_data = {}
    ru, en = [], []

    for iid, ru_name, en_name, shape, palette in ITEMS:
        icon_key = f"{NS}_{iid}"
        make_item_icon(shape, palette).save(os.path.join(RP, "textures", "items", f"{iid}.png"))
        texture_data[icon_key] = {"textures": f"textures/items/{iid}"}
        w(os.path.join(BP, "items", f"{iid}.json"),
          item_json(iid, ru_name, icon_key, EXTRA_COMPONENTS.get(iid),
                    "equipment" if iid in EXTRA_COMPONENTS else "items"))
        ru.append(f"item.{NS}:{iid}={ru_name}")
        en.append(f"item.{NS}:{iid}={en_name}")

    for iid, ru_name, en_name, colors in SPAWN_EGGS:
        icon_key = f"{NS}_{iid}"
        img = icon()
        d = ScaledDraw(img)
        base, over = hx(colors[0]), hx(colors[1])
        d.ellipse([3, 1, 12, 14], fill=base)
        d.ellipse([4, 2, 11, 13], fill=over)
        d.ellipse([6, 4, 9, 7], fill=base)
        d.ellipse([5, 9, 8, 12], fill=base)
        polish(finish(img)).save(os.path.join(RP, "textures", "items", f"{iid}.png"))
        texture_data[icon_key] = {"textures": f"textures/items/{iid}"}
        w(os.path.join(BP, "items", f"{iid}.json"), item_json(
            iid, ru_name, icon_key,
            {"minecraft:entity_placer": {"entity": f"{NS}:{iid[:-len('_spawn_egg')]}"}}))
        ru.append(f"item.{NS}:{iid}={ru_name}")
        en.append(f"item.{NS}:{iid}={en_name}")

    w(os.path.join(RP, "textures", "item_texture.json"), {
        "resource_pack_name": "legends_and_nightmares",
        "texture_name": "atlas.items",
        "texture_data": texture_data,
    })

    recipes = write_recipes()

    entities = {
        "trader": ("Странствующий торговец", "Wandering Trader"),
        "guard": ("Стражник", "Guard"),
        "guild_master": ("Мастер гильдии", "Guild Master"),
    }
    for eid, (ru_name, en_name) in entities.items():
        ru.append(f"entity.{NS}:{eid}.name={ru_name}")
        en.append(f"entity.{NS}:{eid}.name={en_name}")

    for pack, lang in ((BP, ru), (RP, ru)):
        os.makedirs(os.path.join(pack, "texts"), exist_ok=True)
        with open(os.path.join(pack, "texts", "ru_RU.lang"), "w", encoding="utf-8") as f:
            f.write("\n".join(lang) + "\n")
        with open(os.path.join(pack, "texts", "en_US.lang"), "w", encoding="utf-8") as f:
            f.write("\n".join(en) + "\n")
        w(os.path.join(pack, "texts", "languages.json"), ["ru_RU", "en_US"])

    pack_icon(os.path.join(BP, "pack_icon.png"))
    pack_icon(os.path.join(RP, "pack_icon.png"))

    print(f"items: {len(ITEMS) + len(SPAWN_EGGS)}  recipes: {recipes}  textures: {len(texture_data)}")


if __name__ == "__main__":
    main()
