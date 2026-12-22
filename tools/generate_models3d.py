"""LEGENDS & NIGHTMARES - 1.8: 3D models for weapons, staffs and armor.

Every weapon family gets its own multi-cube model (blade segments, guards,
wrappings, pommels, staff heads with crystals, bow limbs, crossbow stock) so
items no longer share one flat silhouette. Armor uses vanilla armor geometry
with hand-painted 64x32 layers.
"""
import os

from PIL import Image, ImageDraw

from generate_npc import Atlas, add_box, hx, shade, w
from spec import EXTRA_COMPONENTS, NS, ITEMS, PALETTES

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT_DIR, "ln_addon", "RP")

WOOD = ("#6a4a2a", "#8a6a40", "#3f2b17")
DARKWOOD = ("#4a3320", "#66482c", "#2b1c10")
LEATHER = ("#4a3524", "#5e4530", "#2c1f14")
CLOTH = ("#5a4a6a", "#6f5c82", "#3a2f45")

# (name, role, size, origin[, rotation])
MODELS = {
    "shortsword": [
        ("grip", "leather", (1.6, 4, 0.9), (-0.8, 1.4, -0.45)),
        ("pommel", "gold", (2, 1, 1), (-1, 0.4, -0.5)),
        ("guard", "gold", (6, 0.8, 1.1), (-3, 5.4, -0.55)),
        ("blade", "metal", (2.2, 6, 0.8), (-1.1, 6.2, -0.4)),
        ("tip", "metal_light", (1.4, 1.6, 0.7), (-0.7, 12.2, -0.35)),
    ],
    "longsword": [
        ("grip", "leather", (1.8, 5, 1), (-0.9, 1.6, -0.5)),
        ("wrap1", "leather_dark", (2, 0.4, 1.1), (-1, 2.4, -0.55)),
        ("wrap2", "leather_dark", (2, 0.4, 1.1), (-1, 4.2, -0.55)),
        ("pommel", "gold", (2.4, 1.2, 1.2), (-1.2, 0.4, -0.6)),
        ("guard", "gold", (8.4, 1, 1.2), (-4.2, 6.6, -0.6)),
        ("guard_tip_l", "gold", (1, 1.6, 1), (-4.6, 6.4, -0.5)),
        ("guard_tip_r", "gold", (1, 1.6, 1), (3.6, 6.4, -0.5)),
        ("ricasso", "metal", (2.4, 3, 0.9), (-1.2, 7.6, -0.45)),
        ("blade", "metal", (3, 7, 0.9), (-1.5, 10.6, -0.45)),
        ("blade_up", "metal", (2.4, 3, 0.8), (-1.2, 17.6, -0.4)),
        ("tip", "metal_light", (1.4, 1.6, 0.7), (-0.7, 20.6, -0.35)),
        ("fuller", "metal_light", (1, 11.5, 1.02), (-0.5, 7.6, -0.51)),
    ],
    "greatsword": [
        ("grip", "leather", (2.2, 7, 1.2), (-1.1, 1.6, -0.6)),
        ("pommel", "gold", (3, 1.4, 1.4), (-1.5, 0.3, -0.7)),
        ("guard", "gold", (10, 1.2, 1.4), (-5, 8.6, -0.7)),
        ("guard_tip_l", "gold", (1.2, 2.2, 1.2), (-5.2, 8.3, -0.6)),
        ("guard_tip_r", "gold", (1.2, 2.2, 1.2), (4, 8.3, -0.6)),
        ("blade", "metal", (4, 9, 1), (-2, 9.8, -0.5)),
        ("blade_mid", "metal", (3.4, 4, 0.9), (-1.7, 18.8, -0.45)),
        ("blade_up", "metal", (2.6, 4, 0.8), (-1.3, 22.8, -0.4)),
        ("tip", "metal_light", (1.4, 2, 0.7), (-0.7, 26.8, -0.35)),
        ("fuller", "metal_dark", (1.2, 17, 1.04), (-0.6, 9.8, -0.52)),
    ],
    "dagger": [
        ("grip", "leather", (1.2, 2.6, 0.8), (-0.6, 0.8, -0.4)),
        ("pommel", "gold", (1.4, 0.7, 0.8), (-0.7, 0.2, -0.4)),
        ("guard", "gold", (3.4, 0.5, 0.8), (-1.7, 3.4, -0.4)),
        ("blade", "metal", (1.4, 4, 0.6), (-0.7, 3.9, -0.3)),
        ("tip", "metal_light", (0.9, 1.2, 0.5), (-0.45, 7.9, -0.25)),
    ],
    "rapier": [
        ("grip", "leather", (1.2, 4, 0.9), (-0.6, 1.6, -0.45)),
        ("pommel", "gold", (1.6, 1, 1), (-0.8, 0.4, -0.5)),
        ("bell", "gold", (3, 1.4, 3), (-1.5, 5.4, -1.5)),
        ("knuckle", "gold", (0.6, 3.4, 0.6), (0.6, 5.6, -0.3)),
        ("blade", "metal", (1, 9, 0.5), (-0.5, 6.8, -0.25)),
        ("tip", "metal_light", (0.6, 2, 0.4), (-0.3, 15.8, -0.2)),
    ],
    "scimitar": [
        ("grip", "leather", (1.4, 4, 1), (-0.7, 1.4, -0.5)),
        ("pommel", "gold", (1.6, 1, 1), (-0.8, 0.4, -0.5)),
        ("guard", "gold", (4, 0.8, 1), (-2, 5.4, -0.5)),
        ("blade1", "metal", (2, 5, 0.7), (-1, 6.2, -0.35)),
        ("blade2", "metal", (2, 4, 0.65), (-0.4, 11, -0.32), [0, 0, 8]),
        ("blade3", "metal", (1.8, 3.4, 0.6), (0.8, 14.4, -0.3), [0, 0, 20]),
        ("tip", "metal_light", (1, 1.6, 0.5), (2.6, 16.6, -0.25), [0, 0, 34]),
    ],
    "katana": [
        ("grip", "leather_dark", (1.4, 5, 1), (-0.7, 1.2, -0.5)),
        ("wrap1", "cloth", (1.6, 0.4, 1.1), (-0.8, 2.2, -0.55)),
        ("wrap2", "cloth", (1.6, 0.4, 1.1), (-0.8, 3.6, -0.55)),
        ("wrap3", "cloth", (1.6, 0.4, 1.1), (-0.8, 5, -0.55)),
        ("pommel", "gold", (1.5, 0.7, 1.1), (-0.75, 0.5, -0.55)),
        ("tsuba", "gold", (3.4, 0.4, 3.4), (-1.7, 6.2, -1.7)),
        ("blade", "metal", (1.6, 10, 0.5), (-0.8, 6.6, -0.25)),
        ("blade2", "metal", (1.5, 4, 0.45), (-0.6, 16.6, -0.22), [0, 0, 3]),
        ("tip", "metal_light", (1, 1.6, 0.4), (-0.2, 20.4, -0.2), [0, 0, 8]),
    ],
    "axe": [
        ("shaft", "wood", (1.6, 13, 1.6), (-0.8, 1, -0.8)),
        ("grip", "leather", (1.8, 3, 1.8), (-0.9, 1, -0.9)),
        ("head", "metal", (3.6, 4.4, 0.8), (-1.8, 12.6, -0.4)),
        ("head_edge", "metal_light", (1, 4.6, 0.7), (-2.6, 12.5, -0.35)),
        ("spike", "metal", (1.2, 2.4, 1.2), (-0.6, 15.4, -0.6)),
        ("band", "gold", (2, 0.6, 2), (-1, 11.8, -1)),
    ],
    "greataxe": [
        ("shaft", "wood", (2, 15, 2), (-1, 1, -1)),
        ("grip", "leather", (2.2, 4, 2.2), (-1.1, 1, -1.1)),
        ("head_l", "metal", (4.4, 5.4, 1), (-5.2, 13.6, -0.5)),
        ("head_r", "metal", (4.4, 5.4, 1), (0.8, 13.6, -0.5)),
        ("edge_l", "metal_light", (1, 5.6, 0.9), (-6.2, 13.5, -0.45)),
        ("edge_r", "metal_light", (1, 5.6, 0.9), (5.2, 13.5, -0.45)),
        ("spike", "metal", (1.4, 3, 1.4), (-0.7, 18.4, -0.7)),
        ("band", "gold", (2.6, 0.8, 2.6), (-1.3, 12.6, -1.3)),
    ],
    "mace": [
        ("shaft", "wood", (1.4, 10, 1.4), (-0.7, 1, -0.7)),
        ("grip", "leather", (1.6, 3, 1.6), (-0.8, 1, -0.8)),
        ("head", "metal", (3.2, 3.6, 3.2), (-1.6, 11, -1.6)),
        ("spike_l", "metal_light", (1.6, 1.2, 1.2), (-2.8, 12, -0.6)),
        ("spike_r", "metal_light", (1.6, 1.2, 1.2), (1.2, 12, -0.6)),
        ("spike_f", "metal_light", (1.2, 1.2, 1.6), (-0.6, 12, -2.8)),
        ("spike_b", "metal_light", (1.2, 1.2, 1.6), (-0.6, 12, 1.2)),
        ("spike_top", "metal_light", (1.2, 2, 1.2), (-0.6, 14.6, -0.6)),
    ],
    "warhammer": [
        ("shaft", "wood", (1.6, 12, 1.6), (-0.8, 1, -0.8)),
        ("grip", "leather", (1.8, 3.4, 1.8), (-0.9, 1, -0.9)),
        ("head", "metal", (5.4, 3.2, 3.6), (-2.7, 12.2, -1.8)),
        ("face", "metal_light", (1.2, 3.6, 4), (-3.6, 12, -2)),
        ("back", "metal_dark", (1, 2.4, 3), (2.7, 12.6, -1.5)),
        ("band", "gold", (1.8, 0.6, 1.8), (-2, 11.4, -0.9)),
    ],
    "maul": [
        ("shaft", "darkwood", (2.2, 14, 2.2), (-1.1, 1, -1.1)),
        ("grip", "leather", (2.4, 5, 2.4), (-1.2, 1, -1.2)),
        ("head", "metal", (7, 5, 5), (-3.5, 15, -2.5)),
        ("face_l", "metal_light", (1, 5.2, 5.2), (-4.4, 14.9, -2.6)),
        ("face_r", "metal_light", (1, 5.2, 5.2), (3.4, 14.9, -2.6)),
        ("band", "gold", (7.4, 0.8, 5.4), (-3.7, 14.2, -2.7)),
    ],
    "club": [
        ("shaft", "wood", (2.4, 9, 2.4), (-1.2, 1, -1.2)),
        ("shaft_up", "wood", (3.2, 5, 3.2), (-1.6, 10, -1.6)),
        ("knob", "darkwood", (3.8, 3, 3.8), (-1.9, 15, -1.9)),
        ("stud1", "metal_dark", (0.8, 0.8, 4.2), (-0.4, 12, -2.1)),
        ("stud2", "metal_dark", (4.2, 0.8, 0.8), (-2.1, 13.6, -0.4)),
    ],
    "flail": [
        ("grip", "leather", (1.5, 6, 1.5), (-0.75, 1, -0.75)),
        ("chain1", "metal_dark", (0.6, 0.6, 0.6), (-0.3, 7.2, -0.3)),
        ("chain2", "metal_dark", (0.6, 0.6, 0.6), (-0.3, 8.2, -0.3)),
        ("chain3", "metal_dark", (0.6, 0.6, 0.6), (-0.3, 9.2, -0.3)),
        ("ball", "metal", (3, 3, 3), (-1.5, 9.8, -1.5)),
        ("spike1", "metal_light", (1.2, 1.2, 1.2), (-2.8, 10.8, -0.6)),
        ("spike2", "metal_light", (1.2, 1.2, 1.2), (1.6, 10.8, -0.6)),
        ("spike3", "metal_light", (1.2, 2, 1.2), (-0.6, 12.8, -0.6)),
    ],
    "spear": [
        ("shaft", "wood", (1.2, 18, 1.2), (-0.6, 1, -0.6)),
        ("binding", "leather", (1.6, 2, 1.6), (-0.8, 16.4, -0.8)),
        ("head", "metal", (1.4, 4, 0.7), (-0.7, 19, -0.35)),
        ("tip", "metal_light", (0.9, 1.6, 0.5), (-0.45, 23, -0.25)),
        ("counter", "metal_dark", (1, 1, 1), (-0.5, 0.2, -0.5)),
    ],
    "halberd": [
        ("shaft", "wood", (1.4, 19, 1.4), (-0.7, 1, -0.7)),
        ("binding", "leather", (1.8, 2.2, 1.8), (-0.9, 5, -0.9)),
        ("blade", "metal", (3.6, 4.2, 0.6), (-3.4, 15.4, -0.3)),
        ("edge", "metal_light", (1, 4.4, 0.5), (-4.2, 15.3, -0.25)),
        ("spike", "metal", (1.2, 4, 1.2), (-0.6, 19, -0.6)),
        ("hook", "metal_dark", (2.4, 1, 0.8), (0.7, 16.4, -0.4)),
    ],
    "glaive": [
        ("shaft", "wood", (1.4, 18, 1.4), (-0.7, 1, -0.7)),
        ("collar", "gold", (1.8, 1.2, 1.8), (-0.9, 17.8, -0.9)),
        ("blade1", "metal", (1.6, 4, 0.6), (-1.4, 18.8, -0.3)),
        ("blade2", "metal", (1.5, 4, 0.55), (-0.9, 22.4, -0.28), [0, 0, 10]),
        ("blade3", "metal", (1.4, 3, 0.5), (0.2, 25.8, -0.25), [0, 0, 22]),
        ("tip", "metal_light", (0.9, 1.6, 0.45), (1.7, 28, -0.22), [0, 0, 34]),
    ],
    "trident": [
        ("shaft", "wood", (1.4, 17, 1.4), (-0.7, 1, -0.7)),
        ("crossbar", "metal", (5.6, 1, 1.2), (-2.8, 17.6, -0.6)),
        ("prong_c", "metal", (1.2, 4.4, 1.2), (-0.6, 18.6, -0.6)),
        ("prong_l", "metal", (1, 3.6, 1), (-2.6, 18.2, -0.5)),
        ("prong_r", "metal", (1, 3.6, 1), (1.6, 18.2, -0.5)),
        ("tip_c", "metal_light", (0.8, 1.4, 0.8), (-0.4, 22.8, -0.4)),
        ("tip_l", "metal_light", (0.7, 1.2, 0.7), (-2.45, 21.6, -0.35)),
        ("tip_r", "metal_light", (0.7, 1.2, 0.7), (1.75, 21.6, -0.35)),
    ],
    "quarterstaff": [
        ("shaft", "wood", (1.8, 22, 1.8), (-0.9, 1, -0.9)),
        ("wrap", "leather", (2, 3, 2), (-1, 8, -1)),
        ("cap_top", "metal", (2, 1.2, 2), (-1, 22.6, -1)),
        ("cap_bottom", "metal", (2, 1.2, 2), (-1, 0.2, -1)),
    ],
    "staff": [
        ("shaft", "darkwood", (1.5, 20, 1.5), (-0.75, 1, -0.75)),
        ("wrap", "leather", (1.8, 4, 1.8), (-0.9, 4, -0.9)),
        ("collar", "gold", (2.2, 1.2, 2.2), (-1.1, 20.4, -1.1)),
        ("claw_l", "gold", (0.9, 3.4, 0.9), (-2.2, 21, -0.45), [0, 0, -18]),
        ("claw_r", "gold", (0.9, 3.4, 0.9), (1.3, 21, -0.45), [0, 0, 18]),
        ("gem", "gem", (2.2, 3.2, 2.2), (-1.1, 21.4, -1.1)),
        ("tip", "gold", (1.2, 1, 1.2), (-0.6, 24.8, -0.6)),
    ],
    "wand": [
        ("handle", "darkwood", (1.4, 7, 1.4), (-0.7, 1, -0.7)),
        ("collar", "gold", (1.7, 0.8, 1.7), (-0.85, 7.6, -0.85)),
        ("gem", "gem", (1.8, 2.4, 1.8), (-0.9, 8.4, -0.9)),
        ("cap", "gold", (1, 0.6, 1), (-0.5, 10.8, -0.5)),
    ],
    "rod": [
        ("shaft", "metal", (1.2, 11, 1.2), (-0.6, 1, -0.6)),
        ("ring1", "gold", (1.6, 0.6, 1.6), (-0.8, 3, -0.8)),
        ("ring2", "gold", (1.6, 0.6, 1.6), (-0.8, 7, -0.8)),
        ("gem", "gem_dark", (1.6, 2, 1.6), (-0.8, 11.6, -0.8)),
    ],
    "bow": [
        ("grip", "leather", (1.6, 5, 1.6), (-0.8, 5, -0.8)),
        ("limb_up1", "wood", (1.2, 5, 1.2), (-0.6, 10, -0.6), [0, 0, -6]),
        ("limb_up2", "wood", (1.1, 4, 1.1), (-1.4, 14.4, -0.55), [0, 0, -18]),
        ("limb_dn1", "wood", (1.2, 5, 1.2), (-0.6, 1, -0.6), [0, 0, 6]),
        ("limb_dn2", "wood", (1.1, 4, 1.1), (-1.4, -3.4, -0.55), [0, 0, 18]),
        ("string", "string", (0.2, 20, 0.2), (-1.9, 0, -0.1)),
    ],
    "crossbow": [
        ("stock", "wood", (2, 13, 2), (-1, 2, -1)),
        ("limb_l", "wood", (4, 1.2, 1.2), (-5, 12, -0.6), [0, 0, 8]),
        ("limb_r", "wood", (4, 1.2, 1.2), (1, 12, -0.6), [0, 0, -8]),
        ("string", "string", (0.2, 0.2, 9), (-0.1, 13.2, -4.5)),
        ("trigger", "metal_dark", (0.8, 2, 0.8), (-0.4, 1.4, -1.2)),
        ("rail", "metal", (0.8, 1, 8), (-0.4, 12.4, -4)),
    ],
    "blowgun": [
        ("tube", "wood", (1, 16, 1), (-0.5, 2, -0.5)),
        ("mouth", "bone", (1.4, 1.4, 1.4), (-0.7, 0.6, -0.7)),
        ("sight", "metal_dark", (0.6, 0.6, 1.6), (-0.3, 12, -0.8)),
    ],
    "sling": [
        ("cord", "leather", (0.6, 8, 0.6), (-0.3, 2, -0.3)),
        ("pouch", "leather_dark", (2.6, 2, 2.6), (-1.3, 0.2, -1.3)),
        ("stone", "stone", (1.6, 1.6, 1.6), (-0.8, 0.5, -0.8)),
    ],
    "whip": [
        ("handle", "leather", (1.4, 5, 1.4), (-0.7, 2, -0.7)),
        ("lash1", "leather_dark", (0.6, 4, 0.6), (-0.3, 7, -0.3), [10, 0, 0]),
        ("lash2", "leather_dark", (0.5, 4, 0.5), (-0.6, 10.6, 0.4), [20, 0, 0]),
        ("lash3", "leather_dark", (0.4, 3.4, 0.4), (-1.2, 13.8, 1.4), [30, 0, 0]),
    ],
    "shield": [
        ("board", "wood", (10, 13, 1), (-5, 2, -0.5)),
        ("bevel_up", "wood_dark", (10, 1.4, 0.8), (-5, 14.6, -0.4)),
        ("bevel_dn", "wood_dark", (10, 1.4, 0.8), (-5, 0.6, -0.4)),
        ("rim_l", "metal", (1, 15, 1.4), (-6, 0.4, -0.7)),
        ("rim_r", "metal", (1, 15, 1.4), (5, 0.4, -0.7)),
        ("boss", "gold", (4, 4, 2), (-2, 6.6, -1.2)),
        ("strap", "leather", (8, 1.4, 0.6), (-4, 8, -0.6)),
    ],
    "buckler": [
        ("board", "metal", (8, 8, 1), (-4, 3, -0.5)),
        ("edge", "gold", (9, 1, 1.2), (-4.5, 10, -0.6)),
        ("boss", "gold", (3, 3, 2), (-1.5, 5.5, -1.2)),
        ("grip", "leather", (1.6, 4, 0.8), (-0.8, 4, 0.2)),
    ],
    "kite_shield": [
        ("top", "wood", (9, 6, 1), (-4.5, 9, -0.5)),
        ("mid", "wood", (7, 5, 1), (-3.5, 4, -0.5)),
        ("point", "wood", (4, 3, 1), (-2, 1, -0.5)),
        ("rim", "metal", (9.4, 1, 1.2), (-4.7, 14, -0.6)),
        ("boss", "gold", (3.4, 3.4, 2), (-1.7, 7.4, -1.2)),
    ],
}

ROLES = {
    "wood": WOOD, "wood_dark": DARKWOOD, "darkwood": DARKWOOD,
    "leather": LEATHER, "leather_dark": LEATHER, "cloth": CLOTH,
    "bone": ("#d8d0b8", "#efe8d4", "#a89f88"),
    "stone": ("#8a8a92", "#a5a5ad", "#5f5f66"),
    "string": ("#d8d0c0", "#f0ead8", "#a09888"),
}


def part_colors(role, palette):
    base, mid, dark, light = PALETTES[palette]
    if role == "metal":
        return base, light, dark
    if role == "metal_light":
        return light, "#ffffff", base
    if role == "metal_dark":
        return dark, base, shade(dark, 0.7)
    if role == "gold":
        return mid, light, dark
    if role == "gem":
        return light, "#ffffff", mid
    if role == "gem_dark":
        return mid, light, dark
    custom = ROLES.get(role)
    if isinstance(custom, tuple):
        return custom
    return base, light, dark


def model_for(item_id, shape):
    iid = item_id
    if shape == "sword":
        for key, model in (("greatsword", "greatsword"), ("shortsword", "shortsword"),
                           ("rapier", "rapier"), ("scimitar", "scimitar"),
                           ("katana", "katana")):
            if key in iid:
                return model
        return "longsword"
    if shape == "dagger":
        return "dagger"
    if shape == "warhammer":
        for key, model in (("greataxe", "greataxe"), ("greatclub", "club"),
                           ("maul", "maul"), ("mace", "mace"), ("club", "club"),
                           ("flail", "flail"), ("morningstar", "mace"),
                           ("axe", "axe")):
            if key in iid:
                return model
        return "warhammer"
    if shape == "staff":
        for key, model in (("quarterstaff", "quarterstaff"), ("wand", "wand"),
                           ("rod", "rod"), ("trident", "trident"),
                           ("halberd", "halberd"), ("glaive", "glaive"),
                           ("spear", "spear"), ("pike", "spear"), ("lance", "spear"),
                           ("javelin", "spear"), ("longbow", "bow"), ("shortbow", "bow"),
                           ("crossbow", "crossbow"), ("blowgun", "blowgun"),
                           ("sling", "sling"), ("whip", "whip")):
            if key in iid:
                return model
        return "staff"
    if shape == "shield":
        if "buckler" in iid:
            return "buckler"
        return "shield"
    if shape == "hammer":
        return "warhammer"
    return None


def geometry_for(model, palette):
    atlas = Atlas(256)
    cubes = []
    for part in MODELS[model]:
        name, role, size, origin = part[:4]
        rot = part[4] if len(part) > 4 else None
        base, light, dark = part_colors(role, palette)
        cube = add_box(atlas, size, origin, (base, light, dark))
        if rot:
            cube["rotation"] = rot
            cube["pivot"] = [origin[0] + size[0] / 2, origin[1] + size[1] / 2,
                             origin[2] + size[2] / 2]
        cubes.append(cube)
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.ln_item_{model}",
                "texture_width": 256,
                "texture_height": 256,
                "visible_bounds_width": 2,
                "visible_bounds_height": 2,
                "visible_bounds_offset": [0, 1, 0],
            },
            "bones": [{"name": "root", "pivot": [0, 0, 0], "cubes": cubes}],
        }],
    }, atlas.img


def attachable(item_id, model, palette):
    w(f"{RP}/attachables/{item_id}.json", {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": f"{NS}:{item_id}",
                "materials": {"default": "entity_alphatest", "enchanted": "entity_alphatest"},
                "textures": {
                    "default": f"textures/entity/ln_item_{model}_{palette}",
                    "enchanted": "textures/misc/enchanted_item_glint",
                },
                "geometry": {"default": f"geometry.ln_item_{model}"},
                "animations": {"wield": "animation.ln_item.wield"},
                "scripts": {"animate": ["wield"]},
                "render_controllers": ["controller.render.item_default"],
            },
        },
    })


# --- armor ------------------------------------------------------------------
ARMOR_LAYER = {
    "head": ("helmet_layer_visible", "geometry.humanoid.armor.helmet"),
    "chest": ("chest_layer_visible", "geometry.humanoid.armor.chestplate"),
    "legs": ("leg_layer_visible", "geometry.humanoid.armor.leggings"),
    "boots": ("boot_layer_visible", "geometry.humanoid.armor.boots"),
}


ARMOR_SLOTS = {
    "slot.armor.head": "head",
    "slot.armor.chest": "chest",
    "slot.armor.legs": "legs",
    "slot.armor.feet": "boots",
}


def armor_layer_for(iid):
    comps = EXTRA_COMPONENTS.get(iid)
    if not comps:
        return None
    wearable = comps.get("minecraft:wearable")
    if not wearable:
        return None
    return ARMOR_SLOTS.get(wearable.get("slot"))


def _faces(u, v, size):
    wd, hg, dp = size
    return {
        "top": (u + dp, v, wd, dp),
        "bottom": (u + dp + wd, v, wd, dp),
        "right": (u, v + dp, dp, hg),
        "front": (u + dp, v + dp, wd, hg),
        "left": (u + dp + wd, v + dp, dp, hg),
        "back": (u + dp + wd + dp, v + dp, wd, hg),
    }


def _paint_cube(d, u, v, size, base, light, dark, trim, style):
    def R(box, col):
        x0, y0, x1, y1 = box
        d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=hx(col))

    wd, hg, dp = size
    faces = _faces(u, v, size)
    tones = {
        "top": light, "bottom": shade(dark, 0.75), "front": base,
        "back": shade(base, 0.86), "left": shade(base, 0.92),
        "right": shade(base, 0.96),
    }
    for name, (fx, fy, fw, fh) in faces.items():
        R([fx, fy, fx + fw - 1, fy + fh - 1], tones[name])

    fx, fy, fw, fh = faces["front"]
    R([fx, fy, fx + fw - 1, fy], light)
    R([fx, fy + fh - 1, fx + fw - 1, fy + fh - 1], dark)
    if style == "helmet":
        R([fx, fy + 3, fx + fw - 1, fy + 4], dark)
        R([fx + 2, fy + 2, fx + fw - 3, fy + 3], shade(dark, 0.7))
        for x in range(fx + 1, fx + fw - 1, 3):
            R([x, fy + fh - 3, x, fy + fh - 2], shade(base, 0.66))
        R([fx + fw // 2 - 1, fy, fx + fw // 2, fy + fh - 1], trim)
    elif style == "chest":
        R([fx + fw // 2 - 1, fy + 2, fx + fw // 2, fy + fh - 3], trim)
        R([fx, fy + fh - 4, fx + fw - 1, fy + fh - 3], shade(dark, 0.85))
        for y in (fy + 3, fy + 7, fy + 11):
            R([fx + 1, y, fx + 2, y], shade(base, 0.62))
            R([fx + fw - 3, y, fx + fw - 2, y], shade(base, 0.62))
        R([fx + 2, fy + 1, fx + fw - 3, fy + 2], shade(base, 1.14))
    elif style == "legs":
        R([fx, fy + 2, fx + fw - 1, fy + 3], trim)
        R([fx, fy + hg // 2, fx + fw - 1, fy + hg // 2], shade(dark, 0.8))
        R([fx + fw // 2 - 1, fy + 3, fx + fw // 2, fy + fh - 3], shade(base, 1.1))
    else:
        R([fx, fy, fx + fw - 1, fy + 1], trim)
        R([fx, fy + fh - 2, fx + fw - 1, fy + fh - 1], shade(dark, 0.55))
        R([fx + 1, fy + 2, fx + 2, fy + fh - 4], shade(base, 0.7))

    for name in ("left", "right", "back"):
        sx, sy, sw, sh = faces[name]
        R([sx, sy, sx + sw - 1, sy], shade(tones[name], 1.1))
        R([sx, sy + sh - 1, sx + sw - 1, sy + sh - 1], shade(tones[name], 0.8))


def armor_sheet(layer, palette):
    """64x32 sheet painted face by face in the vanilla armor layout."""
    base, mid, dark, light = PALETTES[palette]
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    trim = mid
    if layer == "head":
        _paint_cube(d, 0, 0, (8, 8, 8), base, light, dark, trim, "helmet")
    elif layer == "chest":
        _paint_cube(d, 16, 16, (8, 12, 4), base, light, dark, trim, "chest")
        _paint_cube(d, 40, 16, (4, 12, 4), shade(base, 0.94), light, dark, trim, "chest")
    elif layer == "legs":
        _paint_cube(d, 0, 16, (4, 12, 4), base, light, dark, trim, "legs")
        _paint_cube(d, 16, 16, (4, 12, 4), base, light, dark, trim, "legs")
    else:
        _paint_cube(d, 0, 16, (4, 6, 4), base, light, dark, trim, "boots")
    return img


def armor_attachable(item_id, layer, palette):
    var, geometry = ARMOR_LAYER[layer]
    sheet = "ln_armor_%s_%s" % (layer, palette)
    w(f"{RP}/attachables/{item_id}.json", {
        "format_version": "1.8.0",
        "minecraft:attachable": {
            "description": {
                "identifier": f"{NS}:{item_id}",
                "materials": {"default": "armor", "enchanted": "armor_enchanted"},
                "textures": {
                    "default": f"textures/models/armor/{sheet}",
                    "enchanted": "textures/misc/enchanted_armor_glint",
                },
                "geometry": {"default": geometry},
                "scripts": {"parent_setup": f"variable.{var} = 0.0;"},
                "render_controllers": ["controller.render.armor"],
            },
        },
    })


def build_armor():
    os.makedirs(f"{RP}/textures/models/armor", exist_ok=True)
    written = 0
    for iid, ru, en, shape, palette in ITEMS:
        layer = armor_layer_for(iid)
        if not layer:
            continue
        target = f"{RP}/textures/models/armor/ln_armor_{layer}_{palette}.png"
        if not os.path.exists(target):
            armor_sheet(layer, palette).save(target)
        armor_attachable(iid, layer, palette)
        written += 1
    return written


def main():
    os.makedirs(f"{RP}/attachables", exist_ok=True)
    os.makedirs(f"{RP}/models/entity", exist_ok=True)
    os.makedirs(f"{RP}/animations", exist_ok=True)

    used = {}
    for iid, ru, en, shape, palette in ITEMS:
        model = model_for(iid, shape)
        if not model:
            continue
        used.setdefault(model, set()).add(palette)
    for model in used:
        w(f"{RP}/models/entity/ln_item_{model}.geo.json", geometry_for(model, "iron")[0])
    for model, palettes in used.items():
        for palette in palettes:
            target = f"{RP}/textures/entity/ln_item_{model}_{palette}.png"
            if not os.path.exists(target):
                geometry_for(model, palette)[1].save(target)

    written = 0
    for iid, ru, en, shape, palette in ITEMS:
        model = model_for(iid, shape)
        if not model:
            continue
        attachable(iid, model, palette)
        written += 1

    w(f"{RP}/animations/ln_item.animation.json", {
        "format_version": "1.8.0",
        "animations": {
            "animation.ln_item.wield": {
                "loop": True,
                "animation_length": 3.0,
                "bones": {
                    "root": {"rotation": [
                        "math.sin(query.anim_time * 120) * 1.5", 0,
                        "math.sin(query.anim_time * 90) * 2"]},
                },
            },
        },
    })
    armor_written = build_armor()
    print("3d items: %d attachables, %d models, %d armor" % (written, len(used), armor_written))


if __name__ == "__main__":
    main()
