"""Delivery gate. Exit code 1 if any check fails."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import cv2

def main(cfg):
    require(cfg, "output")
    out = cfg["output"]
    need_file(out, "run assemble.py (or edit.py render) first")
    need_file(bpath(cfg, "align.json"), "run align.py (or edit.py render) first")
    a = json.load(open(bpath(cfg, "align.json"), encoding="utf-8"))
    edited = a["method"] == "transcript"  # the creator's own video: no narration file, no end card
    info = probe(out)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    narr = a["duration"] if edited else duration(cfg["narration"])
    total = narr if edited else narr + END_SECONDS
    lufs, peak = loudness(out); mb = os.path.getsize(out) / 1e6
    head = open(out, "rb").read(2_000_000)
    checks = [
        ("H.264 video", v["codec_name"] == "h264", v["codec_name"]),
        ("AAC audio", bool(au) and au[0]["codec_name"] == "aac", au[0]["codec_name"] if au else "none"),
        ("1080x1920", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}"),
        ("30 fps", v["r_frame_rate"] == "30/1", v["r_frame_rate"]),
        ("duration = approved cuts" if edited else "duration = narration + 2.7", abs(float(v["duration"]) - total) <= 0.07, f"{float(v['duration']):.2f} vs {total:.2f}"),
        ("audio matches video", bool(au) and abs(float(au[0]["duration"]) - float(v["duration"])) <= 0.1, au[0]["duration"] if au else "none"),
        ("under 180 s", float(v["duration"]) < 180, v["duration"]),
        ("size", mb < cfg.get("max_mb", 30), f"{mb:.1f} MB"),
        ("loudness -17 to -16", -17.05 <= lufs <= -15.95, f"{lufs} LUFS"),
        ("true peak below -1.5", peak < -1.5, f"{peak} dBFS"),
        ("faststart", 0 <= head.find(b"moov") < (head.find(b"mdat") if b"mdat" in head else 10**9), "moov before mdat"),
        ("file name", re.fullmatch(r"\w+_9x16_v\d+\.mp4", os.path.basename(out)) is not None, os.path.basename(out)),
    ]
    r = run(["ffmpeg", "-nostats", "-i", out, "-t", f"{narr:.2f}", "-an", "-vf", "blackdetect=d=0.2:pix_th=0.06", "-f", "null", "-"])
    black = re.findall(r"black_start:([\d.]+)", r.stderr)
    checks.append(("no black stretches", not black, ", ".join(black) or "none"))
    times = sorted({1.5, 3.0, narr - 0.5, total - 0.5, *[b["start"] + 0.6 for b in a["beats"]], *[narr * k / 8 for k in range(1, 8)]})
    cap = cv2.VideoCapture(out); tiles = []
    for t in times:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if ok:
            f = cv2.resize(f, (360, 640)); cv2.putText(f, f"{t:.1f}", (8, 28), 0, 0.8, (0, 255, 255), 2); tiles.append(f)
    sheet(tiles, bpath(cfg, "sheet_qc.jpg"), cols=6)
    first = []
    for k in range(10):
        cap.set(cv2.CAP_PROP_POS_MSEC, k * 500 + 20); ok, f = cap.read()
        if ok:
            f = cv2.resize(f, (216, 384)); cv2.putText(f, f"{k * 0.5:.1f}", (6, 22), 0, 0.6, (0, 255, 255), 2); first.append(f)
    sheet(first, bpath(cfg, "sheet_open.jpg"), cols=5)
    for name, ok, detail in checks:
        print("PASS" if ok else "FAIL", f"{name}: {detail}")
    json.dump([{"check": n, "pass": bool(o), "detail": str(d)} for n, o, d in checks], open(bpath(cfg, "qc.json"), "w"), indent=1)
    print(f"timing method {a['method']}; not checked by ear. Font {(cfg.get('font') or {}).get('name', 'fallback')}. Now look at build/sheet_qc.jpg, and run the mute test on build/sheet_open.jpg.")
    sys.exit(0 if all(o for _, o, _ in checks) else 1)

if __name__ == "__main__":
    main(load(sys.argv[1]))
