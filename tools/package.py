"""Builds dist/cinematic-story-studio-v<VERSION>.skill (a ZIP with the skill folder at its root)."""
import pathlib, zipfile

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "cinematic-story-studio"
version = (skill / "VERSION").read_text(encoding="utf-8").strip()
out = root / "dist" / f"{skill.name}-v{version}.skill"
out.parent.mkdir(exist_ok=True)
skip = {"__pycache__", "build", ".DS_Store"}
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(skill.rglob("*")):
        if p.is_file() and not skip & set(p.relative_to(skill).parts):
            z.write(p, p.relative_to(root).as_posix())
print(out)
