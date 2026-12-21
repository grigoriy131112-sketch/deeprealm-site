"""Полная сборка: все генераторы в правильном порядке, затем проверка и упаковка."""
import subprocess
import sys

STEPS = ["generate.py", "generate_npc.py", "bestiary.py", "generate_srd.py",
         "generate_models3d.py", "generate_particles.py", "generate_sky.py",
         "generate_scripts.py", "gen_entity_lang.py", "gen_docs.py", "build.py"]

for step in STEPS:
    print(f"== {step}")
    res = subprocess.run([sys.executable, step])
    if res.returncode != 0:
        sys.exit(res.returncode)
