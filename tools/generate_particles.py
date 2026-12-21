"""LEGENDS & NIGHTMARES - 1.1: atmosphere particles (custom, no shaders)."""
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "ln_addon", "RP")

DOT = [("firefly", (255, 240, 140), (0, 0)), ("ash", (150, 146, 150), (4, 0)),
       ("spark", (255, 170, 90), (8, 0)), ("dust", (200, 180, 130), (12, 0)),
       ("mist", (215, 225, 235), (0, 4)),
       ("magic_arcane", (186, 132, 255), (0, 8)),
       ("magic_fire", (255, 138, 60), (4, 8)),
       ("magic_ice", (150, 226, 255), (8, 8)),
       ("magic_holy", (255, 238, 170), (12, 8))]


def texture():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for name, color, (x, y) in DOT:
        d.rectangle([x, y, x + 3, y + 3], fill=(*color, 255))
        d.rectangle([x + 1, y + 1, x + 2, y + 2], fill=(255, 255, 255, 255))
    os.makedirs(os.path.join(RP, "textures", "particle"), exist_ok=True)
    img.save(os.path.join(RP, "textures", "particle", "ln_particles.png"))


def effect(name, uv, color, speed, life, gravity, size=0.07):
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
                    "size": [size, size],
                    "facing_camera_mode": "lookat_xyz",
                    "uv": {
                        "texture_width": 16, "texture_height": 16,
                        "uv": list(uv), "uv_size": [4, 4],
                    },
                },
                "minecraft:particle_appearance_tinting": {"color": color},
            },
        },
    }


def main():
    os.makedirs(os.path.join(RP, "particles"), exist_ok=True)
    texture()
    specs = {
        "firefly": ((0, 0), [0.95, 1.0, 0.5, 0.9], 0.1, 4.0, 0.02, 0.06),
        "ash": ((4, 0), [0.6, 0.58, 0.6, 0.8], 0.05, 6.0, -0.02, 0.05),
        "spark": ((8, 0), [1.0, 0.7, 0.35, 1.0], 0.4, 1.2, -0.1, 0.05),
        "dust": ((12, 0), [0.85, 0.78, 0.6, 0.7], 0.08, 5.0, -0.01, 0.06),
        "mist": ((0, 4), [0.85, 0.9, 0.95, 0.35], 0.03, 8.0, 0.0, 0.9),
        "magic_arcane": ((0, 8), [0.73, 0.52, 1.0, 1.0], 0.12, 1.2, 0.02, 0.35),
        "magic_fire": ((4, 8), [1.0, 0.54, 0.24, 1.0], 0.14, 1.0, 0.05, 0.3),
        "magic_ice": ((8, 8), [0.59, 0.89, 1.0, 1.0], 0.12, 1.4, -0.02, 0.4),
        "magic_holy": ((12, 8), [1.0, 0.93, 0.67, 1.0], 0.1, 1.6, 0.03, 0.45),
    }
    for name, (uv, color, speed, life, gravity, size) in specs.items():
        with open(os.path.join(RP, "particles", f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(effect(name, uv, color, speed, life, gravity, size), f,
                      ensure_ascii=False, indent=2)
            f.write("\n")
    print(f"particles: {len(specs)}")


if __name__ == "__main__":
    main()
