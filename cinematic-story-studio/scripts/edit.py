"""Edit the creator's own video, keeping its audio.
  edit.py project.json transcribe [--from file.srt|.vtt|.json]
  edit.py project.json propose      -> edit.json with suggested cuts (approved: false)
  edit.py project.json render       -> only after "approved": true
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import captions, music

FILLERS = {"en": {"um", "uh", "erm", "uhm", "hmm", "mmm"},
           "pt": {"hum", "hmm", "ahn", "hã", "ãh", "éé", "ééé", "mmm"}}  # "um" and "é" are words in Portuguese
PAD = 0.12

def has_audio(path):
    return any(s["codec_type"] == "audio" for s in probe(path)["streams"])

# ---------- transcript ----------
def seconds(stamp):
    parts = stamp.replace(",", ".").split(":")
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(parts)))

def spread(text, s, e):
    """Subtitle files time whole lines: share the line's time over its words by length."""
    ws = words(text)
    total = sum(len(w) for w in ws) or 1
    out, t = [], s
    for w in ws:
        step = (e - s) * len(w) / total
        out.append({"w": w, "s": round(t, 3), "e": round(t + step, 3)}); t += step
    return out

def import_transcript(path):
    need_file(path, "give the path of an .srt, .vtt or .json transcript")
    raw = open(path, encoding="utf-8-sig").read()
    if path.lower().endswith(".json"):
        data = json.loads(raw)
        items = data.get("words") if isinstance(data, dict) else data
        out = []
        for x in items or []:
            if x.get("type", "word") != "word":
                continue
            w = str(x.get("w", x.get("text", x.get("word", "")))).strip()
            if w:
                out.append({"w": w, "s": float(x.get("s", x.get("start"))), "e": float(x.get("e", x.get("end")))})
        return out, "word"
    out = []
    for chunk in re.split(r"\n\s*\n", raw.replace("\r", "")):
        m = re.search(r"([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n(.+)", chunk, re.S)
        if m:
            out += spread(re.sub(r"<[^>]+>", "", m.group(3)).replace("\n", " "), seconds(m.group(1)), seconds(m.group(2)))
    return out, "line"

def whisper(cfg):
    hint = ("Transcribe elsewhere (for example the ElevenLabs transcription tool) and run: "
            "edit.py project.json transcribe --from file.srt|.json")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper is not installed. " + hint)
    try:
        model = WhisperModel(cfg.get("whisper_model", "small"), compute_type="int8")
    except Exception as e:  # the model download can be blocked
        sys.exit(f"could not load the transcription model ({str(e)[:160]}). " + hint)
    lang = str(cfg.get("language", "en")).split("-")[0]
    segments, _ = model.transcribe(cfg["footage"], language=lang, word_timestamps=True)
    return [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
            for seg in segments for w in seg.words if w.word.strip()], "word"

def transcribe(cfg, source):
    ws, precision = import_transcript(source) if source else whisper(cfg)
    if not ws:
        sys.exit("the transcript has no words")
    ws.sort(key=lambda x: x["s"])
    json.dump({"source": os.path.basename(source) if source else "faster-whisper", "precision": precision, "words": ws},
              open(bpath(cfg, "transcript.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{len(ws)} words, {precision}-level timing -> build/transcript.json. Read it and fix wrong words before proposing cuts.")

# ---------- cut proposal ----------
def merge(ranges):
    out = []
    for s, e in sorted(ranges):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out

def propose(cfg):
    need_file(cfg["footage"], "set footage in project.json")
    if not has_audio(cfg["footage"]):
        sys.exit("the video has no audio track: use the narration workflow instead")
    total = duration(cfg["footage"])
    path = bpath(cfg, "transcript.json")
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"words": [], "precision": None}
    ws, max_pause = data["words"], float(cfg.get("max_pause", 0.7))
    removed = []
    # Pauses come from the audio itself, so they are safe even with line-level subtitle timing.
    for s, e in silences(cfg["footage"], noise=cfg.get("silence_db", "-35dB"), d=max_pause):
        a, b = max(0.0, s) + (PAD if s > 0.05 else 0), min(total, e) - (PAD if e < total - 0.05 else 0)
        if b - a > 0.2:
            removed.append({"start": round(a, 2), "end": round(b, 2), "reason": "pause"})
    if data["precision"] == "word":
        fillers = FILLERS.get(str(cfg.get("language", "en")).split("-")[0], set())
        for w in ws:
            if w["w"].lower().strip(".,!?…") in fillers:
                removed.append({"start": w["s"], "end": w["e"], "reason": "filler: " + w["w"]})
    keep, prev = [], 0.0
    for s, e in merge([[r["start"], r["end"]] for r in removed]) + [[total, total]]:
        if s - prev >= 0.2:
            keep.append([round(prev, 2), round(s, 2)])
        prev = e
    if not keep:
        sys.exit("nothing left to keep: lower silence_db (for example -45dB) in project.json")
    plan = {"approved": False, "keep": keep, "removed": sorted(removed, key=lambda r: r["start"]),
            "layout": "C", "cx": 0.5, "inserts": []}
    json.dump(plan, open(os.path.join(cfg["base"], "edit.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    kept = sum(e - s for s, e in keep)
    print(f"original {total:.1f} s -> {kept:.1f} s ({len(keep)} segments)")
    for r in plan["removed"]:
        print(f"  cut {r['start']:7.2f} - {r['end']:7.2f}  {r['reason']}")
    print("Show this to the creator. Edit 'keep' in edit.json as agreed, then set \"approved\": true and run render.")

# ---------- render ----------
def remap(ws, keep):
    """Move word times from the original video to the edited timeline; drop words that were cut."""
    out, offset = [], 0.0
    for s, e in keep:
        for w in ws:
            if s <= (w["s"] + w["e"]) / 2 < e:
                a, b = max(w["s"], s) - s + offset, min(w["e"], e) - s + offset
                out.append({"w": w["w"], "beat": 0, "s": round(a, 3), "e": round(b, 3)})
        offset += e - s
    return out

def frame_filter(layout, cx):
    if layout == "C":  # cover the 9:16 frame, window centred on cx
        return (f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop=1080:1920:x='max(0,min(iw-1080,{cx}*iw-540))'")
    return ("split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,"
            "eq=brightness=-0.14[bg];[b]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[fg];"
            "[bg][fg]overlay=(W-w)/2:(H-h)/2")

def render(cfg):
    spec = os.path.join(cfg["base"], "edit.json")
    need_file(spec, "run 'edit.py project.json propose' first")
    plan = json.load(open(spec, encoding="utf-8"))
    if plan.get("approved") is not True:
        sys.exit('edit.json is not approved: show the cuts to the creator, then set "approved": true')
    total = duration(cfg["footage"])
    keep, prev = plan.get("keep") or [], 0.0
    for s, e in keep:
        if not (prev <= s < e <= total + 0.05):
            sys.exit(f"edit.json: 'keep' ranges must be in order, not overlap and stay inside the video: [{s}, {e}]")
        prev = e
    if not keep:
        sys.exit("edit.json: 'keep' is empty")
    layout, cx = plan.get("layout", "C"), float(plan.get("cx", 0.5))
    if layout not in ("C", "F"):
        sys.exit("edit.json: layout must be C (fill the frame) or F (whole picture over blur)")
    # Each segment: exact frame count, audio padded or trimmed to the same length, so cuts do not drift.
    os.makedirs(bpath(cfg, "segments"), exist_ok=True)
    files, frames = [], []
    for i, (s, e) in enumerate(keep):
        n = max(1, round((e - s) * FPS)); td = n / FPS
        out = bpath(cfg, "segments", f"{i:03d}.mkv")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.3f}", "-i", cfg["footage"], "-filter_complex",
             f"[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,{frame_filter(layout, cx)},setsar=1,format=yuv420p[v];"
             f"[0:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{td:.6f},"
             f"afade=t=in:d=0.015,afade=t=out:st={max(0, td - 0.015):.6f}:d=0.015[a]",
             "-map", "[v]", "-map", "[a]", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
             "-c:a", "pcm_s16le", out])
        files.append(out); frames.append(n)
    length = sum(frames) / FPS
    if length >= 180:
        sys.exit(f"the edit is {length:.0f} s: it must stay under 180 s. Remove more from 'keep'.")
    listing = bpath(cfg, "segments.txt")
    open(listing, "w").write("".join("file '%s'\n" % f.replace("'", "'\\''") for f in files))
    joined = bpath(cfg, "joined.mkv")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", joined])
    # Captions from the speech itself, on the new timeline.
    tpath = bpath(cfg, "transcript.json")
    ws = remap(json.load(open(tpath, encoding="utf-8"))["words"], keep) if os.path.exists(tpath) else []
    json.dump({"method": "transcript", "duration": length, "words": ws,
               "beats": [{"name": "HOOK+PREMISE", "start": 0.0, "end": length}]},
              open(bpath(cfg, "align.json"), "w", encoding="utf-8"), ensure_ascii=False)
    captions_enabled = subtitles_on(cfg)
    text_layer = has_text_layer(cfg, end_card=False)  # edited videos have no end card
    if text_layer:
        captions.main(dict(cfg, end_card=[]))
    if not captions_enabled:
        print("Subtitles disabled for this project; no speech subtitles will be burned in.")
    elif not ws:
        print("WARN no transcript: the video has no speech captions")
    premix = bpath(cfg, "premix.wav")
    if cfg.get("edit_music"):
        music.main(cfg)
        run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-i", bpath(cfg, "music.wav"), "-filter_complex",
             "[0:a]aformat=sample_fmts=fltp,asplit=2[n1][n2];[1:a]volume=0.4,aformat=sample_fmts=fltp[m];"
             "[m][n1]sidechaincompress=threshold=0.02:ratio=9:attack=15:release=450[d];[n2][d]amix=inputs=2:normalize=0[a]",
             "-map", "[a]", "-t", f"{length:.3f}", "-c:a", "pcm_f32le", premix])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", joined, "-vn", "-c:a", "pcm_f32le", premix])
    mix = bpath(cfg, "mix.m4a")
    master_audio(premix, mix, cfg.get("target_lufs", -16.5))
    # Motion graphics inserts cover the picture while the original audio carries on.
    inputs, chain, last = ["-i", joined, "-i", mix], [], "0:v"
    for k, ins in enumerate(plan.get("inserts") or []):
        clip = bpath(cfg, "motion", str(ins.get("id")) + ".mp4")
        need_file(clip, "run motion.py and check the insert id in edit.json")
        at = float(ins["at"])
        if not 0 <= at < length:
            sys.exit(f"edit.json: insert at {at} s is outside the {length:.1f} s edit")
        inputs += ["-i", clip]
        chain.append(f"[{k + 2}:v]setpts=PTS-STARTPTS+{at}/TB[m{k}]")
        chain.append(f"[{last}][m{k}]overlay=eof_action=pass:enable='gte(t,{at})'[o{k}]")
        last = f"o{k}"
    esc = lambda p: p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    if text_layer:
        fpath, _ = captions.resolve_font(cfg.get("font") or {})
        chain.append(f"[{last}]ass=filename='{esc(bpath(cfg, 'captions.ass'))}':fontsdir='{esc(os.path.dirname(fpath))}'[v]")
        last = "v"
    # A filter output label needs brackets in -map; the untouched input stream must not have them.
    output_opts = ["-filter_complex", ";".join(chain), "-map", f"[{last}]"] if chain else ["-map", "0:v"]
    encode_under_limit(inputs, output_opts + ["-map", "1:a"], cfg["output"], length, cfg.get("max_mb", 30))
    note = "check lip sync and captions by ear" if captions_enabled else "subtitles disabled"
    print(f"{cfg['output']}: {length:.2f} s from {total:.2f} s. Run qc.py next; {note}.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project"); ap.add_argument("step", choices=["transcribe", "propose", "render"])
    ap.add_argument("--from", dest="source")
    a = ap.parse_args()
    cfg = load(a.project)
    require(cfg, "footage")
    if a.source:
        a.source = os.path.abspath(a.source)
    if a.step == "transcribe":
        transcribe(cfg, a.source)
    elif a.step == "propose":
        propose(cfg)
    else:
        require(cfg, "output")
        cfg.setdefault("font", {})
        render(cfg)

if __name__ == "__main__":
    main()
