"""Word timing for captions. Default: pocketsphinx forced alignment. --method silence: pause anchors."""
import os, re, sys, json, argparse, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

def display_words(cfg):
    return [(bi, w) for bi, (_, t) in enumerate(read_beats(cfg["script"])) for w in words(t)]

def tokens(disp, cfg):
    subst = {k.lower(): v.lower() for k, v in cfg.get("align_subst", {}).items()}
    toks, owner = [], []
    for i, (_, w) in enumerate(disp):
        clean = re.sub(r"[^a-z0-9' \-]", "", w.lower().replace("\u2019", "'").replace("\u2014", "-"))
        parts = [clean] if clean in subst else [p for p in clean.split("-") if p.strip("'")]
        for p in parts:
            for q in subst.get(p, p).split():
                toks.append(q); owner.append(i)
    return toks, owner

def forced(cfg, disp):
    from pocketsphinx import Decoder, get_model_path
    mp = get_model_path()
    d = Decoder(hmm=os.path.join(mp, "en-us/en-us"), lm=os.path.join(mp, "en-us/en-us.lm.bin"),
                dict=os.path.join(mp, "en-us/cmudict-en-us.dict"))
    toks, owner = tokens(disp, cfg)
    missing = sorted({t for t in toks if d.lookup_word(t) is None})
    if missing:
        sys.exit("words missing from the dictionary: " + ", ".join(missing) +
                 "\nAdd similar-sounding words to align_subst (digits: spell them out), or use --method silence.")
    wav = bpath(cfg, "narr16k.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", cfg["narration"], "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav])
    with wave.open(wav) as f:
        raw = f.readframes(f.getnframes())
    d.set_align_text(" ".join(toks))
    d.start_utt(); d.process_raw(raw, full_utt=True); d.end_utt()
    seg = d.seg()
    segs = [(s.word, s.start_frame / 100, (s.end_frame + 1) / 100) for s in (seg or [])
            if not s.word.startswith(("<", "[", "("))]
    if len(segs) != len(toks):
        sys.exit(f"alignment incomplete ({len(segs)}/{len(toks)}). Check that the mp3 matches the script, or use --method silence.")
    times = {}
    for (_, s, e), o in zip(segs, owner):
        times.setdefault(o, [s, e])[1] = e
    return times

def syllables(w):
    return max(1, len(re.findall(r"[aeiouyáàâãéêíóôõúü]+", w.lower())))

def by_silence(cfg, disp):
    total = duration(cfg["narration"])
    sil = silences(cfg["narration"])
    lead = sil[0][1] if sil and sil[0][0] <= 0.05 else 0.0
    tail = sil[-1][0] if sil and sil[-1][1] >= total - 0.1 else total
    pauses = [(s, e) for s, e in sil if s > lead and e < tail]
    weight = [syllables(w) for _, w in disp]
    bounds = [i for i, (_, w) in enumerate(disp[:-1]) if re.search(r"[.!?:,;\u2026]['\"\u201d]?$", w)]
    cum, acc = [], 0
    for x in weight:
        acc += x; cum.append(acc)
    spoken = tail - lead - sum(e - s for s, e in pauses)
    anchors, k = [], 0
    for s, e in pauses:  # match each pause, in order, to the punctuation boundary expected nearest to it
        before = s - lead - sum(b - a for a, b in pauses if b <= s)
        want = before / max(spoken, 0.1) * acc
        cand = [(abs(cum[i] - want), j, i) for j, i in enumerate(bounds) if j >= k]
        if not cand:
            break
        dist, j, i = min(cand)
        if dist <= max(6, acc * 0.04):
            anchors.append((i, s, e)); k = j + 1
    times, first, start = {}, 0, lead
    for i, s, e in anchors + [(len(disp) - 1, tail, tail)]:
        part, t = sum(weight[first:i + 1]), start
        for j in range(first, i + 1):
            step = (s - start) * weight[j] / part
            times[j] = [max(0, t - 0.06), t + step - 0.06]; t += step
        first, start = i + 1, e
    print(f"silence anchors: {len(anchors)} of {len(pauses)} pauses matched; expected error about 0.3 s")
    return times

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--method", choices=["forced", "silence"])
    a = ap.parse_args(); cfg = load(a.project)
    require(cfg, "script", "narration")
    need_file(cfg["narration"], "the approved narration mp3 is required")
    english = str(cfg.get("language", "en")).lower().startswith("en")
    if a.method is None:
        a.method = "forced" if english else "silence"
        if not english:
            print(f"language {cfg['language']}: forced alignment is English only, using silence anchors (about 0.3 s)")
    elif a.method == "forced" and not english:
        sys.exit(f"forced alignment is English only; this project is {cfg['language']}. Use --method silence.")
    disp = display_words(cfg)
    times = (forced if a.method == "forced" else by_silence)(cfg, disp)
    out = [{"w": w, "beat": bi, "s": round(times[i][0], 3), "e": round(times[i][1], 3)} for i, (bi, w) in enumerate(disp)]
    names = [n for n, _ in read_beats(cfg["script"])]
    beats = [{"name": n, "start": next(x["s"] for x in out if x["beat"] == i),
              "end": [x["e"] for x in out if x["beat"] == i][-1]} for i, n in enumerate(names)]
    total = duration(cfg["narration"])
    json.dump({"method": a.method, "duration": total, "beats": beats, "words": out}, open(bpath(cfg, "align.json"), "w"), indent=1)
    for b in beats:
        print(f"{b['name']:14s} {b['start']:7.2f} - {b['end']:7.2f}")
    sent, s = [], None
    for x in out:
        s = x["s"] if s is None else s; sent.append(x["w"])
        if re.search(r"[.!?]['\"\u201d]?$", x["w"]):
            print(f"  {s:7.2f} {x['e']:7.2f}  {' '.join(sent)}"); sent, s = [], None
    print(f"narration {total:.2f} s, {len(disp)} words, {len(disp) / total:.2f} words/s")

if __name__ == "__main__":
    main()
