"""LEGENDS & NIGHTMARES - validate sources and build the .mcaddon."""
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDON = os.path.join(ROOT, "ln_addon")
BP = os.path.join(ADDON, "BP")
RP = os.path.join(ADDON, "RP")
DIST = os.path.join(ROOT, "dist")
NAME = "Legends_and_Nightmares_RPG_Core_Alpha_0.4"

VANILLA = {
    "iron_ingot", "gold_ingot", "gold_nugget", "iron_nugget", "copper_ingot",
    "netherite_scrap", "diamond", "emerald", "lapis_lazuli", "quartz",
    "amethyst_shard", "redstone", "glowstone_dust", "blaze_powder", "magma_cream",
    "gunpowder", "bone", "leather", "string", "feather", "flint", "coal",
    "ink_sac", "paper", "book", "stick", "oak_planks", "cobblestone",
    "clay_ball", "glass_bottle", "compass", "sugar", "brown_mushroom",
    "spider_eye", "rotten_flesh", "phantom_membrane", "dragon_breath",
    "prismarine_shard", "slime_ball", "honeycomb", "ender_pearl",
    "ghast_tear", "white_wool", "blue_ice", "green_dye", "red_dye", "blue_dye",
}

errors = []
warnings = []


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"JSON error in {os.path.relpath(path, ROOT)}: {exc}")
        return None


def walk(root):
    for base, _, files in os.walk(root):
        for name in files:
            yield os.path.join(base, name)


def collect():
    items, recipes, textures = {}, {}, {}
    bp_items = os.path.join(BP, "items")
    for path in sorted(walk(bp_items)):
        data = load(path)
        if not data:
            continue
        desc = data["minecraft:item"]["description"]
        items[desc["identifier"]] = data

    for path in sorted(walk(os.path.join(BP, "recipes"))):
        data = load(path)
        if not data:
            continue
        key = next(k for k in data if k.startswith("minecraft:recipe_"))
        recipes[data[key]["description"]["identifier"]] = (key, data[key])

    atlas = load(os.path.join(RP, "item_texture.json"))
    for key, val in atlas["texture_data"].items():
        textures[key] = os.path.join(RP, val["textures"] + ".png")

    return items, recipes, textures


def check_item_ref(ref, where, items):
    ns, _, name = ref.partition(":")
    if ns == "minecraft":
        if name not in VANILLA:
            errors.append(f"{where}: unknown vanilla item '{ref}'")
        return
    if ref not in items:
        errors.append(f"{where}: unknown item '{ref}'")


def main():
    items, recipes, textures = collect()

    # icons
    for ident, data in items.items():
        icon = data["minecraft:item"]["components"].get("minecraft:icon")
        if not icon:
            errors.append(f"item {ident} has no icon")
            continue
        key = icon["texture"] if isinstance(icon, dict) else icon
        png = textures.get(key)
        if not png:
            errors.append(f"item {ident}: icon '{key}' missing in item_texture.json")
        elif not os.path.exists(png):
            errors.append(f"item {ident}: texture file missing {png}")

    # recipes
    for rid, (kind, body) in recipes.items():
        if kind == "minecraft:recipe_shapeless":
            refs = [i["item"] for i in body["ingredients"]]
            if len(refs) > 9:
                errors.append(f"{rid}: {len(refs)} ingredients (max 9)")
        else:
            refs = [v["item"] for v in body["key"].values()]
            rows = body["pattern"]
            if len({len(r) for r in rows}) != 1 or len(rows) > 3 or len(rows[0]) > 3:
                errors.append(f"{rid}: bad pattern {rows}")
        check_item_ref(body["result"]["item"], rid + " result", items)
        for ref in refs:
            check_item_ref(ref, rid, items)

    # entities / trades / loot
    ent_ids = set()
    for path in sorted(walk(os.path.join(BP, "entities"))):
        data = load(path)
        if not data:
            continue
        ent_ids.add(data["minecraft:entity"]["description"]["identifier"])
    for path in sorted(walk(os.path.join(BP, "trading"))):
        data = load(path)
        if not data:
            continue
        for tier in data["tiers"]:
            for group in tier["groups"]:
                for t in group["trades"]:
                    for side in ("wants", "gives"):
                        for entry in t[side]:
                            check_item_ref(entry["item"], f"trade {os.path.basename(path)}", items)
    for path in sorted(walk(os.path.join(BP, "loot_tables"))):
        data = load(path)
        if not data:
            continue
        for pool in data["pools"]:
            for entry in pool["entries"]:
                if entry["type"] == "item":
                    check_item_ref(entry["name"], f"loot {os.path.basename(path)}", items)

    # resource side
    client_ids = set()
    for path in sorted(walk(os.path.join(RP, "entity"))):
        data = load(path)
        if not data:
            continue
        desc = data["minecraft:client_entity"]["description"]
        client_ids.add(desc["identifier"])
        for tex in desc["textures"].values():
            if not os.path.exists(os.path.join(RP, tex + ".png")):
                errors.append(f"client {desc['identifier']}: missing texture {tex}")
        for anim in desc["animations"].values():
            name = anim.split(".")[-1]
            if anim.startswith("controller."):
                continue
            if not re.match(r"animation\.ln_npc\.", anim):
                warnings.append(f"client {desc['identifier']}: external animation {anim}")
    missing_client = ent_ids - client_ids
    if missing_client:
        errors.append(f"entities without client entity: {sorted(missing_client)}")
    missing_server = client_ids - ent_ids
    if missing_server:
        errors.append(f"client entities without server entity: {sorted(missing_server)}")

    for pack in (BP, RP):
        manifest = load(os.path.join(pack, "manifest.json"))
        if manifest and not os.path.exists(os.path.join(pack, "pack_icon.png")):
            warnings.append(f"{os.path.basename(pack)}: no pack_icon.png")

    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print("  ERROR:", e)
        for w_ in warnings:
            print("  warn:", w_)
        sys.exit(1)

    for w_ in warnings:
        print("  warn:", w_)

    os.makedirs(DIST, exist_ok=True)
    bp_pack = os.path.join(DIST, "LN_RPG_Core_BP.mcpack")
    rp_pack = os.path.join(DIST, "LN_RPG_Core_RP.mcpack")
    for src, out in ((BP, bp_pack), (RP, rp_pack)):
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for path in sorted(walk(src)):
                z.write(path, os.path.relpath(path, src))

    readme = os.path.join(ROOT, "docs", "README_ALPHA_0.4.md")
    out = os.path.join(DIST, NAME + ".mcaddon")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(bp_pack, "LN_RPG_Core_BP.mcpack")
        z.write(rp_pack, "LN_RPG_Core_RP.mcpack")
        if os.path.exists(readme):
            z.write(readme, "README_ALPHA_0.4.md")

    size = os.path.getsize(out) / 1024
    print(f"OK  items={len(items)}  recipes={len(recipes)}  entities={len(ent_ids)}")
    print(f"built {out}  ({size:.0f} KB)")


if __name__ == "__main__":
    main()
