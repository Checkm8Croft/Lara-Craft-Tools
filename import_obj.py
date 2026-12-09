#!/usr/bin/env python3
"""Imports Wavefront OBJ models (as exported by Tomb Editor) into the mod's assets.

Usage:
    python3 tools/import_obj.py /path/to/Key1.obj [/path/to/Another.obj ...]

For every OBJ it copies the .obj, the .mtl it references and the texture(s) the .mtl
references into src/main/resources/assets/lara-craft/models/obj/.

Minecraft resource identifiers must be lowercase and cannot contain spaces, so all file
names are normalized (lowercase, spaces replaced by underscores) and the references inside
the .obj and .mtl files are rewritten to match. The mod loads every .obj in that folder
automatically, no code change is needed to make a model available.
"""
import re
import shutil
import sys
from pathlib import Path

ASSET_DIR = Path(__file__).resolve().parent.parent / "src/main/resources/assets/lara-craft/models/obj"


def normalize(name: str) -> str:
    """Lowercase and replace spaces so the name is a valid resource path."""
    return name.strip().lower().replace(" ", "_")


def import_model(obj_path: Path) -> None:
    if not obj_path.is_file():
        raise SystemExit(f"File not found: {obj_path}")

    source_dir = obj_path.parent
    ASSET_DIR.mkdir(parents=True, exist_ok=True)

    obj_lines = obj_path.read_text().splitlines()
    mtl_name = None
    rewritten_obj = []
    for line in obj_lines:
        match = re.match(r"^mtllib\s+(.+)$", line)
        if match:
            mtl_name = match.group(1).strip()
            line = f"mtllib {normalize(mtl_name)}"
        rewritten_obj.append(line)

    target_obj = ASSET_DIR / normalize(obj_path.name)
    target_obj.write_text("\n".join(rewritten_obj) + "\n")
    print(f"  obj      -> {target_obj.name}")

    if mtl_name is None:
        print("  warning: no mtllib line, the model will be drawn with a white texture")
        return

    mtl_path = source_dir / mtl_name
    if not mtl_path.is_file():
        print(f"  warning: material file not found next to the obj: {mtl_path}")
        return

    rewritten_mtl = []
    textures = set()
    for line in mtl_path.read_text().splitlines():
        match = re.match(r"^(\s*)(map_\w+)\s+(.+)$", line)
        if match:
            indent, key, texture = match.groups()
            textures.add(texture.strip())
            line = f"{indent}{key} {normalize(texture)}"
        rewritten_mtl.append(line)

    target_mtl = ASSET_DIR / normalize(mtl_name)
    target_mtl.write_text("\n".join(rewritten_mtl) + "\n")
    print(f"  mtl      -> {target_mtl.name}")

    for texture in sorted(textures):
        texture_path = source_dir / texture
        if texture_path.is_file():
            shutil.copyfile(texture_path, ASSET_DIR / normalize(texture))
            print(f"  texture  -> {normalize(texture)}")
        else:
            print(f"  warning: texture not found next to the obj: {texture_path}")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for arg in sys.argv[1:]:
        print(f"Importing {arg}")
        import_model(Path(arg).expanduser())
    print("Done. Run the game (or reload resources with F3+T) to use the models.")


if __name__ == "__main__":
    main()
