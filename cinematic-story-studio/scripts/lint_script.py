"""Script gate: structure, title-last, banned phrases, length, curiosity checks. Writes tts.txt (the exact text to generate)."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

BANNED = ["in this video", "like and subscribe", "spoiler alert", "you won't believe", "mind-blowing",
          "masterpiece", "hey guys", "welcome back", "here we see", "as we see", "in this scene", "on screen",
          "in summary", "to sum up", "the film is about", "the series is about", "the story begins when",
          "o filme é sobre", "a série é sobre", "em resumo", "a história começa quando"]
# Turn words that carry conflict (storytelling.md §2 step 5). PT-BR equivalents included.
TURN_WORDS = ["but", "yet", "however", "mas", "contudo", "porém", "no entanto"]
WPS_BY_LANG = {"en": 2.9, "pt-BR": 3.2, "pt": 3.2}

# Titles that are ordinary words too ("It", "Her", "Up", "Dark"). No automatic check can tell the title from
# the word, so these are reported for a human look instead of blocking the script.
COMMON_TITLE_WORDS = {"it", "her", "him", "his", "us", "up", "on", "out", "no", "yes", "the", "a", "an",
                      "god", "king", "life", "love", "heat", "gold", "rock", "star", "war", "dog", "cat",
                      "man", "men", "woman", "earth", "moon", "sun", "sea", "air", "ice", "fire", "water",
                      "road", "home", "baby", "mama", "papa", "gone", "lost", "alone", "away", "back", "down",
                      "over", "under", "truth", "lies", "game", "games", "last", "one", "two", "ten", "nine",
                      "five", "four", "zero", "first", "good", "bad", "best", "worst", "new", "old", "young",
                      "night", "day", "days", "dawn", "dusk", "dark", "light", "red", "blue", "green",
                      "black", "white", "pink", "grey", "gray"}

def has(term, text):
    return re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", text.lower()) is not None

def is_common_title(term):
    """True for a title that is also an ordinary word: 'It', 'Her', 'Up', 'Dark'."""
    return " " not in term and term.lower() in COMMON_TITLE_WORDS

def named_in_text(body):
    """Proper nouns a reader would take for character names: capitalised, not sentence-initial."""
    out = set()
    for s in re.split(r"(?<=[.!?])\s+", body):
        toks = re.findall(r"[A-Za-z][A-Za-z'\-]*", s)
        for t in toks[1:]:  # the first token's capital is forced by the sentence start
            if len(t) >= 3 and t[0].isupper() and not t.isupper():
                out.add(t)
    return out

def lint(cfg):
    require(cfg, "script")
    beats = read_beats(cfg["script"])
    names = [n for n, _ in beats]
    body = "\n\n".join(t for _, t in beats)
    fails, warns = [], []
    rules = profile(cfg)
    formats = rules["formats"]
    if names != BEATS:
        fails.append("beats must be exactly, in order: " + ", ".join(BEATS))
    if any(not t for _, t in beats):
        fails.append("a beat is empty")
    # Title-last: work_title is the work's name; reveal_terms is the list of names that must not appear early.
    terms = [str(t).strip() for t in cfg.get("reveal_terms", []) if str(t).strip()]
    title = str(cfg.get("work_title") or "").strip()
    if not rules["title_last"]:
        title, terms = "", []
    elif not title and terms:
        title = terms[0]
        warns.append("work_title is not set: using reveal_terms[0] as the work title. Set work_title in "
                     "project.json so the order of reveal_terms does not change the check.")
    if rules["title_last"] and not title:
        fails.append("work_title is empty: title-last cannot be checked")
    close = " ".join(t for n, t in beats if n == "CLOSE")
    early = [("beat " + n, t) for n, t in beats if n != "CLOSE"]
    early += [("hook text", " ".join(cfg.get("hook", []))), ("video title", cfg.get("video_title", ""))]
    for t in terms:
        soft = is_common_title(t)
        for where, text in early:
            if has(t, text):
                msg = f"title-last: '{t}' appears in {where}"
                if soft:
                    warns.append(msg + " (common word: check by eye)")
                else:
                    fails.append(msg)
    if title and not has(title, close):
        msg = f"title-last: the work title '{title}' is never revealed in CLOSE"
        (warns if is_common_title(title) else fails).append(msg)
    allowed = {p.lower() for p in rules["allow_phrases"]}
    for b in [p for p in BANNED if p not in allowed] + rules["banned_phrases"]:
        if has(b, body):
            fails.append("banned phrase: " + b)
    if "\u00d7" in " ".join(cfg.get("hook", [])) + body:
        fails.append("use the letter X, not the multiplication sign")
    if len(cfg.get("hook", [])) > 2:
        fails.append("hook text: at most two lines")
    max_names = rules["max_names"]
    if max_names and len(cfg.get("characters", [])) > max_names:
        fails.append(f"more than {max_names} named characters listed ({len(cfg['characters'])})")
    # Curiosity sheet (templates.md): warn, do not fail, so old projects still lint.
    curious = rules["curiosity"]
    for field in ("one_idea", "central_question", "last_line") if curious else ():
        if not str(cfg.get(field, "")).strip():
            warns.append(f"curiosity sheet: '{field}' is empty in project.json (storytelling.md §2)")
    last_line = str(cfg.get("last_line", "")).strip()
    if curious and last_line and last_line.rstrip(".!?") not in close:
        warns.append("curiosity sheet: last_line (written first) does not appear in CLOSE")
    # Pace depends on narration language (SKILL.md Defaults).
    lang = str(cfg.get("language", "en"))
    if lang not in WPS_BY_LANG:
        warns.append(f"language '{lang}' is not known; using 2.9 words/s")
    wps = float(cfg.get("words_per_second") or WPS_BY_LANG.get(lang, 2.9))
    n = len(words(body))
    total = n / wps + END_SECONDS
    if total >= 180:
        fails.append(f"estimated {total:.0f} s: Shorts must stay under 180 s")
    elif total > 172:
        warns.append(f"estimated {total:.0f} s leaves little margin under 180 s")
    # Duration: an explicit target_seconds wins over the profile's named format bands.
    fmt = str(cfg.get("format", "")).strip().lower()
    target = cfg.get("target_seconds")
    bands = ", ".join(f"{k} {lo}-{hi}" for k, (lo, hi) in formats.items())
    if target:
        lo, hi = target
        if not (lo - 1 <= total <= hi + 1):
            warns.append(f"target_seconds expects {lo}-{hi} s; this script is {total:.1f} s")
    elif fmt and fmt not in formats:
        warns.append(f"format '{fmt}' is not one of: " + ", ".join(formats))
    elif fmt:
        lo, hi = formats[fmt]
        if not (lo - 1 <= total <= hi + 1):
            warns.append(f"format '{fmt}' expects {lo}-{hi} s; this script is {total:.1f} s")
    elif not any(lo <= total <= hi for lo, hi in formats.values()):
        warns.append(f"estimated {total:.0f} s fits no format band ({bands}). Set format or target_seconds in project.json.")
    # Beat shares, only when the profile defines them.
    shares = rules["beat_share"] or {}
    for name, text in beats:
        if name in shares:
            pct = 100 * len(words(text)) / max(n, 1)
            lo, hi, tol = shares[name]
            if max(lo - pct, pct - hi, 0) > tol:
                warns.append(f"beat share: {name} is {pct:.0f}% of the script (target {lo}-{hi}%)")
    # Named characters counted from the text, not from the JSON list.
    named = named_in_text(body)
    if max_names and len(named) > max_names:
        warns.append(f"beat characters: {len(named)} capitalised names in the text "
                     f"({', '.join(sorted(named)[:8])}) - at most {max_names}")
    # Curiosity checks (all WARN: judgement still belongs to the writer).
    if curious and "?" not in body:
        warns.append("curiosity: no explicit question in the script - the central question should be asked aloud (storytelling.md §2)")
    for name, text in beats:
        if curious and name in ("DEVELOPMENT", "ESCALATION") and not any(has(w, text) for w in TURN_WORDS):
            warns.append(f"curiosity: {name} has no turn word (but/yet/however/mas) - add a turn or the tension is flat")
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
    chain = [s for s in sentences if re.match(r"(?i)(then|after that|next|first|depois|primeiro|então|em seguida|mais tarde|no dia seguinte)\b", s)]
    if rules["chronology_check"] and len(chain) >= 2:
        warns.append(f"curiosity: {len(chain)} sentences start a chronological chain (then/after that/...) - rewrite as cause and effect, not a timeline")
    if body.count("!") > max(4, n // 60):
        warns.append("many '!': emphasis loses force")
    if body.count("...") + body.count("\u2026") > max(4, n // 60):
        warns.append("many '...': use sparingly")
    first = re.split(r"(?<=[.!?])\s+|\.\.\.", beats[0][1].strip())[0]
    if len(words(first)) > 16:
        warns.append(f"first sentence has {len(words(first))} words: deliver the promise sooner (openings.md)")
    for s in sentences:
        if len(words(s)) > 32:
            warns.append("long sentence for the ear: " + s[:70] + "...")
    # Facts carry their source, or the delivery note has to flag them.
    for f in cfg.get("facts", []) or []:
        if not f.get("claim") or not f.get("url"):
            warns.append(f"fact without a source: {str(f.get('claim'))[:60]}")
    return beats, n, total, fails, warns

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: lint_script.py project.json")
    cfg = load(sys.argv[1])
    beats, n, total, fails, warns = lint(cfg)
    for name, t in beats:
        print(f"{name:14s} {len(words(t)):4d} words  {100 * len(words(t)) / max(n, 1):4.0f}%")
    print(f"total {n} words, estimate {total:.1f} s including the end card")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    if fails:
        sys.exit(1)
    tts = "\n\n".join(t for _, t in beats)
    for a, b in cfg.get("tts_spelling", {}).items():
        tts = tts.replace(a, b)
    open(os.path.join(cfg["base"], "tts.txt"), "w", encoding="utf-8").write(tts + "\n")
    print("OK -> tts.txt (generate exactly this text). Facts, profile rules and the story tests in storytelling.md still need your judgement.")
