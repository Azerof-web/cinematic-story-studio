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
print(f"{sum(results)}/{len(results)} passed; workdir {d}")
sys.exit(0 if all(results) else 1)
