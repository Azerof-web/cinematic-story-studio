"""Working copy, picture area, scene cuts, contact sheets and footage budget."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import cv2

def main(cfg):
    src = bpath(cfg, "src_h264.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", cfg["footage"], "-an", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "14", "-g", "6", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-pix_fmt", "yuv420p", src])
    dur = duration(src)
    st = [s for s in probe(src)["streams"] if s["codec_type"] == "video"][0]
    W, H = st["width"], st["height"]
    boxes = []
    for k in (0.15, 0.3, 0.5, 0.7, 0.85):
        r = run(["ffmpeg", "-nostats", "-ss", f"{dur * k:.2f}", "-i", src, "-t", "2", "-vf",
                 "cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"])
        m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r.stderr)
        if m:
            w, h, x, y = map(int, m[-1])
            if w > W * 0.5 and h > H * 0.4:
                boxes.append((x, y, x + w, y + h))
    if boxes:  # union: a dark sample must not shrink the picture
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        pic = [x0, y0, x1 - x0, y1 - y0]
    else:
        pic = [0, 0, W, H]
    pic = cfg.get("picture") or pic
    thr = cfg.get("scene_threshold", 0.35)
    r = run(["ffmpeg", "-nostats", "-i", src, "-vf", f"select='gt(scene,{thr})',showinfo", "-f", "null", "-"])
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    edges = [0.0] + cuts + [dur]
    shots = [{"id": i, "start": round(a, 3), "end": round(b, 3)}
             for i, (a, b) in enumerate(zip(edges, edges[1:])) if b - a >= 0.35]
    cap = cv2.VideoCapture(src)
    x, y, w, h = pic
    tiles = []
    for s in shots:
        for t in (s["start"] + 0.05, (s["start"] + s["end"]) / 2, s["end"] - 0.08):
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, f = cap.read()
            if not ok:
                continue
            f = cv2.resize(f[y:y + h, x:x + w], (320, max(2, int(320 * h / w))))
            cv2.putText(f, f"{s['id']} {t:.2f}", (6, 22), 0, 0.6, (0, 255, 255), 2)
            tiles.append(f)
    for old in os.listdir(cfg["build"]):
        if old.startswith("sheet_src_"):
            os.remove(bpath(cfg, old))
    for p in range(0, len(tiles), 36):
        sheet(tiles[p:p + 36], bpath(cfg, f"sheet_src_{p // 36 + 1:02d}.jpg"), cols=3)
    info = {"duration": dur, "size": [W, H], "picture": pic, "cuts": len(cuts), "shots": shots}
    json.dump(info, open(bpath(cfg, "footage.json"), "w"), indent=1)
    print(f"{W}x{H}, picture {pic}, {len(cuts)} cuts at {thr}, {len(shots)} shots of 0.35 s or more")
    if cfg.get("narration") and os.path.exists(cfg["narration"]):
        need = duration(cfg["narration"])
        have = sum(s["end"] - s["start"] for s in shots)
        print(f"budget upper bound: {have:.1f} s of footage for {need:.1f} s of narration (ratio {have / need:.2f}).")
        print("Subtract everything you exclude on the sheets before judging; below 0.8 plan a remedy and tell the creator.")

if __name__ == "__main__":
    main(load(sys.argv[1]))
