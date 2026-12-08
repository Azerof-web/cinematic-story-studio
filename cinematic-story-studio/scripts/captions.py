"""ASS captions, on-screen hook and end-card text from align.json."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import ImageFont

MAXW = 930
FONT_FALLBACKS = ["/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf",
                  "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"]
FONT_FAMILIES = {"Anton-Regular.ttf": "Anton",
                 "LiberationSansNarrow-Regular.ttf": "Liberation Sans Narrow",
                 "DejaVuSansCondensed-Bold.ttf": "DejaVu Sans Condensed"}

def resolve_font(f):
    """Return (path, family). A missing font must say what to do, not raise a bare OSError."""
    path = f.get("file", "")
    if path and os.path.exists(path):
        return path, FONT_FAMILIES.get(os.path.basename(path), f.get("name", "Anton"))
    for c in FONT_FALLBACKS:
        if os.path.exists(c):
            fam = FONT_FAMILIES.get(os.path.basename(c), "Font")
            print(f"WARN font '{path}' not found; using {c} ({fam}, PROVISIONAL) - "
                  f"set project.json font.file to keep the intended look")
            return c, fam
    sys.exit(f"Font not found: {path}. Run scripts/setup.sh with alvaro.zip, or set project.json font.file "
             "to any condensed .ttf/.otf. Tried: " + ", ".join(FONT_FALLBACKS))
PUNCT = r"([.!?:,;\u2026]|\.\.\.)['\"\u201d]?$"

def clean(s):
    return s.replace("{", "(").replace("}", ")").replace("\\", "/")

def ts(t):
    c = max(0, round(t * 100))
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"

def fit(font, text, size, maxw=MAXW, spacing=0):
    w = font.getlength(text) + spacing * len(text)
    return size if w <= maxw else int(size * maxw / w)

def ass_colour(value):
    """'#RRGGBB' -> ASS '&H00BBGGRR'."""
    m = re.fullmatch(r"#?([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})", str(value))
    if not m:
        sys.exit(f"style.caption_colour must look like #RRGGBB, got: {value}")
    r, g, b = (x.upper() for x in m.groups())
    return f"&H00{b}{g}{r}"

def main(cfg):
    look = profile(cfg)["style"]
    colour, max_words = ass_colour(look["caption_colour"]), int(look["max_words"])
    need_file(bpath(cfg, "align.json"), "run align.py first")
    a = json.load(open(bpath(cfg, "align.json"), encoding="utf-8"))
    f = cfg.get("font") or {}; size = f.get("size", 148)
    fpath, name = resolve_font(f)
    font = ImageFont.truetype(fpath, size)
    chunks, cur = [], []
    for w in a["words"] if subtitles_on(cfg) else []:
        item = dict(w, t=clean(w["w"].upper().replace("...", "\u2026")))
        if cur and font.getlength(" ".join(x["t"] for x in cur + [item])) > MAXW:
            chunks.append(cur); cur = []
        cur.append(item)
        if len(cur) >= max_words or re.search(PUNCT, item["t"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    hook = [clean(h.upper()) for h in cfg.get("hook", [])]
    norm = lambda s: re.sub(r"[^A-Z0-9 ]", "", s.upper())
    events, count = [], 0
    for k, ch in enumerate(chunks):
        st, en = ch[0]["s"] - 0.02, ch[-1]["e"] + 0.14
        if k + 1 < len(chunks):
            nxt = chunks[k + 1][0]["s"] - 0.02
            en = nxt - 0.01 if nxt - ch[-1]["e"] < 0.45 else min(en, nxt - 0.01)
        text = " ".join(x["t"] for x in ch)
        if hook and st < 3.3 and norm(text) in norm(" ".join(hook)):
            continue
        s2 = fit(font, text, size)
        tag = f"{{\\fs{s2}}}" if s2 < size else ""
        events.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{tag}{text}"); count += 1
    base = os.path.splitext(fpath)[0]
    def sized(text, s, spacing):
        return fit(ImageFont.truetype(fpath, s), text, s, spacing=spacing)
    if hook:
        s = min(sized(h, 120, 10) for h in hook)
        events.append(f"Dialogue: 1,{ts(0.4)},{ts(3.3)},Hook,,0,0,0,,{{\\fs{s}}}" + "\\N".join(hook))
    end0 = a["duration"]
    for (style, y, s, sp), text in zip((("E1", 780, 96, 14), ("E2", 960, 190, 4), ("E3", 1140, 84, 12)), cfg.get("end_card", [])):
        text = clean(text.upper())
        events.append(f"Dialogue: 1,{ts(end0 + 0.15)},{ts(end0 + END_SECONDS)},{style},,0,0,0,,{{\\pos(540,{y})\\fs{sized(text, s, sp)}}}{text}")
    def style(n, s, colour, sp, outline, align, mv):
        return f"Style: {n},{name},{s},{colour},&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,{sp},0,1,{outline},2,{align},60,60,{mv},1"
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "ScaledBorderAndShadow: yes", "WrapStyle: 2", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            style("Cap", size, colour, 1, 5, 2, 520), style("Hook", 120, "&H00E8F0FF", 10, 5, 8, 300),
            style("E1", 96, "&H00E8F0FF", 14, 4, 5, 0), style("E2", 190, "&H00FFFFFF", 4, 6, 5, 0), style("E3", 84, "&H00E8F0FF", 12, 4, 5, 0),
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    open(bpath(cfg, "captions.ass"), "w", encoding="utf-8").write("\n".join(head + events) + "\n")
    print(f"{count} caption chunks, timing method: {a['method']}, font {name}" + (" (PROVISIONAL)" if name != "Alvaro" else ""))

if __name__ == "__main__":
    main(load(sys.argv[1]))
