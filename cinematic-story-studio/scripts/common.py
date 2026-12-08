"""Shared helpers. Scripts run with `python3 -I`, so each adds its own folder to sys.path."""
import json, os, re, subprocess, sys

BEATS = ["HOOK+PREMISE", "CHARACTER", "INCIDENT", "DEVELOPMENT", "ESCALATION", "CLOSE"]
FPS = 30
END_SECONDS = 2.7
END_FRAMES = 81

def load(path):
    """Read project.json and resolve its relative paths against the project folder."""
    path = os.path.abspath(path)
    if not os.path.exists(path):
        sys.exit("project file not found: " + path)
    base = os.path.dirname(path)
    try:
        cfg = json.load(open(path, encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"project file is not valid JSON ({path}): {e}")
    for k in ("script", "narration", "footage", "plan", "build", "output"):
        if cfg.get(k):
            cfg[k] = os.path.join(base, cfg[k])
    cfg["base"] = base
    cfg.setdefault("build", os.path.join(base, "build"))
    os.makedirs(cfg["build"], exist_ok=True)
    return cfg

PROFILE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "profiles")
# A project written before profiles existed keeps the behaviour it was written for.
LEGACY_PROFILE = "film-recommendation"

def _read_json(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"profile is not valid JSON ({path}): {e}")

def profile(cfg):
    """Rules and style for this video: general.json, then the chosen profile, then project.json overrides.
    `profile` is a name in profiles/ or a path to a .json file, relative to the project folder."""
    name = str(cfg.get("profile") or LEGACY_PROFILE)
    if name.endswith(".json"):
        path = os.path.join(cfg.get("base", "."), name)
    else:
        path = os.path.join(PROFILE_DIR, name + ".json")
    if not os.path.exists(path):
        have = sorted(f[:-5] for f in os.listdir(PROFILE_DIR) if f.endswith(".json"))
        sys.exit(f"profile not found: {name}. Available: {', '.join(have)}, or give a path to your own .json")
    out = _read_json(os.path.join(PROFILE_DIR, "general.json"))
    for layer in (_read_json(path), cfg.get("rules") or {}, {"style": cfg.get("style") or {}}):
        unknown = sorted(set(layer) - set(out))
        if unknown:
            sys.exit("unknown profile setting(s): " + ", ".join(unknown))
        for k, v in layer.items():
            out[k] = dict(out[k], **v) if k == "style" else v
    out["name"] = name
    return out

def require(cfg, *keys):
    """Stop with a readable message instead of a KeyError traceback."""
    missing = [k for k in keys if not cfg.get(k)]
    if missing:
        sys.exit("project.json is missing required field(s): " + ", ".join(missing) +
                 ". Start from assets/project.example.json.")

def subtitles_on(cfg):
    """captions.enabled controls speech subtitles only. Projects without the field keep them."""
    return (cfg.get("captions") or {}).get("enabled", True)

def has_text_layer(cfg, end_card=True):
    """Whether anything is written on screen: subtitles, the opening hook or the end card."""
    return bool(subtitles_on(cfg) or cfg.get("hook") or (end_card and cfg.get("end_card")))

def need_file(path, hint):
    """A skipped step must say which one, not raise FileNotFoundError."""
    if not path or not os.path.exists(path):
        sys.exit(f"missing: {path}\n-> {hint}")

def master_audio(premix, mix, target):
    """Encode to AAC inside the loudness window; measure after encoding because AAC moves the true peak."""
    limit = 0.70
    gain = target - loudness(premix)[0]
    for attempt in range(8):
        run(["ffmpeg", "-v", "error", "-y", "-i", premix, "-af",
             f"volume={gain:.2f}dB,alimiter=limit={limit:.3f}:level=disabled:attack=5:release=60",
             "-ar", "44100", "-c:a", "aac", "-b:a", "128k", mix])
        lufs, peak = loudness(mix)
        if -16.9 <= lufs <= -16.1 and peak < -1.6:
            break
        if peak >= -1.6:
            limit *= 10 ** (-(peak + 2.0) / 20)
        gain += target - lufs
    print(f"mix: {lufs} LUFS, true peak {peak} dBFS after {attempt + 1} pass(es)")

def encode_under_limit(inputs, video_args, output, total, max_mb):
    """Final H.264 encode, lowering the bitrate until the file is under max_mb."""
    rate = min((max_mb - 1.0) * 8 / total - 0.135, 6.0)
    for _ in range(4):
        run(["ffmpeg", "-v", "error", "-y", *inputs, *video_args, "-c:v", "libx264", "-preset", "slow", "-crf", "22",
             "-maxrate", f"{rate:.3f}M", "-bufsize", f"{2 * rate:.3f}M", "-pix_fmt", "yuv420p", "-profile:v", "high",
             "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", "-t", f"{total:.3f}", output])
        mb = os.path.getsize(output) / 1e6
        if mb < max_mb:
            break
        rate *= (max_mb - 1.0) / mb
    return mb

def bpath(cfg, *names):
    return os.path.join(cfg["build"], *names)

def read_beats(path):
    """Returns [(beat_name, text)] in file order. Accepts 'HOOK+PREMISE' or 'HOOK + PREMISE'."""
    if not os.path.exists(path):
        sys.exit("script.txt not found: " + path)
    out, name, buf = [], None, []
    for line in open(path, encoding="utf-8").read().splitlines():
        key = re.sub(r"\s*\+\s*", "+", line.strip().strip("#* ").upper())
        if key in BEATS:
            if name:
                out.append((name, "\n".join(buf).strip()))
            name, buf = key, []
        elif name:
            buf.append(line)
        elif line.strip():
            sys.exit("script.txt: text found before the first beat header: " + line[:60])
    if name:
        out.append((name, "\n".join(buf).strip()))
    if not out:
        sys.exit("script.txt: no beat headers found")
    return out

def words(text):
    """Spoken words; lone punctuation such as a dash is not a word."""
    return [w for w in text.split() if re.search(r"\w", w)]

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit("command failed: " + " ".join(cmd[:6]) + " ...\n" + r.stderr[-1500:])
    return r

def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    return json.loads(r.stdout)

def duration(path):
    return float(probe(path)["format"]["duration"])

def loudness(path):
    """(integrated LUFS, true peak dBFS)"""
    r = run(["ffmpeg", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail).group(1)
    return i, float(p)

def silences(path, noise="-30dB", d=0.12):
    r = run(["ffmpeg", "-nostats", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"])
    s = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    e = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    return list(zip(s, e))

def sheet(images, path, cols=6):
    import cv2, numpy as np
    if not images:
        return
    h, w = images[0].shape[:2]
    images = [cv2.resize(i, (w, h)) for i in images]
    while len(images) % cols:
        images.append(np.zeros_like(images[0]))
    cv2.imwrite(path, np.vstack([np.hstack(images[r:r + cols]) for r in range(0, len(images), cols)]))
