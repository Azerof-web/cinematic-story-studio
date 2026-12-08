"""Motion graphics scenes drawn locally (Pillow + ffmpeg), 1080x1920 at 30 fps.
Reads motion.json next to project.json (or cfg["motion"]) and writes build/motion/<id>.mp4."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from captions import resolve_font
from PIL import Image, ImageDraw, ImageFont

W, H, SAFE = 1080, 1920, 920
TYPES = {"title": ("text",), "number": ("value", "label"), "list": ("items",), "compare": ("left", "right")}
THEME = {"background": "#101820", "text": "#FFFFFF", "accent": "#FFE600"}

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

def validate(scenes):
    problems, seen = [], set()
    for i, s in enumerate(scenes):
        sid, kind = str(s.get("id", "")), s.get("type")
        if not re.fullmatch(r"[A-Za-z0-9_\-]+", sid) or sid in seen:
            problems.append(f"scene {i}: id must be unique, letters, digits, _ or -")
        seen.add(sid)
        if kind not in TYPES:
            problems.append(f"scene {i}: type must be one of {', '.join(TYPES)}")
            continue
        missing = [k for k in TYPES[kind] if not s.get(k) and s.get(k) != 0]
        if missing:
            problems.append(f"scene {i} ({kind}): missing {', '.join(missing)}")
        if kind == "list" and len(s.get("items") or []) > 5:
            problems.append(f"scene {i}: at most 5 list items")
        if not 0.5 <= float(s.get("seconds", 3)) <= 30:
            problems.append(f"scene {i}: seconds must be between 0.5 and 30")
    if problems:
        sys.exit("\n".join(problems))

def wrap(d, text, font, width):
    lines, cur = [], ""
    for word in str(text).split():
        trial = (cur + " " + word).strip()
        if cur and d.textlength(trial, font=font) > width:
            lines.append(cur); cur = word
        else:
            cur = trial
    return lines + [cur]

def block(d, text, path, size, width, max_lines=4):
    """Largest font at or below `size` that fits `text` in the width and line count."""
    while True:
        font = ImageFont.truetype(path, size)
        lines = wrap(d, text, font, width)
        if size <= 30 or (len(lines) <= max_lines and all(d.textlength(x, font=font) <= width for x in lines)):
            return font, lines, int(size * 1.18)
        size -= 4

def put(img, text, path, size, cy, colour, progress, cx=W // 2, width=SAFE, rise=70, max_lines=4):
    """Centred text block that fades and rises in as progress goes 0 -> 1."""
    p = ease(progress)
    if p <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    font, lines, step = block(d, text, path, size, width, max_lines)
    y = cy - step * (len(lines) - 1) / 2 + (1 - p) * rise
    for line in lines:
        d.text((cx, y), line, font=font, fill=colour, anchor="mm")
        y += step
    layer.putalpha(layer.getchannel("A").point(lambda a: int(a * p)))
    img.alpha_composite(layer)

def count_up(value, p):
    """'87%' counts from 0 to 87%; non-numeric text is shown as is."""
    m = re.fullmatch(r"(\D*?)(\d+)(?:([.,])(\d+))?(\D*)", str(value))
    if not m or p >= 1:
        return str(value)
    pre, whole, sep, frac, post = m.groups()
    places = len(frac or "")
    n = float(whole + ("." + frac if frac else "")) * ease(p)
    return pre + f"{n:.{places}f}".replace(".", sep or ".") + post

def draw(scene, t, path, theme):
    img = Image.new("RGBA", (W, H), theme["background"])
    d = ImageDraw.Draw(img)
    kind, text, accent = scene["type"], theme["text"], theme["accent"]
    if kind == "title":
        put(img, str(scene["text"]).upper(), path, 170, 860, text, t / 0.5)
        bar = 420 * ease((t - 0.35) / 0.5)
        if bar > 1:
            d = ImageDraw.Draw(img)
            d.rectangle([W / 2 - bar / 2, 1180, W / 2 + bar / 2, 1198], fill=accent)
        if scene.get("subtitle"):
            put(img, scene["subtitle"], path, 70, 1290, text, (t - 0.6) / 0.5)
    elif kind == "number":
        put(img, count_up(scene["value"], t / 1.2), path, 400, 820, accent, t / 0.4, max_lines=1)
        put(img, str(scene["label"]).upper(), path, 90, 1150, text, (t - 0.5) / 0.5)
    elif kind == "list":
        if scene.get("heading"):
            put(img, str(scene["heading"]).upper(), path, 110, 420, accent, t / 0.4, max_lines=2)
        for i, item in enumerate(scene["items"]):
            put(img, f"{i + 1}. {item}", path, 76, 700 + i * 210, text, (t - 0.4 - i * 0.45) / 0.4, max_lines=2)
    else:
        put(img, str(scene["left"]).upper(), path, 130, 640, text, t / 0.5, rise=-70)
        put(img, "VS", path, 110, 960, accent, (t - 0.4) / 0.4)
        put(img, str(scene["right"]).upper(), path, 130, 1280, text, (t - 0.7) / 0.5)
    return img.convert("RGB")

def main(cfg):
    spec = os.path.join(cfg["base"], cfg.get("motion") or "motion.json")
    need_file(spec, "write motion.json (see references/motion.md)")
    try:
        scenes = json.load(open(spec, encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"motion file is not valid JSON: {e}")
    validate(scenes)
    path, _ = resolve_font(cfg.get("font") or {})
    os.makedirs(bpath(cfg, "motion"), exist_ok=True)
    tiles = []
    for s in scenes:
        theme = dict(THEME, **(cfg.get("motion_theme") or {}), **(s.get("theme") or {}))
        n = round(float(s.get("seconds", 3)) * FPS)
        out = bpath(cfg, "motion", s["id"] + ".mp4")
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(n):
            frame = draw(s, i / FPS, path, theme)
            p.stdin.write(frame.tobytes())
        p.stdin.close()
        if p.wait():
            sys.exit("ffmpeg failed while writing " + out)
        tiles.append(frame.resize((270, 480)))
        print(f"{s['id']}: {s['type']}, {n / FPS:.1f} s -> {out}")
    sheet_img = Image.new("RGB", (270 * min(len(tiles), 4), 480 * ((len(tiles) + 3) // 4)))
    for i, tile in enumerate(tiles):
        sheet_img.paste(tile, (270 * (i % 4), 480 * (i // 4)))
    sheet_img.save(bpath(cfg, "sheet_motion.jpg"))
    print("Look at build/sheet_motion.jpg (final frame of each scene).")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: motion.py project.json")
    main(load(sys.argv[1]))
