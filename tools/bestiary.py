"""LEGENDS & NIGHTMARES - Alpha 0.6: quadruped bestiary (griffin, basilisk, wyrm).

Builds box geometry with automatic UV packing, matching 128x128 atlases, client
entity files, loot tables, spawn rules and a shared quadruped animation set.
"""
import random

from PIL import Image, ImageDraw

from generate_npc import Atlas, add_box, boss_entity, hostile_entity, w, hx, shade
from spec import NS
from generate_npc import BP, RP

# --- quadruped geometry -----------------------------------------------------
def quad_assets(eid, dims, palette, detail, opts=None):
    opts = opts or {}
    atlas = Atlas(128)
    bw, bh, bd = dims["body"]
    lw, lh, ld = dims["leg"]
    hw, hh, hd = dims["head"]
    tw, th, td = dims.get("tail", (3, 3, 10))
    base_y = lh

    body = add_box(atlas, (bw, bh, bd), [-bw // 2, base_y, -bd // 2], palette, detail)
    head_y = base_y + bh - hh - 1
    head = add_box(atlas, (hw, hh, hd), [-hw // 2, head_y, -bd // 2 - hd + 2],
                   palette, detail)

    bones = [
        {"name": "body", "parent": "root", "pivot": [0, base_y + bh // 2, 0], "cubes": [body]},
        {"name": "head", "parent": "body", "pivot": [0, head_y + hh // 2, -bd // 2],
         "cubes": [head]},
    ]

    leg_x = bw // 2 - lw
    leg_z = bd // 2 - ld
    for name, x, z in (("rightFront", -leg_x, -leg_z), ("leftFront", leg_x, -leg_z),
                       ("rightBack", -leg_x, leg_z), ("leftBack", leg_x, leg_z)):
        cube = add_box(atlas, (lw, lh, ld), [x, 0, z], palette, detail)
        bones.append({"name": name, "parent": "root", "pivot": [x + lw // 2, base_y, z + ld // 2],
                      "cubes": [cube]})

    cube = add_box(atlas, (tw, th, td), [-tw // 2, base_y + bh // 2, bd // 2],
                   palette, detail)
    bones.append({"name": "tail", "parent": "body", "pivot": [0, base_y + bh // 2, bd // 2],
                  "rotation": [12, 0, 0], "cubes": [cube]})

    if opts.get("wings"):
        ww, wh, wd = opts["wings"]
        for name, x, rot in (("rightWing", -bw // 2 - ww, [0, 0, 18]),
                             ("leftWing", bw // 2, [0, 0, -18])):
            cube = add_box(atlas, (ww, wh, wd), [x, base_y + bh - 2, -bd // 2 + 2],
                           palette, detail)
            bones.append({"name": name, "parent": "body",
                          "pivot": [x + ww // 2 if x < 0 else x + ww // 2,
                                    base_y + bh - 2, -bd // 2 + 2],
                          "rotation": rot, "cubes": [cube]})

    if opts.get("horns"):
        for name, x in (("rightHorn", -hw // 2 + 1), ("leftHorn", hw // 2 - 2)):
            cube = add_box(atlas, (2, 3, 2), [x, head_y + hh, -bd // 2 - hd + 3],
                           palette, detail)
            bones.append({"name": name, "parent": "head",
                          "pivot": [x + 1, head_y + hh, -bd // 2 - hd + 4], "cubes": [cube]})

    geo_id = f"geometry.ln_{eid}"
    w(f"{RP}/models/entity/ln_{eid}.geo.json", {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": geo_id,
                "texture_width": 128,
                "texture_height": 128,
                "visible_bounds_width": 5,
                "visible_bounds_height": 5,
                "visible_bounds_offset": [0, 2, 0],
            },
            "bones": [{"name": "root", "pivot": [0, 0, 0]}] + bones,
        }],
    })
    atlas.img.save(f"{RP}/textures/entity/ln_{eid}.png")

    w(f"{RP}/entity/{eid}.entity.json", {
        "format_version": "1.10.0",
        "minecraft:client_entity": {
            "description": {
                "identifier": f"{NS}:{eid}",
                "materials": {"default": "entity_alphatest"},
                "textures": {"default": f"textures/entity/ln_{eid}"},
                "geometry": {"default": geo_id},
                "animations": {
                    "idle": "animation.ln_quad.idle",
                    "walk": "animation.ln_quad.walk",
                    "look_at_target": "animation.ln_npc.look_at_target",
                    "attack": "animation.ln_quad.attack",
                    "roar": "animation.ln_boss.roar",
                    "move": "controller.animation.ln_quad.move",
                },
                "scripts": {"animate": ["look_at_target", "move", "attack", "roar"]},
                "render_controllers": ["controller.render.ln_npc"],
                "spawn_egg": {"texture": f"{NS}_{eid}_spawn_egg", "texture_index": 0},
            },
        },
    })


# --- palettes / details -----------------------------------------------------
GRIFFIN = ("#c8a060", "#f0d090", "#6a4a20")
BASILISK = ("#4f8f5a", "#7fc088", "#1f4a28")
WYRM = ("#5a2a24", "#8a4034", "#2a100c")


def feather_detail(d, face, x, y, wd, hg, base):
    for row in range(1, hg - 1, 3):
        d.line([x, y + row, x + wd - 1, y + row], fill=hx(shade(base, 0.8)))
    if face == "front":
        d.rectangle([x + wd // 2 - 2, y + 2, x + wd // 2 + 1, y + 4], fill=hx("#e0b030"))
        d.point((x + wd // 2 - 2, y + 3), fill=hx("#2a1a10"))
        d.point((x + wd // 2 + 1, y + 3), fill=hx("#2a1a10"))
        d.rectangle([x + wd // 2 - 1, y + hg - 4, x + wd // 2, y + hg - 3], fill=hx("#2a1a10"))


def scale_detail(d, face, x, y, wd, hg, base):
    for row in range(0, hg, 2):
        for col in range((row // 2) % 2, wd, 3):
            d.point((x + col, y + row), fill=hx(shade(base, 0.85)))
    if face == "front":
        d.rectangle([x + wd // 2 - 2, y + 3, x + wd // 2 - 1, y + 4], fill=hx("#f0e040"))
        d.rectangle([x + wd // 2 + 1, y + 3, x + wd // 2 + 2, y + 4], fill=hx("#f0e040"))


def wyrm_detail(d, face, x, y, wd, hg, base):
    rnd = random.Random(wd * 31 + hg * 17 + x)
    for _ in range(max(2, (wd * hg) // 30)):
        d.point((rnd.randint(x, x + wd - 1), rnd.randint(y, y + hg - 1)),
                fill=hx(shade(base, rnd.choice([1.15, 0.8]))))
    if face == "front":
        for ex in (wd // 2 - 3, wd // 2 + 1):
            d.rectangle([x + ex, y + 3, x + ex + 1, y + 4], fill=hx("#ffd040"))
        d.rectangle([x + wd // 2 - 2, y + hg - 3, x + wd // 2 + 1, y + hg - 2],
                    fill=hx("#f0ecd8"))
    if face == "top":
        d.line([x, y + hg // 2, x + wd - 1, y + hg // 2], fill=hx("#e07030"))


def animations():
    w(f"{RP}/animations/ln_quad.animation.json", {
        "format_version": "1.8.0",
        "animations": {
            "animation.ln_quad.idle": {
                "loop": True,
                "animation_length": 4.0,
                "bones": {
                    "tail": {"rotation": {"0": [0, 10, 0], "2": [0, -10, 0], "4": [0, 10, 0]}},
                    "head": {"rotation": {"0": [0, 0, 0], "2": [-4, 0, 0], "4": [0, 0, 0]}},
                    "rightWing": {"rotation": {"0": [0, 0, 18], "2": [0, 0, 26], "4": [0, 0, 18]}},
                    "leftWing": {"rotation": {"0": [0, 0, -18], "2": [0, 0, -26], "4": [0, 0, -18]}},
                },
            },
            "animation.ln_quad.attack": {
                "loop": True,
                "animation_length": 0.7,
                "bones": {
                    "head": {"rotation": [
                        "14 * query.is_delayed_attacking * math.sin(query.anim_time * 500)", 0, 0]},
                    "body": {"rotation": [
                        "-6 * query.is_delayed_attacking * math.sin(query.anim_time * 500)", 0, 0]},
                },
            },
            "animation.ln_quad.walk": {
                "loop": True,
                "animation_length": 1.0,
                "bones": {
                    "rightFront": {"rotation": {"0": [28, 0, 0], "0.5": [-28, 0, 0], "1": [28, 0, 0]}},
                    "leftFront": {"rotation": {"0": [-28, 0, 0], "0.5": [28, 0, 0], "1": [-28, 0, 0]}},
                    "rightBack": {"rotation": {"0": [-28, 0, 0], "0.5": [28, 0, 0], "1": [-28, 0, 0]}},
                    "leftBack": {"rotation": {"0": [28, 0, 0], "0.5": [-28, 0, 0], "1": [28, 0, 0]}},
                    "tail": {"rotation": {"0": [0, 8, 0], "0.5": [0, -8, 0], "1": [0, 8, 0]}},
                },
            },
        },
    })
    w(f"{RP}/animation_controllers/ln_quad.ac.json", {
        "format_version": "1.10.0",
        "animation_controllers": {
            "controller.animation.ln_quad.move": {
                "initial_state": "idle",
                "states": {
                    "idle": {"animations": ["idle"],
                             "transitions": [{"walk": "query.modified_move_speed > 0.05"}],
                             "blend_transition": 0.2},
                    "walk": {"animations": ["walk"],
                             "transitions": [{"idle": "query.modified_move_speed <= 0.05"}],
                             "blend_transition": 0.2},
                },
            },
        },
    })


# --- entities, loot, spawn --------------------------------------------------
def entities():
    w(f"{BP}/entities/griffin.json", hostile_entity(
        "griffin", 80, 0.34, 8, "loot_tables/entities/ln_griffin.json",
        attack_range=18, box=(1.4, 1.6), families=["ln_monster", "ln_griffin", "monster", "mob"]))
    w(f"{BP}/entities/basilisk.json", hostile_entity(
        "basilisk", 110, 0.30, 9, "loot_tables/entities/ln_basilisk.json",
        attack_range=14, box=(1.2, 1.2), families=["ln_monster", "ln_basilisk", "monster", "mob"]))
    w(f"{BP}/entities/wyrm.json", boss_entity(
        "wyrm", 500, 0.24, 16, "loot_tables/entities/ln_wyrm.json",
        "Пепельный Вирм", (2.4, 2.6), 22, 0.28, 400))


def loot():
    def item(name, lo, hi, weight=1):
        return {"type": "item", "name": f"{NS}:{name}", "weight": weight,
                "functions": [{"function": "set_count", "count": {"min": lo, "max": hi}}]}

    tables = {
        "ln_griffin": [[item("griffin_feather", 2, 4)], [item("griffin_talon", 1, 2)],
                       [item("coin", 2, 5)]],
        "ln_basilisk": [[item("basilisk_scale", 2, 3)], [item("basilisk_eye", 1, 1)],
                        [item("coin", 3, 6)]],
        "ln_wyrm": [[item("wyrm_heart", 1, 1)], [item("dragon_scale", 2, 4)],
                    [item("coin", 25, 45)]],
    }
    for name, pools in tables.items():
        w(f"{BP}/loot_tables/entities/{name}.json",
          {"pools": [{"rolls": 1, "entries": e} for e in pools]})


def spawn_rules():
    overworld = {"test": "has_biome_tag", "operator": "==", "value": "overworld"}
    w(f"{BP}/spawn_rules/griffin.json", {
        "format_version": "1.8.0",
        "minecraft:spawn_rules": {
            "description": {"identifier": f"{NS}:griffin", "population_control": "monster"},
            "conditions": [{
                "minecraft:spawns_on_surface": {},
                "minecraft:brightness_filter": {"min": 8, "max": 15, "adjust_for_weather": False},
                "minecraft:difficulty_filter": {"min": "normal", "max": "hard"},
                "minecraft:weight": {"default": 3},
                "minecraft:herd": {"min_size": 1, "max_size": 2},
                "minecraft:density_limit": {"surface": 2},
                "minecraft:biome_filter": overworld,
            }],
        },
    })
    w(f"{BP}/spawn_rules/basilisk.json", {
        "format_version": "1.8.0",
        "minecraft:spawn_rules": {
            "description": {"identifier": f"{NS}:basilisk", "population_control": "monster"},
            "conditions": [{
                "minecraft:spawns_underground": {},
                "minecraft:brightness_filter": {"min": 0, "max": 7, "adjust_for_weather": False},
                "minecraft:difficulty_filter": {"min": "normal", "max": "hard"},
                "minecraft:weight": {"default": 2},
                "minecraft:herd": {"min_size": 1, "max_size": 1},
                "minecraft:density_limit": {"underground": 1},
                "minecraft:biome_filter": overworld,
            }],
        },
    })


def main():
    quad_assets("griffin",
                {"body": (10, 9, 18), "leg": (3, 7, 3), "head": (7, 7, 8), "tail": (3, 3, 9)},
                GRIFFIN, feather_detail,
                {"wings": (2, 11, 16), "horns": False})
    quad_assets("basilisk",
                {"body": (9, 7, 16), "leg": (3, 4, 3), "head": (6, 6, 7), "tail": (3, 3, 14)},
                BASILISK, scale_detail, {"horns": False})
    quad_assets("wyrm",
                {"body": (14, 12, 22), "leg": (4, 10, 4), "head": (9, 8, 12), "tail": (5, 5, 16)},
                WYRM, wyrm_detail, {"wings": (2, 16, 22), "horns": True})
    animations()
    entities()
    loot()
    spawn_rules()
    print("bestiary: griffin, basilisk, wyrm")


if __name__ == "__main__":
    main()
