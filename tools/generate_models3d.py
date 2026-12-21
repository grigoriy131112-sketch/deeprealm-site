"""LEGENDS & NIGHTMARES - 1.0: 3D item models in hand (attachables).

Builds box models for swords, hammers, staffs and shields plus one 32x32
texture per item, and writes an attachable file for every matching item so the
item renders as a real 3D model in hand instead of a flat sprite.
"""
import os

from PIL import ImageDraw

from generate_npc import Atlas, add_box, hx, shade, w
from spec import NS, ITEMS, PALETTES

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT_DIR, "ln_addon", "RP")

SHAPE_TO_MODEL = {
    "sword": "sword",
    "dagger": "sword",
    "warhammer": "hammer",
    "staff": "staff",
    "shield": "shield",
}

# geometry id -> (model description, list of (bone, size, origin))
MODELS = {
    "sword": {
        "size": (32, 32),
        "bones": [
            ("handle", "root", [0, 0, 0], (2, 5, 1), [-1, 0, -0.5], "#5a4028", "#7a5a38"),
            ("guard", "root", [0, 5, 0], (9, 1, 1), [-4.5, 5, -0.5], "#c8a040", "#e8c060"),
            ("blade", "root", [0, 6, 0], (2, 9, 1), [-1, 6, -0.5], "#d8d8e0", "#f0f0f8"),
            ("tip", "root", [0, 15, 0], (1, 1, 1), [-0.5, 15, -0.5], "#f0f0f8", "#ffffff"),
            ("pommel", "root", [0, -1, 0], (3, 1, 1), [-1.5, -1, -0.5], "#c8a040", "#e8c060"),
        ],
    },
    "hammer": {
        "size": (32, 32),
        "bones": [
            ("shaft", "root", [0, 0, 0], (2, 13, 2), [-1, 0, -1], "#6a4a2a", "#8a6a40"),
            ("head", "root", [0, 13, 0], (6, 4, 5), [-3, 13, -2.5], "#8a8a96", "#b0b0c0"),
            ("wedge", "root", [0, 15, 0], (6, 1, 1), [-3, 15, -3], "#c8a040", "#e8c060"),
            ("grip", "root", [0, 2, 0], (2, 2, 2), [-1, 2, -1], "#3a2a18", "#5a4028"),
        ],
    },
    "staff": {
        "size": (32, 32),
        "bones": [
            ("shaft", "root", [0, 0, 0], (1, 15, 1), [-0.5, 0, -0.5], "#5a4028", "#7a5a38"),
            ("ring", "root", [0, 15, 0], (4, 1, 1), [-2, 15, -0.5], "#c8a040", "#e8c060"),
            ("gem", "root", [0, 16, 0], (2, 3, 2), [-1, 16, -1], "#a060c0", "#e0a0ff"),
            ("crown", "root", [0, 19, 0], (3, 1, 1), [-1.5, 19, -0.5], "#c8a040", "#e8c060"),
        ],
    },
    "shield": {
        "size": (32, 32),
        "bones": [
            ("board", "root", [0, 0, 0], (10, 13, 1), [-5, 0, -0.5], "#7a5a3a", "#9a7a50"),
            ("rim", "root", [0, 0, 0], (11, 14, 1), [-5.5, -0.5, -1], "#8a8a96", "#b0b0c0"),
            ("boss", "root", [0, 6, 0], (4, 4, 2), [-2, 6, -1.5], "#c8a040", "#e8c060"),
        ],
    },
}


ROLE = {}
for _n in ("blade", "tip", "head", "board", "gem", "rim"):
    ROLE[_n] = "blade"
for _n in ("guard", "ring", "wedge", "boss", "crown", "pommel"):
    ROLE[_n] = "gold"
for _n in ("handle", "shaft", "grip"):
    ROLE[_n] = "grip"


def colors_for(name, palette):
    base, mid, dark, light = PALETTES[palette]
    role = ROLE.get(name, "blade")
    if role == "blade":
        return light, "#ffffff"
    if role == "gold":
        return mid, light
    return dark, mid


def geometry_for(model, palette="iron"):
    atlas = Atlas(MODELS[model]["size"][0])
    bones = [{"name": "root", "pivot": [0, 0, 0]}]
    for name, parent, pivot, size, origin, c1, c2 in MODELS[model]["bones"]:
        col_a, col_b = colors_for(name, palette)
        cube = add_box(atlas, size, origin, (col_a, col_b, shade(col_a, 0.7)))
        bones.append({"name": name, "parent": "root", "pivot": pivot, "cubes": [cube]})
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.ln_item_{model}",
                "texture_width": MODELS[model]["size"][0],
                "texture_height": MODELS[model]["size"][1],
                "visible_bounds_width": 2,
                "visible_bounds_height": 2,
                "visible_bounds_offset": [0, 1, 0],
            },
            "bones": bones,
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
                "render_controllers": ["controller.render.item_default"],
            },
        },
    })


def main():
    os.makedirs(f"{RP}/attachables", exist_ok=True)
    os.makedirs(f"{RP}/models/entity", exist_ok=True)

    written = 0
    for model in MODELS:
        geo, _ = geometry_for(model)
        w(f"{RP}/models/entity/ln_item_{model}.geo.json", geo)

    for iid, ru, en, shape, palette in ITEMS:
        model = SHAPE_TO_MODEL.get(shape)
        if not model:
            continue
        target = f"{RP}/textures/entity/ln_item_{model}_{palette}.png"
        if not os.path.exists(target):
            _, img = geometry_for(model, palette)
            img.save(target)
        attachable(iid, model, palette)
        written += 1

    print(f"3d items: {written} attachables, {len(MODELS)} models")


if __name__ == "__main__":
    main()
