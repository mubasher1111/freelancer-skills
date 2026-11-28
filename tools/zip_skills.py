"""Build dist/<skill>.zip for each skill, for upload to Claude.ai (Settings > Capabilities > Skills)."""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "plugins", "freelancer-skills", "skills")
DIST = os.path.join(ROOT, "dist")
os.makedirs(DIST, exist_ok=True)

for name in sorted(os.listdir(SKILLS)):
    src = os.path.join(SKILLS, name)
    path = os.path.join(DIST, f"{name}.zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for f in sorted(files):
                full = os.path.join(folder, f)
                z.write(full, os.path.join(name, os.path.relpath(full, src)))
    print("zipped", os.path.relpath(path, ROOT))
