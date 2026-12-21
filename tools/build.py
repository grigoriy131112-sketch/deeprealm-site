"""LEGENDS & NIGHTMARES - validate sources against official schemas, build .mcaddon."""
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDON = os.path.join(ROOT, "ln_addon")
BP = os.path.join(ADDON, "BP")
SCRIPTS = os.path.join(ADDON, "Scripts")
RP = os.path.join(ADDON, "RP")
DIST = os.path.join(ROOT, "dist")
NAME = "Legends_and_Nightmares_RPG_Core_Alpha_1.0"
README = os.path.join(ROOT, "docs", "README_ALPHA_1.0.md")

with open(os.path.join(ROOT, "tools", "allowed.json"), encoding="utf-8") as f:
    ALLOWED = json.load(f)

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
    "golden_apple", "potion", "poppy", "dandelion", "wheat", "egg", "honey_bottle", "arrow",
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


def rel(path):
    return os.path.relpath(path, ROOT)


def check_item_ref(ref, where, items):
    ns, _, name = ref.partition(":")
    if ns == "minecraft":
        if name not in VANILLA:
            errors.append(f"{where}: unknown vanilla item '{ref}'")
        return
    if ref not in items:
        errors.append(f"{where}: unknown item '{ref}'")


def main():
    items, recipes, textures = {}, {}, {}
    for path in sorted(walk(os.path.join(BP, "items"))):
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

    atlas_path = os.path.join(RP, "textures", "item_texture.json")
    if os.path.exists(os.path.join(RP, "item_texture.json")):
        errors.append("item_texture.json must live in textures/, not in the pack root")
    if not os.path.exists(atlas_path):
        errors.append("missing textures/item_texture.json")
        sys.exit(1)
    atlas = load(atlas_path)
    for key, val in atlas["texture_data"].items():
        textures[key] = os.path.join(RP, val["textures"] + ".png")

    # --- items -------------------------------------------------------------
    allowed_items = set(ALLOWED["item_components"])
    for ident, data in items.items():
        comps = data["minecraft:item"]["components"]
        for comp in comps:
            if comp not in allowed_items:
                errors.append(f"item {ident}: unknown component {comp}")
        icon = comps.get("minecraft:icon")
        if not icon:
            errors.append(f"item {ident}: no icon")
        else:
            key = icon["texture"] if isinstance(icon, dict) else icon
            png = textures.get(key)
            if not png:
                errors.append(f"item {ident}: icon '{key}' missing in item_texture.json")
            elif not os.path.exists(png):
                errors.append(f"item {ident}: texture file missing {png}")
        wearable = comps.get("minecraft:wearable")
        if wearable and wearable.get("slot", "").startswith("slot.armor"):
            if comps.get("minecraft:max_stack_size") != 1:
                errors.append(f"item {ident}: armor must stack to 1")
        placer = comps.get("minecraft:entity_placer")
        if placer and not placer.get("entity"):
            errors.append(f"item {ident}: entity_placer without entity")

    # --- recipes -----------------------------------------------------------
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

    # --- entities ----------------------------------------------------------
    allowed_ent = set(ALLOWED["entity_components"])
    ent_ids = set()
    for path in sorted(walk(os.path.join(BP, "entities"))):
        data = load(path)
        if not data:
            continue
        ent = data["minecraft:entity"]
        ent_ids.add(ent["description"]["identifier"])
        groups = [ent.get("components", {})] + list(ent.get("component_groups", {}).values())
        for group in groups:
            for comp, val in group.items():
                if comp not in allowed_ent:
                    errors.append(f"{rel(path)}: unknown component {comp}")
                if comp == "minecraft:trade_table" and not os.path.exists(
                        os.path.join(BP, val["table"])):
                    errors.append(f"{rel(path)}: missing trade table {val['table']}")
                if comp == "minecraft:loot" and not os.path.exists(
                        os.path.join(BP, val["table"])):
                    errors.append(f"{rel(path)}: missing loot table {val['table']}")

    # --- spawn rules -------------------------------------------------------
    cond_allowed = set(ALLOWED["spawn_conditions"])
    for path in sorted(walk(os.path.join(BP, "spawn_rules"))):
        data = load(path)
        if not data:
            continue
        rule = data["minecraft:spawn_rules"]
        ident = rule["description"]["identifier"]
        if ident not in ent_ids:
            errors.append(f"{rel(path)}: spawn rule for unknown entity {ident}")
        for cond in rule["conditions"]:
            for key in cond:
                if key not in cond_allowed:
                    errors.append(f"{rel(path)}: unknown spawn condition {key}")

    # --- trades / loot -----------------------------------------------------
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

    # --- resource pack -----------------------------------------------------
    geos = set()
    for path in sorted(walk(os.path.join(RP, "models"))):
        data = load(path)
        if not data:
            continue
        for geo in data["minecraft:geometry"]:
            geos.add(geo["description"]["identifier"])

    anims = set()
    for path in sorted(walk(os.path.join(RP, "animations"))):
        data = load(path)
        if data:
            anims.update(data.get("animations", {}))
    controllers = set()
    for path in sorted(walk(os.path.join(RP, "animation_controllers"))):
        data = load(path)
        if data:
            controllers.update(data.get("animation_controllers", {}))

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
        for geo in desc.get("geometry", {}).values():
            if geo not in geos:
                errors.append(f"client {desc['identifier']}: unknown geometry {geo}")
        for name, anim in desc.get("animations", {}).items():
            if anim.startswith("controller."):
                if anim not in controllers:
                    errors.append(f"client {desc['identifier']}: unknown controller {anim}")
            elif anim not in anims:
                errors.append(f"client {desc['identifier']}: unknown animation {anim}")
        for script_anim in desc.get("scripts", {}).get("animate", []):
            if script_anim not in desc.get("animations", {}):
                errors.append(f"client {desc['identifier']}: animate '{script_anim}' not declared")

    if ent_ids - client_ids:
        errors.append(f"entities without client entity: {sorted(ent_ids - client_ids)}")
    if client_ids - ent_ids:
        errors.append(f"client entities without server entity: {sorted(client_ids - ent_ids)}")

    # --- manifests ---------------------------------------------------------
    for pack in (BP, RP):
        manifest = load(os.path.join(pack, "manifest.json"))
        if manifest and not os.path.exists(os.path.join(pack, "pack_icon.png")):
            warnings.append(f"{os.path.basename(pack)}: no pack_icon.png")

        # --- script pack ------------------------------------------------
    script_manifest = os.path.join(SCRIPTS, "manifest.json")
    script_entry = os.path.join(SCRIPTS, "scripts", "main.js")
    if not os.path.exists(script_manifest):
        warnings.append("script pack missing: ln_addon/Scripts/manifest.json")
    else:
        sm = load(script_manifest)
        if not any(m.get("type") == "script" for m in sm.get("modules", [])):
            errors.append("script manifest has no script module")
        if not os.path.exists(script_entry):
            errors.append("script entry scripts/main.js missing")
        else:
            with open(script_entry, encoding="utf-8") as f:
                js = f.read()
            if "@minecraft/server" not in js:
                errors.append("main.js does not import @minecraft/server")
            if js.count("{") != js.count("}"):
                errors.append("main.js has unbalanced braces")

    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)
    for w_ in warnings:
        print("  warn:", w_)

    # --- build -------------------------------------------------------------
    os.makedirs(DIST, exist_ok=True)
    bp_pack = os.path.join(DIST, "LN_RPG_Core_BP.mcpack")
    rp_pack = os.path.join(DIST, "LN_RPG_Core_RP.mcpack")
    for src, out in ((BP, bp_pack), (RP, rp_pack)):
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for path in sorted(walk(src)):
                z.write(path, os.path.relpath(path, src))

    script_pack = os.path.join(DIST, "LN_RPG_Scripts.mcpack")
    SCRIPT_PACK_SRC = script_pack
    if os.path.exists(SCRIPTS):
        with zipfile.ZipFile(script_pack, "w", zipfile.ZIP_DEFLATED) as z:
            for path in sorted(walk(SCRIPTS)):
                z.write(path, os.path.relpath(path, SCRIPTS))

    out = os.path.join(DIST, NAME + ".mcaddon")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(bp_pack, "LN_RPG_Core_BP.mcpack")
        z.write(rp_pack, "LN_RPG_Core_RP.mcpack")
        if os.path.exists(SCRIPT_PACK_SRC):
            z.write(script_pack, "LN_RPG_Scripts.mcpack")
        if os.path.exists(README):
            z.write(README, os.path.basename(README))

    print(f"OK  items={len(items)}  recipes={len(recipes)}  entities={len(ent_ids)}  "
          f"geometries={len(geos)}")
    print(f"built {out}  ({os.path.getsize(out) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
