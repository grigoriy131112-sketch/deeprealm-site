"""LEGENDS & NIGHTMARES - 1.0: 3D item models in hand (attachables).

Builds box models for swords, hammers, staffs and shields plus one 32x32
texture per item, and writes an attachable file for every matching item so the
item renders as a real 3D model in hand instead of a flat sprite.
"""
import os

from PIL import Image, ImageDraw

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
                "animations": {"wield": "animation.ln_item.wield"},
                "scripts": {"animate": ["wield"]},
                "render_controllers": ["controller.render.item_default"],
            },
        },
    })


def build_armor():
    os.makedirs(f"{RP}/attachables", exist_ok=True)
    os.makedirs(f"{RP}/textures/models/armor", exist_ok=True)
    written = 0
    for iid, ru, en, shape, palette in ITEMS:
        layer = armor_layer_for(iid)
        if not layer:
            continue
        target = f"{RP}/textures/models/armor/ln_{layer}_{palette}.png"
        if not os.path.exists(target):
            armor_texture(layer, palette).save(target)
        armor_attachable(iid, layer, palette)
        written += 1
    return written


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
    print(f"3d items: {written} attachables, {len(MODELS)} models, {armor_written} armor")




# --- Alpha 1.2: броня на теле (armor attachables) ---------------------------
ARMOR_LAYER = {
    "head": ("helmet_layer_visible", "geometry.humanoid.armor.helmet"),
    "chest": ("chest_layer_visible", "geometry.humanoid.armor.chestplate"),
    "legs": ("leg_layer_visible", "geometry.humanoid.armor.leggings"),
    "boots": ("boot_layer_visible", "geometry.humanoid.armor.boots"),
}

UNUSED_ARMOR_BONES = {
    "head": [("head", [0, 24, 0], (-4, 24, -4), (8, 8, 8))],
    "chest": [("body", [0, 24, 0], (-4, 12, -2), (8, 12, 4)),
              ("rightArm", [-5, 22, 0], (-8, 12, -2), (4, 12, 4)),
              ("leftArm", [5, 22, 0], (4, 12, -2), (4, 12, 4))],
    "legs": [("rightLeg", [-2, 12, 0], (-4, 0, -2), (4, 12, 4)),
             ("leftLeg", [2, 12, 0], (0, 0, -2), (4, 12, 4))],
    "boots": [("rightLeg", [-2, 12, 0], (-4, 0, -2), (4, 6, 4)),
              ("leftLeg", [2, 12, 0], (0, 0, -2), (4, 6, 4))],
}

ARMOR_UV = {
    "head": [0, 0],
    "chest": [16, 16],
    "legs": [0, 16],
    "boots": [0, 16],
}


def armor_geometry(layer):
    bones = [{"name": "root", "pivot": [0, 0, 0]}]
    for name, pivot, origin, size in ARMOR_BONES[layer]:
        bones.append({
            "name": name, "parent": "root", "pivot": pivot,
            "cubes": [{"origin": list(origin), "size": list(size), "uv": ARMOR_UV[layer]}],
        })
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.ln_armor_{layer}",
                "texture_width": 64,
                "texture_height": 32,
                "visible_bounds_width": 3,
                "visible_bounds_height": 3,
                "visible_bounds_offset": [0, 1.5, 0],
            },
            "bones": bones,
        }],
    }


def armor_texture(layer, palette):
    base, mid, dark, light = PALETTES[palette]
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def fill(x0, y0, x1, y1, col):
        d.rectangle([x0, y0, x1, y1], fill=hx(col))

    regions = {
        "head": (0, 0, 31, 15),
        "chest": (16, 16, 39, 31),
        "legs": (0, 16, 15, 31),
        "boots": (0, 16, 15, 31),
    }
    x0, y0, x1, y1 = regions[layer]
    fill(x0, y0, x1, y1, base)
    if layer == "chest":
        fill(40, 16, 55, 31, shade(base, 0.9))
        fill(16, 16, 39, 18, mid)
        fill(16, 29, 39, 31, dark)
        fill(26, 20, 29, 27, light)
    elif layer == "head":
        fill(0, 0, 31, 2, light)
        fill(0, 13, 31, 15, dark)
        fill(8, 6, 23, 7, mid)
    elif layer == "legs":
        fill(0, 16, 15, 17, mid)
        fill(0, 29, 15, 31, dark)
    else:
        fill(0, 27, 15, 31, dark)
        fill(0, 16, 15, 17, light)
    for y in range(0, 32, 4):
        for x in range(0, 64, 4):
            r, g, b, a = img.getpixel((x, y))
            if a and (x * 7 + y * 13) % 11 == 0:
                img.putpixel((x, y), (max(r - 16, 0), max(g - 16, 0), max(b - 16, 0), a))
    return img


def armor_attachable(item_id, layer, palette):
    var, geo = ARMOR_LAYER[layer]
    w(f"{RP}/attachables/{item_id}.json", {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": f"{NS}:{item_id}",
                "materials": {"default": "armor", "enchanted": "armor_enchanted"},
                "textures": {
                    "default": f"textures/models/armor/ln_{layer}_{palette}",
                    "enchanted": "textures/misc/enchanted_armor_glint",
                },
                "geometry": {"default": geo},
                "scripts": {"parent_setup": f"variable.{var} = 0.0;"},
                "render_controllers": ["controller.render.armor"],
            },
        },
    })


EXTRA_ARMOR = {
    "armor_leather_plus1": "chest", "armor_chain_plus1": "chest",
    "armor_plate_plus1": "chest", "armor_plate_plus3": "chest",
    "helmet_plus1": "head", "helmet_plus2": "head",
    "boots_elvenkind": "boots", "boots_speed": "boots", "boots_levitation": "boots",
    "bracers_defense": "chest", "cloak_elvenkind": "chest",
    "cloak_protection": "chest", "cloak_invisibility": "chest",
}


def armor_layer_for(iid):
    if iid in EXTRA_ARMOR:
        return EXTRA_ARMOR[iid]
    if iid.endswith("_helmet") or iid.endswith("_hood"):
        return "head"
    if iid.endswith("_chest") or iid.endswith("_chestplate") or iid.endswith("_robe"):
        return "chest"
    if iid.endswith("_legs"):
        return "legs"
    if iid.endswith("_boots"):
        return "boots"
    return None


if __name__ == "__main__":
    main()
