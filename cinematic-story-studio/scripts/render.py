"""One mp4 per planned shot, exact frame counts. --preview draws the crop boxes with a percent grid."""
import os, sys, json, argparse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import cv2, numpy as np

ev = lambda v: int(v) // 2 * 2

def frame(cap, t, pic):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    x, y, w, h = pic
    return f[y:y + h, x:x + w] if ok else np.zeros((h, w, 3), np.uint8)

SAL_AVAILABLE = hasattr(cv2, "saliency")

def saliency_x(img):
    if not SAL_AVAILABLE:
        return 0.5  # opencv-contrib absent: centre of frame; every AUTO shot needs a human look
    sal = cv2.saliency.StaticSaliencySpectralResidual_create()
    ok, m = sal.computeSaliency(cv2.resize(img, (214, 120)))
    xs = (np.arange(214) + 0.5) / 214
    col = m.sum(axis=0) * np.exp(-((xs - 0.5) ** 2) / (2 * 0.3 ** 2))
    return float(xs[int(np.argmax(np.convolve(col, np.ones(9) / 9, "same")))])

def make_jobs(cfg):
    require(cfg, "plan", "narration")
    need_file(cfg["plan"], "write plan.json (copy assets/plan.example.json)")
    need_file(cfg["narration"], "the approved narration mp3 is required")
    plan = json.load(open(cfg["plan"]))
    if any("motion" not in p for p in plan):
        need_file(bpath(cfg, "footage.json"), "run analyze_footage.py first")
        info = json.load(open(bpath(cfg, "footage.json")))
        pic = cfg.get("picture") or info["picture"]
    else:
        info, pic = None, [0, 0, 1080, 1920]
    narr = duration(cfg["narration"])
    problems, used, prev = [], [], 0.0
    for i, p in enumerate(plan):
        if "motion" in p:
            need_file(bpath(cfg, "motion", p["motion"] + ".mp4"), f"shot {i}: run motion.py and check the scene id")
            if p["end"] <= prev:
                problems.append(f"shot {i}: 'end' must increase")
            prev = p["end"]
            continue
        a, b = p["src"]
        if not (0 <= a < b <= info["duration"] + 0.05):
            problems.append(f"shot {i}: source range outside the footage")
        if p["end"] <= prev:
            problems.append(f"shot {i}: 'end' must increase")
        if p["layout"] not in ("C", "M", "F"):
            problems.append(f"shot {i}: layout must be C, M or F")
        for j, c, d in used:
            if min(b, d) - max(a, c) > 0.05 and not p.get("reuse_ok"):
                problems.append(f"shot {i} reuses footage of shot {j}")
        used.append((i, a, b)); prev = p["end"]
    if abs(prev - narr) > 0.1:
        problems.append(f"plan ends at {prev:.2f} s but the narration lasts {narr:.2f} s")
    if problems:
        sys.exit("\n".join(problems))
    if "motion" not in plan[0] and plan[0].get("cx") is None:
        print("WARN opening shot has no hand-set cx: it carries the promise (openings.md)")
    if plan[0]["end"] > 4:
        print("WARN opening shot holds over 4 s: show change early")
    cap = cv2.VideoCapture(bpath(cfg, "src_h264.mp4"))
    jobs, prev = [], 0.0
    for i, p in enumerate(plan):
        end = narr if i == len(plan) - 1 else p["end"]
        n = round(end * FPS) - round(prev * FPS); prev = end
        if "motion" in p:
            jobs.append({"i": i, "n": n, "motion": p["motion"], "label": p.get("label", ""), "pic": pic})
            continue
        a, b = p["src"]
        samples = [frame(cap, a + (b - a) * k, pic) for k in (0.15, 0.5, 0.85)]
        luma = float(np.mean([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).mean() for f in samples]))
        cx = p.get("cx")
        auto = cx is None
        if auto:
            cx = float(np.median([saliency_x(f) for f in samples]))
        cx = cx if isinstance(cx, list) else [cx, cx]
        gamma = p.get("gamma") or (1.0 if luma >= 45 else min(1.8, 1 + (45 - luma) / 40))
        jobs.append({"i": i, "a": a, "sd": b - a, "n": n, "layout": p["layout"], "cx": cx, "auto": auto,
                     "crop_h": p.get("crop_h", 1.0), "gamma": gamma, "label": p.get("label", ""), "pic": pic})
    return jobs

def geometry(j):
    """crop width and height in picture pixels"""
    _, _, pw, ph = j["pic"]
    h = ev(ph * j["crop_h"])
    if j["layout"] == "C":
        return min(ev(h * 9 / 16), ev(pw)), h
    if j["layout"] == "M":
        s = min(h, ev(pw)); return s, s
    return ev(pw), h

def xexpr(j, w, td):
    _, _, pw, _ = j["pic"]
    x0, x1 = (max(0, min(pw - w, c * pw - w / 2)) for c in j["cx"])
    return f"'{x0:.1f}+({x1 - x0:.1f})*min(t/{td:.4f},1)'"

def build(cfg, j):
    out = bpath(cfg, "shots", f"{j['i']:03d}.mp4")
    if "motion" in j:  # hold the last frame if the scene is shorter than its slot
        run(["ffmpeg", "-v", "error", "-y", "-i", bpath(cfg, "motion", j["motion"] + ".mp4"), "-vf",
             f"tpad=stop_mode=clone:stop_duration={j['n'] / FPS:.3f},setsar=1,format=yuv420p", "-frames:v", str(j["n"]),
             "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", "-an", out])
        got = int(cv2.VideoCapture(out).get(cv2.CAP_PROP_FRAME_COUNT))
        return None if got == j["n"] else f"shot {j['i']}: {got} frames, planned {j['n']}"
    px, py, pw, ph = j["pic"]
    td = j["n"] / FPS
    stretch = min(td / j["sd"], 1 / cfg.get("min_speed", 0.5))
    moving = j["sd"] * stretch
    t = f"setpts=(PTS-STARTPTS)*{stretch:.6f}"
    t += f",minterpolate=fps={FPS}:mi_mode=blend" if stretch > 1.053 else f",fps={FPS}"
    t += f",tpad=stop_mode=clone:stop_duration={max(0.0, td - moving) + 0.6:.2f}"
    if j["gamma"] > 1.01:
        t += f",eq=gamma={j['gamma']:.2f}"
    t += f",crop={pw}:{ph}:{px}:{py}"
    w, h = geometry(j)
    x = xexpr(j, w, td)
    if j["layout"] == "C":
        # scale to cover 1080x1920 (a shorter crop_h keeps the same 9:16 shape), then push in
        z = f"(1+0.07*t/{td:.4f})"
        fc = (f"[0:v]{t},crop={w}:{h}:{x}:0,scale=w='trunc(1080*{z}/2)*2':h='trunc(max(1920,1080*{h}/{w})*{z}/2)*2':"
              f"eval=frame:flags=lanczos,crop=1080:1920,unsharp=5:5:0.7,setsar=1,format=yuv420p[v]")
    else:
        mid = sum(j["cx"]) / 2
        bg = (f"[a]scale=1080:1920:force_original_aspect_ratio=increase:flags=bilinear,"
              f"crop=1080:1920:x='max(0,min(iw-1080,{mid:.4f}*iw-540))',boxblur=28:3,eq=brightness=-0.14:saturation=0.85[bg]")
        if j["layout"] == "M":
            z = f"(1+0.05*t/{td:.4f})"
            fg = (f"[b]crop={w}:{h}:{x}:0,scale=w='trunc(1080*{z}/2)*2':h='trunc(1080*{z}/2)*2':eval=frame:flags=lanczos,"
                  f"crop=1080:1080,unsharp=5:5:0.6[fg]")
        else:
            fg = f"[b]crop={w}:{h}:0:0,scale=1080:{ev(1080 * h / w)}:flags=lanczos,unsharp=5:5:0.6[fg]"
        fc = f"[0:v]{t},split[a][b];{bg};{fg};[bg][fg]overlay=0:(H-h)/2,setsar=1,format=yuv420p[v]"
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{j['a']:.3f}", "-t", f"{j['sd']:.3f}", "-i", bpath(cfg, "src_h264.mp4"),
         "-filter_complex", fc, "-map", "[v]", "-frames:v", str(j["n"]), "-r", str(FPS), "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "17", "-g", "30", "-threads", "2", "-an", out])
    got = int(cv2.VideoCapture(out).get(cv2.CAP_PROP_FRAME_COUNT))
    return None if got == j["n"] else f"shot {j['i']}: {got} frames, planned {j['n']}"

def preview(cfg, jobs):
    cap = cv2.VideoCapture(bpath(cfg, "src_h264.mp4")); tiles = []
    for j in jobs:
        if "motion" in j:
            continue
        f = frame(cap, j["a"] + j["sd"] / 2, j["pic"]).copy()
        ph, pw = f.shape[:2]
        f = cv2.resize(f, (640, max(2, int(640 * ph / pw))))
        H = f.shape[0]
        for k in range(1, 8):
            cv2.line(f, (k * 80, 0), (k * 80, H), (0, 0, 255), 1)
        w, h = geometry(j)
        bw = 640 * w / pw
        bx = max(0, min(640 - bw, sum(j["cx"]) / 2 * 640 - bw / 2))
        cv2.rectangle(f, (int(bx), 0), (int(bx + bw) - 1, int(H * h / ph) - 1), (0, 255, 255), 2)
        cv2.putText(f, f"{j['i']} {j['layout']}{' AUTO' if j['auto'] else ''}", (6, 22), 0, 0.6, (0, 255, 255), 2)
        tiles.append(f)
    for p in range(0, len(tiles), 24):
        sheet(tiles[p:p + 24], bpath(cfg, f"sheet_crop_{p // 24 + 1:02d}.jpg"), cols=3)
    print("crop preview written; check every AUTO shot and set cx (fraction of picture width) where wrong")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("ids", nargs="*", type=int)
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args(); cfg = load(a.project)
    jobs = make_jobs(cfg)
    json.dump(jobs, open(bpath(cfg, "jobs.json"), "w"), indent=1)
    if not SAL_AVAILABLE:
        print("WARN cv2.saliency is not available (install opencv-contrib-python-headless): "
              "every AUTO cx falls back to the centre of the frame. Set cx by hand on each shot.")
    if a.preview:
        return preview(cfg, jobs)
    os.makedirs(bpath(cfg, "shots"), exist_ok=True)
    if not a.ids:
        for f in os.listdir(bpath(cfg, "shots")):
            os.remove(bpath(cfg, "shots", f))
    with ThreadPoolExecutor(4) as ex:
        bad = [r for r in ex.map(lambda j: build(cfg, j), [j for j in jobs if not a.ids or j["i"] in a.ids]) if r]
    if bad:
        sys.exit("\n".join(bad))
    tiles = []
    for j in jobs:
        c = cv2.VideoCapture(bpath(cfg, "shots", f"{j['i']:03d}.mp4"))
        n = int(c.get(cv2.CAP_PROP_FRAME_COUNT))
        for k in (1, n // 2, n - 2):
            c.set(cv2.CAP_PROP_POS_FRAMES, max(0, k)); ok, f = c.read()
            if ok:
                f = cv2.resize(f, (216, 384)); cv2.putText(f, str(j["i"]), (6, 24), 0, 0.7, (0, 255, 255), 2); tiles.append(f)
    for old in os.listdir(cfg["build"]):
        if old.startswith("sheet_render_"):
            os.remove(bpath(cfg, old))
    for p in range(0, len(tiles), 36):
        sheet(tiles[p:p + 36], bpath(cfg, f"sheet_render_{p // 36 + 1:02d}.jpg"), cols=6)
    slow = [(j["i"], round(j["sd"] / (j["n"] / FPS), 2)) for j in jobs if "motion" not in j and j["sd"] / (j["n"] / FPS) < 0.55]
    print(f"{len(jobs)} shots, frame counts verified. Below 0.55x (disclose or replace): {slow or 'none'}")
    print("Now look at build/sheet_render_*.jpg (first, middle, last frame of every shot).")

if __name__ == "__main__":
    main()
