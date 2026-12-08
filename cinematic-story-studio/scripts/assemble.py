"""End card, concat, ducked mix with measured loudness correction, final encode under the size limit."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from captions import resolve_font

def esc(p):
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")

def main(cfg):
    require(cfg, "narration", "output")
    text_layer = has_text_layer(cfg)
    need_file(bpath(cfg, "jobs.json"), "run render.py first, and fix any problem it reports")
    jobs = json.load(open(bpath(cfg, "jobs.json")))
    for j in jobs:
        need_file(bpath(cfg, "shots", f"{j['i']:03d}.mp4"), "run render.py first, and fix any problem it reports")
    if text_layer:
        need_file(bpath(cfg, "captions.ass"), "run captions.py first (it also draws the hook and end card)")
    need_file(bpath(cfg, "music.wav"), "run music.py first")
    narr = duration(cfg["narration"]); total = narr + END_SECONDS
    src = bpath(cfg, "src_h264.mp4")
    px, py, pw, ph = jobs[0]["pic"]
    still = bpath(cfg, "endframe.png")
    if os.path.exists(src) and cfg.get("footage"):
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(cfg.get("end_frame_t", 1.0)), "-i", src, "-vf", f"crop={pw}:{ph}:{px}:{py}", "-frames:v", "1", still])
    else:  # motion graphics only: the end card sits on the last frame of the last scene
        run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.2", "-i", bpath(cfg, "shots", f"{jobs[-1]['i']:03d}.mp4"), "-frames:v", "1", still])
    end = bpath(cfg, "end.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", still, "-vf",
         "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:3,eq=brightness=-0.30:saturation=0.8,setsar=1,format=yuv420p",
         "-frames:v", str(END_FRAMES), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "30", end])
    listing = bpath(cfg, "concat.txt")
    files = [bpath(cfg, "shots", f"{j['i']:03d}.mp4") for j in jobs] + [end]
    open(listing, "w").write("".join("file '%s'\n" % f.replace("'", "'\\''") for f in files))
    raw = bpath(cfg, "video_raw.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", raw])
    premix = bpath(cfg, "premix.wav")
    fmt = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
    run(["ffmpeg", "-v", "error", "-y", "-i", cfg["narration"], "-i", bpath(cfg, "music.wav"), "-filter_complex",
         f"[1:a]volume=0.55,{fmt}[m];[0:a]{fmt},apad=whole_dur={total:.3f},asplit=2[n1][n2];"
         "[m][n1]sidechaincompress=threshold=0.02:ratio=9:attack=15:release=450[d];[n2][d]amix=inputs=2:weights='1 1':normalize=0[a]",
         "-map", "[a]", "-t", f"{total:.3f}", "-c:a", "pcm_f32le", premix])
    mix = bpath(cfg, "mix.m4a")
    master_audio(premix, mix, cfg.get("target_lufs", -16.5))
    video_opts = []
    if text_layer:
        fpath, _ = resolve_font(cfg.get("font") or {})
        video_opts = ["-vf", f"ass=filename='{esc(bpath(cfg, 'captions.ass'))}':fontsdir='{esc(os.path.dirname(fpath))}'"]
    mb = encode_under_limit(["-i", raw, "-i", mix], video_opts + ["-map", "0:v", "-map", "1:a"],
                            cfg["output"], total, cfg.get("max_mb", 30))
    print(f"{cfg['output']}: {mb:.1f} MB, expected {total:.2f} s. Run qc.py next.")

if __name__ == "__main__":
    main(load(sys.argv[1]))
