# Cinematic Story Studio

A Claude skill that produces **vertical (9:16) short videos on any theme, length (under 3 minutes) and style**, on one shared script structure and production pipeline.

Documented version: **6.0.0**

## Profiles

| Profile | For |
|---|---|
| `general` | any theme |
| `film-recommendation` | films and series like a friend recommends them: no spoilers, title at the end |
| `curiosities` | facts, history, science |
| `product` | showing a product |
| `tutorial` | how to do something |

You can adjust one video or create your own profile: see [profiles.md](cinematic-story-studio/references/profiles.md).

## What it does

From the request ("next video", "a script about why bread rises") to the finished MP4:

- picks the topic and researches the facts with sources;
- writes the hook and script using the "curiosity first" method, and a linter checks the text;
- prepares the narration (ElevenLabs), only after your approval, so no credits are wasted;
- analyzes the footage, crops to 9:16, adds captions, creates the score and mixes;
- runs quality control and delivers the file with a title and description;
- records metrics and lessons for the next video.

You only need to: **approve the topic, approve the script, upload the mp3 and the footage, review the video**.

## Installation

### In Claude (web or desktop)

1. Download this repository (**Code → Download ZIP**) and unzip it.
2. Build the package: `python3 tools/package.py` (creates `dist/cinematic-story-studio-v6.0.0.skill`, which is a ZIP file).
   Without Python, compress the `cinematic-story-studio/` folder into a ZIP (the whole folder, not just its contents).
3. In Claude: **Customize → Skills → "+" → Create skill → Upload a skill**. If the file picker does not accept the `.skill` extension, rename it to `.zip`.

Code execution must be enabled. Source: [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### In Claude Code

Copy the folder to `~/.claude/skills/cinematic-story-studio/`.

## Rendering requirements

| Item | Used for |
|---|---|
| `ffmpeg` and `ffprobe` 4.1+ | cutting, mixing, encoding |
| Packages in `requirements.txt` | image analysis, alignment, captions, score |
| Condensed font (Alvaro or Anton) | captions |
| ElevenLabs connector | narration (consumes credits) |

`bash cinematic-story-studio/scripts/setup.sh [alvaro.zip]` installs what is missing. Note: it installs the packages **into the system Python** (`--break-system-packages`). Use a virtual machine or container if that is a problem.

## First use

Type something like this in Claude:

> a 45-second video about why bread rises, playful tone

Short creator guide: [GUIDE.md](cinematic-story-studio/GUIDE.md).

## Documentation

- [How it works](docs/how-it-works.md)
- [How to customize it](docs/customizing.md)

## Structure

```
cinematic-story-studio/     the skill (this is what you install)
  SKILL.md                  router: rules, stages and defaults
  references/               script method, hooks, production, learning
  profiles/                 theme, duration and style presets
  scripts/                  Python and Bash pipeline
  assets/                   templates and a ready example (Dark, 30 s)
  tests/ evals/             code tests and script evaluation cases
docs/                       documentation
tools/package.py    builds the .skill file
```

## Known limitations

- The 35 automated tests use **synthetic material**. The film workflow has been used by its creator to make videos; the new profiles have not yet been used in a real production, and the `evals/` cases have not been run with a model.
- A `project.json` without a `profile` field uses the film rules.
- Forced caption alignment uses an **English-only** model. For Portuguese, use `align.py project.json --method silence` (expected error of about 0.3 s).
- **Copyright:** using studio footage carries a risk of Content ID claims and blocking. The skill guarantees neither fair use nor monetization.
- The Alvaro font is commercial and is not included in this repository. Do not publish it here.
- This repository has no license yet. Without one, others get no formal permission to reuse it.
