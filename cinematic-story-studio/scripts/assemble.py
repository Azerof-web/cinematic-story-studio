"""End card, concat, ducked mix with measured loudness correction, final encode under the size limit."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

def esc(p):
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")

def main(cfg):
    jobs = json.load(open(bpath(cfg, "jobs.json")))
    narr = duration(cfg["narration"]); total = narr + END_SECONDS
    src = bpath(cfg, "src_h264.mp4")
    px, py, pw, ph = jobs[0]["pic"]
    still = bpath(cfg, "endframe.png")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(cfg.get("end_frame_t", 1.0)), "-i", src, "-vf", f"crop={pw}:{ph}:{px}:{py}", "-frames:v", "1", still])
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
    target = cfg.get("target_lufs", -16.5); limit = 0.70
    mix = bpath(cfg, "mix.m4a")
    gain = target - loudness(premix)[0]
    for attempt in range(8):  # measure after AAC, because encoding moves the true peak
        run(["ffmpeg", "-v", "error", "-y", "-i", premix, "-af",
             f"volume={gain:.2f}dB,alimiter=limit={limit:.3f}:level=disabled:attack=5:release=60", "-ar", "44100", "-c:a", "aac", "-b:a", "128k", mix])
        lufs, peak = loudness(mix)
        if -16.9 <= lufs <= -16.1 and peak < -1.6:
            break
        if peak >= -1.6:
            limit *= 10 ** (-(peak + 2.0) / 20)
        gain += target - lufs
    print(f"mix: {lufs} LUFS, true peak {peak} dBFS after {attempt + 1} pass(es)")
    max_mb = cfg.get("max_mb", 30)
    rate = (max_mb - 1.0) * 8 / total - 0.135
    rate = min(rate, 6.0)
    for attempt in range(4):
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", mix, "-vf",
             f"ass=filename='{esc(bpath(cfg, 'captions.ass'))}':fontsdir='{esc(os.path.dirname(cfg['font']['file']))}'",
             "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-maxrate", f"{rate:.3f}M",
             "-bufsize", f"{2 * rate:.3f}M", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "copy",
             "-movflags", "+faststart", "-t", f"{total:.3f}", cfg["output"]])
        mb = os.path.getsize(cfg["output"]) / 1e6
        if mb < max_mb:
            break
        rate *= (max_mb - 1.0) / mb
    print(f"{cfg['output']}: {mb:.1f} MB, expected {total:.2f} s. Run qc.py next.")

if __name__ == "__main__":
    main(load(sys.argv[1]))
