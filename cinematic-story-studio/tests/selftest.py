"""End-to-end test on synthetic material. Run: python3 -I tests/selftest.py"""
import os, sys, json, shutil, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scripts")
# Font-agnostic: use whichever condensed font this machine has. The test must not depend
# on one distribution's font path.
FONT_CANDIDATES = ["/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"]
FONT_FAMILY = {"Anton-Regular.ttf": "Anton",
               "LiberationSansNarrow-Regular.ttf": "Liberation Sans Narrow",
               "DejaVuSansCondensed-Bold.ttf": "DejaVu Sans Condensed"}
FONT = next((f for f in FONT_CANDIDATES if os.path.exists(f)), None)
if not FONT:
    sys.exit("no condensed font found; install one of: " + ", ".join(FONT_CANDIDATES))
FONT_NAME = FONT_FAMILY.get(os.path.basename(FONT), "Anton")
results = []

def sh(*cmd):
    return subprocess.run(list(cmd), capture_output=True, text=True)

def py(name, *args):
    return sh(sys.executable, "-I", os.path.join(S, name), *args)

def check(label, ok, r=None):
    results.append(bool(ok)); print("ok  " if ok else "FAIL", label)
    if not ok and r is not None:
        print((r.stdout + r.stderr)[-1500:])

d = tempfile.mkdtemp(prefix="css test ")
os.chdir(d)
beats = ["HOOK + PREMISE", "CHARACTER", "INCIDENT", "DEVELOPMENT", "ESCALATION", "CLOSE"]
lines = ["What if a night shift paid far too much, and nobody would ever say why?",
         "A young man needs money, and he needs it right now.",
         "Then a stranger offers him the job, with no questions asked at all.",
         "The first night goes well, and the pay is real cash. But by the second week, the money comes with a rule he did not know.",
         "Now the pay doubles, yet nobody will say why the rate changed.",
         "It's a tense story. The series is called Night Pay."]
open("script.txt", "w").write("\n\n".join(b + "\n" + l for b, l in zip(beats, lines)) + "\n")
base = {"script": "script.txt", "narration": "narration.mp3", "footage": "footage.mp4", "plan": "plan.json",
        "output": "Night_Pay_9x16_v1.mp4", "video_title": "He Took The Night Shift", "reveal_terms": ["Night Pay"],
        "work_title": "Night Pay", "format": "short",
        "hook": ["DOUBLE THE PAY.", "ONE CATCH."], "end_card": ["WATCH", "NIGHT PAY", "TEST ONLY"],
        "end_frame_t": 2, "font": {"name": FONT_NAME, "file": FONT, "size": 148}, "scene_threshold": 0.2,
        "language": "en", "one_idea": "A night shift that pays too much hides a price.",
        "central_question": "Why does the pay double?", "last_line": "It's a tense story."}
json.dump(base, open("project.json", "w"))

def variant(tag, **over):
    """Write a script variant and a project file that points at it."""
    name = tag + ".txt"
    body = over.pop("lines", lines)
    open(name, "w").write("\n\n".join(b + "\n" + l for b, l in zip(beats, body)) + "\n")
    cfg = dict(base, script=name, **over)
    json.dump(cfg, open(tag + ".json", "w"))
    return tag + ".json"

r = py("lint_script.py", "project.json")
check("lint accepts a valid script (spaced header too)", r.returncode == 0 and os.path.exists("tts.txt"), r)
check("lint emits no warnings at all for the valid script", "WARN" not in r.stdout, r)
json.dump(dict(base, video_title="Night Pay Explained"), open("bad.json", "w"))
r = py("lint_script.py", "bad.json"); check("lint blocks the title before the reveal", r.returncode == 1 and "title-last" in r.stdout, r)
flat = list(lines); flat[3] = "The first night goes well. The second one does not!"
r = py("lint_script.py", variant("flat", lines=flat))
check("lint warns when DEVELOPMENT has no turn word", r.returncode == 0 and "no turn word" in r.stdout, r)
summ = list(lines); summ[1] = "The film is about a young man who needs money."
r = py("lint_script.py", variant("summ", lines=summ))
check("lint blocks summary language", r.returncode == 1 and "banned phrase" in r.stdout, r)

# --- v5.2.0: one test per fix ---
fat = list(lines)
fat[0] = ("What if a night shift paid far too much, and nobody would ever say why? And what if he knew it all along? "
          "And what if the town knew too? And what if nobody said a word about any of it to anyone at any point in the story?")
r = py("lint_script.py", variant("fat", lines=fat))
check("lint warns when a beat takes over the script", r.returncode == 0 and "beat share" in r.stdout, r)

r = py("lint_script.py", variant("common", work_title="It", reveal_terms=["It"]))
check("lint does not block a title that is also a common word",
      r.returncode == 0 and "common word" in r.stdout, r)

r = py("lint_script.py", variant("order", reveal_terms=["Someone Else", "Night Pay"]))
check("lint uses work_title, not the order of reveal_terms",
      r.returncode == 0 and "never revealed" not in r.stdout, r)

many = list(lines)
many[1] = "Marcus, Hannah, Jonas, Mikkel and Elly all need money, and they all need it right now."
r = py("lint_script.py", variant("many", lines=many))
check("lint counts named characters in the text", r.returncode == 0 and "capitalised names" in r.stdout, r)

r = py("lint_script.py", variant("fmt", format="film"))
check("lint warns when the duration does not match the declared format",
      r.returncode == 0 and "expects 90-170 s" in r.stdout, r)

json.dump(dict(base, facts=[{"claim": "a fact with no source"}]), open("facts.json", "w"))
r = py("lint_script.py", "facts.json")
check("lint flags a fact with no source", r.returncode == 0 and "fact without a source" in r.stdout, r)

pt = ["E se o pagamento dobrasse sem ninguem explicar?",
      "Ele precisa do dinheiro, e precisa hoje.",
      "O problema nao e o trabalho. E o preco.",
      "Primeiro, ele aceita a proposta. Depois, ninguem responde as perguntas.",
      "O dinheiro continua chegando, mas algoali mudou.",
      "E quando voce descobrir o preco, vai querer ver Salario de novo."]
r = py("lint_script.py", variant("pt", lines=pt, language="pt-BR", work_title="Salario", reveal_terms=["Salario"]))
check("lint catches a two-step chronological chain in PT-BR",
      r.returncode == 0 and "chronological chain" in r.stdout, r)

# --- v6.0.0: profiles ---
r = py("lint_script.py", variant("gen", profile="general", work_title="", reveal_terms=[], video_title="Night Pay"))
check("general profile does not require a work title", r.returncode == 0 and "title-last" not in r.stdout, r)
r = py("lint_script.py", variant("tut", profile="tutorial", lines=[lines[0], "First, open the app. Then press the button.",
       "On screen you will find the menu.", "Next, pick a file.", "Then save it.", "Done. Night Pay."]))
check("tutorial profile allows step order and screen references", r.returncode == 0 and "chronological" not in r.stdout, r)
r = py("lint_script.py", variant("secs", profile="general", target_seconds=[100, 120]))
check("target_seconds overrides the format band", r.returncode == 0 and "target_seconds expects 100-120" in r.stdout, r)
r = py("lint_script.py", variant("over", profile="general", rules={"title_last": True}, video_title="Night Pay Explained"))
check("project rules override the profile", r.returncode == 1 and "title-last" in r.stdout, r)
r = py("lint_script.py", variant("nop", profile="does-not-exist"))
check("unknown profile is reported with the available ones", r.returncode == 1 and "Available" in r.stderr, r)
r = py("lint_script.py", variant("typo", profile="general", rules={"titel_last": True}))
check("a misspelled rule is rejected", r.returncode == 1 and "unknown profile setting" in r.stderr, r)
json.dump(dict(json.load(open(os.path.join(ROOT, "profiles", "general.json"))), max_names=1), open("mine.json", "w"))
r = py("lint_script.py", variant("own", profile="mine.json", characters=["A", "B"]))
check("a user's own profile file is read", r.returncode == 1 and "more than 1 named" in r.stdout, r)

# setup.sh must not abort when a dependency cannot be installed.
fake = os.path.join(d, "fakebin"); os.makedirs(fake, exist_ok=True)
open(os.path.join(fake, "pip"), "w").write("#!/bin/sh\nexit 1\n")
os.chmod(os.path.join(fake, "pip"), 0o755)
r = subprocess.run(["bash", os.path.join(S, "setup.sh")], capture_output=True, text=True,
                   env=dict(os.environ, PATH=fake + os.pathsep + os.environ.get("PATH", "")))
check("setup.sh does not abort when a dependency cannot be installed", r.returncode == 0, r)
check("setup.sh says what is missing", "WARN" in r.stdout or "setup ok" in r.stdout, r)

speech = shutil.which("espeak-ng") or shutil.which("espeak")
if speech:
    sh(speech, "-s", "165", "-w", "n.wav", "\n\n".join(lines))
else:  # tone bursts with pauses stand in for speech
    sh("ffmpeg", "-y", "-f", "lavfi", "-i", "sine=f=220:d=24", "-af", "volume='if(lt(mod(t,2.4),2.0),1,0)':eval=frame", "n.wav")
sh("ffmpeg", "-y", "-i", "n.wav", "-b:a", "128k", "narration.mp3")
r = sh("ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x268:r=24:d=12", "-f", "lavfi", "-i", "mandelbrot=s=640x268:r=24",
       "-filter_complex", "[1:v]trim=duration=12,setpts=PTS-STARTPTS[m];[0:v][m]concat=n=2:v=1,pad=640:360:0:46:black[v]",
       "-map", "[v]", "-pix_fmt", "yuv420p", "footage.mp4")
check("synthetic letterboxed footage", r.returncode == 0, r)
r = py("analyze_footage.py", "project.json"); check("analyze footage", r.returncode == 0, r)
pic = json.load(open("build/footage.json"))["picture"]
check(f"letterbox detected {pic}", abs(pic[3] - 268) <= 6 and abs(pic[1] - 46) <= 4)
r = py("align.py", "project.json", "--method", "silence"); check("silence-anchor alignment", r.returncode == 0, r)
a = json.load(open("build/align.json"))
check("word times increase", all(x["s"] <= y["s"] + 1e-6 for x, y in zip(a["words"], a["words"][1:])))
n = a["duration"]
plan = [{"end": n * .2, "src": [0.5, 4.0], "layout": "C", "cx": None},
        {"end": n * .4, "src": [4.2, 6.0], "layout": "M", "cx": [0.3, 0.7]},
        {"end": n * .6, "src": [12.5, 17.0], "layout": "F"},
        {"end": n * .8, "src": [17.2, 18.0], "layout": "C", "cx": 0.9, "crop_h": 0.85},
        {"end": n, "src": [18.2, 23.5], "layout": "C", "cx": 0.1}]
json.dump(plan + [], open("plan.json", "w"))
json.dump([dict(p, src=[0.5, 4.0]) for p in plan], open("plan_dup.json", "w"))
json.dump(dict(base, plan="plan_dup.json"), open("dup.json", "w"))
r = py("render.py", "dup.json"); check("render refuses reused footage", r.returncode != 0 and "reuses" in r.stderr, r)
r = py("render.py", "project.json", "--preview"); check("crop preview", r.returncode == 0, r)
r = py("render.py", "project.json"); check("render with exact frame counts, slow motion and freeze", r.returncode == 0, r)
for name in ("captions.py", "music.py", "assemble.py"):
    r = py(name, "project.json"); check(name, r.returncode == 0, r)
r = py("qc.py", "project.json"); print(r.stdout); check("quality gate passes", r.returncode == 0, r)
json.dump(dict(base, style={"caption_colour": "#FFE600", "max_words": 1}), open("look.json", "w"))
r = py("captions.py", "look.json")
ass = open("build/captions.ass", encoding="utf-8").read()
cap = [x.split(",,0,0,0,,")[1] for x in ass.splitlines() if x.startswith("Dialogue: 0,")]
check("caption colour and words per caption follow the style", r.returncode == 0 and "&H0000E6FF" in ass and all(" " not in x for x in cap), r)
# A missing font must be reported, not raised as a bare OSError.
json.dump(dict(base, font={"name": "Missing", "file": "/nonexistent/font.ttf", "size": 148}), open("nofont.json", "w"))
r = py("captions.py", "nofont.json")
ok = (r.returncode == 0 and "PROVISIONAL" in r.stdout) or ("Font not found" in (r.stdout + r.stderr))
check("captions reports a missing font instead of crashing", ok, r)
# --- v6.1.0: Portuguese alignment, readable errors, motion graphics, editing mode ---
json.dump(dict(base, language="pt-BR"), open("ptal.json", "w"))
r = py("align.py", "ptal.json")
check("align picks silence anchors for Portuguese", r.returncode == 0 and "English only" in r.stdout, r)
r = py("align.py", "ptal.json", "--method", "forced")
check("forced alignment on Portuguese is refused clearly", r.returncode == 1 and "English only" in r.stderr, r)
json.dump(dict(base, build="empty_build"), open("empty.json", "w"))
r = py("assemble.py", "empty.json")
check("assemble before render says what to run", r.returncode == 1 and "run render.py first" in r.stderr and "Traceback" not in r.stderr, r)

json.dump([{"id": "t1", "type": "title", "text": "Teste de título", "subtitle": "motion", "seconds": 1},
           {"id": "n1", "type": "number", "value": "87%", "label": "of the time", "seconds": 1},
           {"id": "l1", "type": "list", "heading": "Steps", "items": ["one", "two", "three"], "seconds": 1},
           {"id": "c1", "type": "compare", "left": "before", "right": "after", "seconds": 1}], open("motion.json", "w"))
r = py("motion.py", "project.json")
ok = r.returncode == 0 and all(os.path.exists(f"build/motion/{x}.mp4") for x in ("t1", "n1", "l1", "c1"))
check("motion graphics: four scene types render", ok, r)
json.dump([{"id": "x", "type": "spin"}], open("bad_motion.json", "w"))
json.dump(dict(base, motion="bad_motion.json"), open("badm.json", "w"))
r = py("motion.py", "badm.json")
check("motion graphics rejects an unknown scene type", r.returncode == 1 and "type must be one of" in r.stderr, r)
# A whole video made only of motion graphics, no footage.
nar = json.load(open("build/align.json"))["duration"]
json.dump([{"end": nar * (i + 1) / 4, "motion": m} for i, m in enumerate(["t1", "n1", "l1", "c1"])], open("mplan.json", "w"))
mcfg = dict(base, plan="mplan.json", build="mbuild", output="Motion_Only_9x16_v1.mp4"); del mcfg["footage"]
json.dump(mcfg, open("monly.json", "w"))
os.makedirs("mbuild", exist_ok=True); shutil.copytree("build/motion", "mbuild/motion")
steps = [py("align.py", "monly.json", "--method", "silence")] + [py(n, "monly.json") for n in ("render.py", "captions.py", "music.py", "assemble.py", "qc.py")]
check("motion-only video passes the whole pipeline", all(x.returncode == 0 for x in steps), next((x for x in steps if x.returncode), steps[-1]))

# Editing mode: speech-like tone with two long pauses.
sh("ffmpeg", "-y", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=24:d=9", "-f", "lavfi", "-i", "sine=f=220:d=9",
   "-af", "volume='if(between(t,2,3.5)+between(t,5.5,7),0,1)':eval=frame", "-pix_fmt", "yuv420p", "-c:a", "aac", "talk.mp4")
open("talk.srt", "w", encoding="utf-8").write("1\n00:00:00,200 --> 00:00:01,900\nOlá, este é um teste\n\n"
    "2\n00:00:03,600 --> 00:00:05,400\nde edição do vídeo\n\n3\n00:00:07,100 --> 00:00:08,800\ncom o áudio original\n")
ecfg = {"footage": "talk.mp4", "build": "ebuild", "output": "Edit_Test_9x16_v1.mp4", "language": "pt-BR",
        "profile": "general", "font": base["font"], "end_frame_t": 1}
json.dump(ecfg, open("edit_project.json", "w"))
r = py("edit.py", "edit_project.json", "transcribe", "--from", "talk.srt")
check("editing: imports an SRT transcript", r.returncode == 0 and "line-level" in r.stdout, r)
r = py("edit.py", "edit_project.json", "propose")
plan_e = json.load(open("edit.json", encoding="utf-8"))
check("editing: proposes cutting the two pauses", r.returncode == 0 and len(plan_e["keep"]) == 3 and plan_e["approved"] is False, r)
r = py("edit.py", "edit_project.json", "render")
check("editing: refuses to render without approval", r.returncode == 1 and "not approved" in r.stderr, r)
plan_e.update(approved=True, inserts=[{"at": 1.0, "id": "n1"}])
json.dump(plan_e, open("edit.json", "w"))
shutil.copytree("build/motion", "ebuild/motion")
r = py("edit.py", "edit_project.json", "render")
check("editing: renders approved cuts with a motion insert", r.returncode == 0, r)
r = py("qc.py", "edit_project.json")
check("editing: quality gate passes with the original audio", r.returncode == 0, r)
# Subtitles off: with and without a motion insert (edit.py reads edit.json).
off_cfg = dict(ecfg, build="ebuild_off", output="Edit_No_Subtitles_9x16_v1.mp4", captions={"enabled": False})
off_cfg.pop("font", None)
json.dump(off_cfg, open("off_project.json", "w"))
shutil.copytree("build/motion", "ebuild_off/motion")
r = py("edit.py", "off_project.json", "render")
check("editing: subtitles off with a motion insert", r.returncode == 0 and os.path.exists(off_cfg["output"]) and not os.path.exists("ebuild_off/captions.ass"), r)
json.dump(dict(plan_e, inserts=[]), open("edit.json", "w"))
r = py("edit.py", "off_project.json", "render")
check("editing: subtitles off with nothing on screen needs no font", r.returncode == 0 and not os.path.exists("ebuild_off/captions.ass"), r)
json.dump(dict(off_cfg, hook=["MY HOOK"]), open("off_hook.json", "w"))
r = py("edit.py", "off_hook.json", "render")
ass_off = open("ebuild_off/captions.ass", encoding="utf-8").read() if os.path.exists("ebuild_off/captions.ass") else ""
check("editing: subtitles off keeps the opening hook", r.returncode == 0 and "MY HOOK" in ass_off and ",Cap,," not in ass_off, r)
json.dump(plan_e, open("edit.json", "w"))
# Narrated video with subtitles off still draws the hook and end card.
json.dump(dict(mcfg, captions={"enabled": False}, hook=["MY HOOK"], end_card=["A", "B", "C"], output="Quiet_9x16_v1.mp4"), open("quiet.json", "w"))
steps = [py(n, "quiet.json") for n in ("captions.py", "assemble.py", "qc.py")]
quiet = open("mbuild/captions.ass", encoding="utf-8").read()
check("narrated: subtitles off keeps hook and end card", all(x.returncode == 0 for x in steps) and "MY HOOK" in quiet and ",E2,," in quiet and ",Cap,," not in quiet,
      next((x for x in steps if x.returncode), steps[-1]))
ass = open("ebuild/captions.ass", encoding="utf-8").read()
check("editing: captions come from the speech", "ÁUDIO" in ass and "EDIÇÃO" in ass)
words_json = {"words": [{"text": "so", "start": 0.2, "end": 0.5, "type": "word"}, {"text": " ", "start": 0.5, "end": 0.6, "type": "spacing"},
                        {"text": "um,", "start": 0.6, "end": 1.0, "type": "word"}]}
json.dump(words_json, open("words.json", "w"))
json.dump(dict(ecfg, language="en", build="wbuild"), open("w_project.json", "w"))
py("edit.py", "w_project.json", "transcribe", "--from", "words.json")
r = py("edit.py", "w_project.json", "propose")
check("editing: word-level JSON import flags an English filler", r.returncode == 0 and "filler: um," in r.stdout, r)
head = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read().split("---")[1]
desc = [x for x in head.splitlines() if x.startswith("description:")][0][len("description:"):].strip()
quoted = desc[:1] == '"' and desc[-1:] == '"'
check("SKILL.md description is safe YAML and under 1024 characters",
      (quoted or (": " not in desc and " #" not in desc)) and len(desc) <= 1024 and "<" not in desc)
print(f"{sum(results)}/{len(results)} passed; workdir {d}")
sys.exit(0 if all(results) else 1)
