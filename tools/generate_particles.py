"""LEGENDS & NIGHTMARES - 1.1: atmosphere particles (custom, no shaders)."""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "ln_addon", "RP")

# 8 particles per row on a 128x128 sheet: soft radial glow, not flat squares.
CELL = 32
DOT = [("firefly", (255, 240, 140)), ("ash", (150, 146, 150)),
       ("spark", (255, 170, 90)), ("dust", (200, 180, 130)),
       ("mist", (215, 225, 235)), ("magic_arcane", (186, 132, 255)),
       ("magic_fire", (255, 138, 60)), ("magic_ice", (150, 226, 255)),
       ("magic_holy", (255, 238, 170)), ("smoke", (110, 106, 112))]

SHEET = 128
PER_ROW = SHEET // CELL


def cell_uv(index):
    return ((index % PER_ROW) * CELL, (index // PER_ROW) * CELL)


def texture():
    img = Image.new("RGBA", (SHEET, SHEET), (0, 0, 0, 0))
    px = img.load()
    for i, (name, color) in enumerate(DOT):
        ox, oy = cell_uv(i)
        cx = oy and 0 or 0
        c = CELL / 2 - 0.5
        for y in range(CELL):
            for x in range(CELL):
                dx, dy = x - c, y - c
                dist = (dx * dx + dy * dy) ** 0.5 / c
                if dist > 1:
                    continue
                glow = (1 - dist) ** 2
                core = max(0.0, 1 - dist * 2.2) ** 1.5
                r = int(color[0] * glow + 255 * core * 0.7)
                g = int(color[1] * glow + 255 * core * 0.7)
                b = int(color[2] * glow + 255 * core * 0.7)
                a = int(255 * min(1.0, glow * 1.5 + core * 0.8))
                px[ox + x, oy + y] = (min(255, r), min(255, g), min(255, b), a)
    os.makedirs(os.path.join(RP, "textures", "particle"), exist_ok=True)
    img.save(os.path.join(RP, "textures", "particle", "ln_particles.png"))


def effect(name, uv, color, speed, life, gravity, size=0.07, grow=0.0):
    return {
        "format_version": "1.10.0",
        "particle_effect": {
            "description": {
                "identifier": f"ln:{name}",
                "basic_render_parameters": {
                    "material": "particles_alpha",
                    "texture": "textures/particle/ln_particles",
                },
            },
            "components": {
                "minecraft:emitter_rate_instant": {"num_particles": 2},
                "minecraft:emitter_lifetime_once": {"active_time": 0.1},
                "minecraft:emitter_shape_sphere": {"radius": 3.0, "direction": "outwards"},
                "minecraft:particle_lifetime_expression": {"max_lifetime": life},
                "minecraft:particle_initial_speed": speed,
                "minecraft:particle_motion_dynamic": {
                    "linear_acceleration": [0, gravity, 0],
                    "linear_drag_coefficient": 0.6,
                },
                "minecraft:particle_appearance_billboard": {
                    "size": [f"{size} * (1 + variable.particle_age * {grow})",
                             f"{size} * (1 + variable.particle_age * {grow})"],
                    "facing_camera_mode": "lookat_xyz",
                    "uv": {
                        "texture_width": SHEET, "texture_height": SHEET,
                        "uv": list(uv), "uv_size": [CELL, CELL],
                    },
                },
                "minecraft:particle_appearance_tinting": {
                    "color": [color[0], color[1], color[2],
                              "1.0 - 0.85 * variable.particle_age / variable.particle_lifetime"],
                },
            },
        },
    }


def main():
    os.makedirs(os.path.join(RP, "particles"), exist_ok=True)
    texture()
    specs = {
        "firefly": (0, [0.95, 1.0, 0.5], 0.1, 4.0, 0.02, 0.06, 0.0),
        "ash": (1, [0.6, 0.58, 0.6], 0.05, 6.0, -0.02, 0.05, 0.0),
        "spark": (2, [1.0, 0.7, 0.35], 0.4, 1.2, -0.1, 0.05, 0.6),
        "dust": (3, [0.85, 0.78, 0.6], 0.08, 5.0, -0.01, 0.06, 0.2),
        "mist": (4, [0.85, 0.9, 0.95], 0.03, 8.0, 0.0, 0.9, 0.35),
        "magic_arcane": (5, [0.73, 0.52, 1.0], 0.12, 1.2, 0.02, 0.35, 0.9),
        "magic_fire": (6, [1.0, 0.54, 0.24], 0.14, 1.0, 0.05, 0.3, 0.8),
        "magic_ice": (7, [0.59, 0.89, 1.0], 0.12, 1.4, -0.02, 0.4, 0.5),
        "magic_holy": (8, [1.0, 0.93, 0.67], 0.1, 1.6, 0.03, 0.45, 0.4),
        "smoke": (9, [0.45, 0.43, 0.47], 0.06, 5.0, 0.04, 0.3, 1.1),
    }
    for name, (idx, color, speed, life, gravity, size, grow) in specs.items():
        with open(os.path.join(RP, "particles", f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(effect(name, cell_uv(idx), color, speed, life, gravity, size, grow),
                      f, ensure_ascii=False, indent=2)
            f.write("\n")
    print(f"particles: {len(specs)}")


if __name__ == "__main__":
    main()
